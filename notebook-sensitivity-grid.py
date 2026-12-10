# Fabric Notebook: 感度グリッド計算 → Deltaテーブル保存
# 目的: 推定窓・丸め条件の総当たりで到達年を計算し、監査可能な形で保存する
# 実行環境: Fabric Notebook (Spark / Python)。Lakehouse sato_lakehouse にアタッチして実行

import math
import itertools
from pyspark.sql import Row

BASE_YEAR = 2023

def arrival_year(x0_pct, g):
    """連続値の到達年。g<=1 なら到達しない"""
    if g <= 1.0:
        return None
    return BASE_YEAR + math.log(100.0 / x0_pct) / math.log(g)

rows = []

# 1) 前提バンドル4条件
bundles = [
    ("直近1年（原典の基本ケース）", 1.529, 1.00828),
    ("10年平均", 1.529, 1.003328),
    ("別姓シナリオ（第2版）", 1.529, 1.00327),
    ("TFR経由", 1.529, 1.00326),
]
for name, x0, g in bundles:
    y = arrival_year(x0, g)
    rows.append(Row(kind="bundle", label=name, x0_pct=x0, g=g,
                    arrival_continuous=y, arrival_discrete=math.ceil(y)))

# 2) 感度グリッド: 初期占有率 x 伸び率（ヒートマップの計算元）
for x0 in [round(1.0 + 0.1 * i, 2) for i in range(11)]:          # 1.0〜2.0
    for g in [round(1.001 + 0.001 * i, 5) for i in range(10)]:  # 1.001〜1.010
        y = arrival_year(x0, g)
        rows.append(Row(kind="grid", label=f"x0={x0},g={g}", x0_pct=x0, g=g,
                        arrival_continuous=y, arrival_discrete=math.ceil(y)))

# 3) 丸め条件の総当たり: 公表桁数の範囲で真値が動く場合の到達年ブレ
#    1年窓: x0=1.529±0.0005, g=1.00828±0.000005
#    10年窓: 端点 1.480/1.530 各±0.0005 から g を再計算
for dx in (-0.0005, 0.0, 0.0005):
    for dg in (-0.000005, 0.0, 0.000005):
        y = arrival_year(1.529 + dx, 1.00828 + dg)
        rows.append(Row(kind="rounding_1y", label=f"dx={dx},dg={dg}",
                        x0_pct=1.529 + dx, g=1.00828 + dg,
                        arrival_continuous=y, arrival_discrete=math.ceil(y)))
for d13 in (-0.0005, 0.0, 0.0005):
    for d23 in (-0.0005, 0.0, 0.0005):
        g10 = ((1.530 + d23) / (1.480 + d13)) ** 0.1
        y = arrival_year(1.530 + d23, g10)
        rows.append(Row(kind="rounding_10y", label=f"d2013={d13},d2023={d23}",
                        x0_pct=1.530 + d23, g=g10,
                        arrival_continuous=y, arrival_discrete=math.ceil(y)))

df = spark.createDataFrame(rows)
df.write.format("delta").mode("overwrite").saveAsTable("sensitivity_results")
print(f"sensitivity_results: {df.count()} rows")
display(df.orderBy("kind", "arrival_continuous"))
