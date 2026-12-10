# Fabric Notebook: 検算テストスイート（主要8件）
# 目的: 検算を単発報告から再実行可能な回帰テストにし、結果をDeltaに保存する
# FAILがあれば結果保存後に例外で終了し、Pipelineを失敗で止める（ゲート）
import math
from pyspark.sql import Row

def arr(x0, g, base=2023):
    return base + math.log(100.0 / x0) / math.log(g)

cases = [
    # case_id, label, actual, expected, tolerance, note
    ("T01", "基本ケース連続値", arr(1.529, 1.00828), 2529.99, 0.1, ""),
    ("T02", "基本ケース離散値", math.ceil(arr(1.529, 1.00828)), 2530, 0, ""),
    ("T03", "50%到達離散値", math.ceil(2023 + math.log(50/1.529)/math.log(1.00828)), 2446, 0, ""),
    ("T04", "推定窓10年平均連続値", arr(1.530, (1.530/1.480)**0.1), 3281.2, 0.5, ""),
    ("T05", "推定窓10年平均離散値", math.ceil(arr(1.530, (1.530/1.480)**0.1)), 3282, 0, ""),
    ("T06", "別姓第2版再現", math.ceil(arr(1.529, 1.00327)), 3304, 0, "公表3302との差は丸め感度"),
    ("T07", "TFR経由再現", math.ceil(arr(1.529, 1.00326)), 3308, 0, ""),
    ("T08", "バックテスト2023予測", 1.480 * 1.00828**10, 1.607, 0.001, "条件付き検証"),
]
rows = []
for cid, label, actual, expected, tol, note in cases:
    status = "PASS" if abs(actual - expected) <= tol else "FAIL"
    rows.append(Row(case_id=cid, label=label, actual=float(actual),
                    expected=float(expected), tolerance=float(tol),
                    status=status, note=note))
df = spark.createDataFrame(rows)
df.write.format("delta").mode("overwrite").saveAsTable("verification_results")
display(df)
fail_count = df.filter("status='FAIL'").count()
print(fail_count, "FAIL /", df.count(), "cases")
if fail_count > 0:
    raise RuntimeError(f"verification failed: {fail_count} case(s) FAIL")
