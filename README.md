# 「2531年、全員佐藤」再現検証 — 再現用リポジトリ

Zenn記事「『2531年、全員佐藤』は再現できた。ただし伸び率の測り方で750年ずれる」の再現用資料です。
東北大学・吉田浩教授（Think Name Project）第2版（2024-05-31）の公表パラメータを入力とした試算の検証であり、現実の将来予測ではありません。

## 含まれるもの
- `data/`：公的統計由来の加工済みCSVのみ
  - `vital_events.csv`：人口動態統計の年次系列（出生・死亡・婚姻・離婚）
  - `vital_monthly.csv` / `vital_monthly_extended.csv`：人口動態統計の月次系列
  - `ipss_projection_annual.csv`：国立社会保障・人口問題研究所 将来推計人口（中位推計）の年次系列
  - `prefecture_population_change_2024.csv`：都道府県別人口の増減
  - `surname_choice.csv`：婚姻時の妻の氏選択率の推移（人口動態統計に基づく集計）
- `notebook-sensitivity-grid.py`：Fabric Notebook 用の感度グリッド計算コード（132行生成）
- `notebook-verification-suite.py`：検算テストスイート（主要8件）。FAIL時は結果保存後に例外で終了し、Pipelineを止める
- `dax-measures.md`：セマンティックモデルの主要DAXメジャー定義
- `data-source-ledger.csv`: 全データの出所・取得日・対象範囲・単位・出所区分・ライセンスの一覧。公開しない引用値も非公開の理由つきで記載。

## 含まれないもの
- 名字の人数・占有率（名字由来net の民間推計の引用値）は再配布しないため含めていません。記事内では出典明記の引用に留めています。
- 吉田試算の公表パラメータ（占有率1.530%、伸び率1.00828など）は記事本文に引用値として明記しています。

## 再現手順
1. Microsoft Fabric の試用版容量（無料）でワークスペースと Lakehouse を作成する
2. `data/` のCSVを Lakehouse の Files にアップロードし、Delta テーブル化する
3. パラメータテーブル（Ref_Parameters）に公表パラメータを登録する
4. `dax-measures.md` のメジャーをセマンティックモデルに作成する
5. Notebook で `notebook-sensitivity-grid.py` を実行し、感度グリッドを Delta テーブル `sensitivity_results` に保存する
6. Notebook で `notebook-verification-suite.py` を実行し、検算8件が全件PASSすることを確認する（Data Pipeline で5→6を接続すると一括再実行でき、FAIL時はパイプラインが止まる）

## 計算の基本式
- 占有率の外挿：`x(t) = x0 * POWER(g, t-2023)`
- 到達年（連続値）：`2023 + LN(100 / x0) / LN(g)`、離散値はその切り上げ
