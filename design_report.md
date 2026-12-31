# ムサシ LAL-315 梁取り付けクランプアタッチメント 設計レポート（v2・正立設置対応）

センサーライト本体（ムサシ `LAL-315`）を**正立状態（LEDランプが上・人感センサーが下・正面が水平向き）**で木製梁（縦 130 mm × 横 102 mm）の下面から吊り下げ固定できるよう、**105 mm 垂直首 ＋ 滑らかな 90° トーラスエルボ（内側補強リブ付き）＋ 90°回転した正立アタッチメントブロック**へ再設計し、OpenCASCADE (`build123d`) で生成・検証しました。

---

## 1. 形状・断面・造形レイアウト検証

````carousel
![4面組立レンダリング（v2 正立設置）](/Users/mikiken/.gemini/antigravity/brain/2792f9d6-339d-49b3-b76c-69108278cb90/render_assembly_4view.png)
<!-- slide -->
![エンジニアリング断面検証図（v2 正立設置）](/Users/mikiken/.gemini/antigravity/brain/2792f9d6-339d-49b3-b76c-69108278cb90/render_cross_sections.png)
<!-- slide -->
![Creality K1 造形プレート配置（v2）](/Users/mikiken/.gemini/antigravity/brain/2792f9d6-339d-49b3-b76c-69108278cb90/render_k1_print_plates.png)
````

---

## 2. 設計仕様と実測メトロロジー（OpenCASCADE 実測値）

| 項目 | 仕様・実測値 | 設計意図 |
| :--- | :--- | :--- |
| **対象梁 ＋ シート** | 梁 102 × 130 mm ＋ 滑り止めシート 1.0 mm × 4面（内寸 104 × 132 mm） | 内角 `R1.0 mm` で 1 mm シートの折り返しに一致、梁角との干渉 0.000 mm³ |
| **クランプ締め代ギャップ** | 上下フランジ間に **4.0 mm** の隙間 | ボルト締結時にフランジ同士が底付きせず、確実にシートを梁へ圧着 |
| **クランプ本体肉厚・奥行き** | 壁厚 **10.0 mm**、奥行き **48.0 mm**、フランジ厚 **12.0 mm** | 吊り下げ荷重・片持ち曲げモーメントに耐える高剛性設計 |
| **垂直首 ＋ 90°エルボ** | 垂直下がり **105.0 mm**（クランプ底面→ブロック中心）、外径 **Ø32.0 mm**、エルボ曲げ半径 **R20.0 mm**、根元テーパー **Ø44 mm**、内側補強リブ（厚 12 mm・ライト背面より 4 mm 手前止め） | ライト本体背面の袋構造へ後方から差し込めるよう 90° 前方へ折り返し。垂直首前面からライト背面縁まで **14 mm** の余裕があり、上部ランプの首振りや上部M6ボルト締め付けも干渉しません |
| **正立嵌合ブロック（LAL-315）** | **幅 76.4 mm（X・梁幅 102 mm と平行）× 高さ 37.4 mm（Z・正立）× 差し込み厚さ 16.0 mm（+Y・水平前方）** | 原寸（77 × 38 × 16 mm）から片側 0.3 mm クリアランス＋先端 0.6 mm 面取り |
| **ライト固定 M6 穴（4箇所）** | 上下左右とも背面縁から **10.0 mm**（先端から 6.0 mm）、`Ø6.6 mm` | 前面（先端面）から JIS M6 六角ナットを差し込むポケット構造（本体装着時に内壁で抜け止め） |
| **上クランプ外寸 / 体積** | `168.00 × 74.00 × 48.00 mm`（造形時）/ **142.87 cm³** | B-Rep Valid・Watertight 確認済（3,452 faces） |
| **下クランプ外寸 / 体積** | `168.00 × 197.70 × 70.00 mm`（造形時）/ **292.54 cm³** | B-Rep Valid・Watertight 確認済（31,154 faces） |
| **自動干渉チェック** | 上下干渉・梁干渉・ゴム干渉・M6鋼製ナット4箇所すべて **0.000000 mm³** | すべての締結部品・嵌合形状の無干渉を数値検証済 |

---

## 3. 必要な市販ネジ・部品（すべて M6 に統一）

> [!TIP]
> 屋外設置のため、ボルト・ナット・ワッシャーはすべて **ステンレス製（SUS304）** を推奨します。

| 用途 | 部品 | 数量 | 補足 |
| :--- | :--- | :---: | :--- |
| **梁クランプ締結** | M6 × **35 mm**（または 40 mm）六角／キャップボルト | 4 本 | 下フランジから上向きに差し込み（上フランジ上面の六角ポケットがナットを回り止め） |
| **梁クランプ締結** | M6 平ワッシャー（外径 Ø12 mm 標準品） | 4 枚 | 下フランジ下面のボルト頭側に配置 |
| **ライト本体固定** | M6 × **12 mm**（または 15 mm）トラス小ねじ／ボルト | 4 本 | 上下左右4箇所の長穴から締結 |
| **ライト本体固定** | M6 平ワッシャー（外径 Ø12〜16 mm） | 4 枚 | 本体の長穴（約 7×10 mm）へのめり込み防止に有効 |
| **共通ナット** | **JIS M6 六角ナット**（二面幅 10 mm・厚さ 5 mm） | **8 個** | クランプ上フランジ 4 個 ＋ ライト嵌合ブロック内 4 個（すべて同一規格） |
| **滑り止め** | 滑り止めゴムシート（厚さ 1 mm 程度） | 適宜 | 梁の周囲（幅約 48 mm 帯状）に巻いて挟み込み |

---

## 4. 出力ファイル一覧

すべてのモデルファイルは `output/` フォルダに最新（v2）として上書き出力済みです。

- **Creality K1 印刷用（積層強度最適・ナットポケット上向き姿勢に回転済）**:
  - 下パーツ（クランプ下＋90°エルボ＋正立ブロック）: [sensorlight_bracket_lower_print.3mf](file:///Users/mikiken/workspace/3dp/output/sensorlight_bracket_lower_print.3mf) / [sensorlight_bracket_lower_print.stl](file:///Users/mikiken/workspace/3dp/output/sensorlight_bracket_lower_print.stl)
  - 上パーツ（クランプ上）: [sensorlight_bracket_upper_print.3mf](file:///Users/mikiken/workspace/3dp/output/sensorlight_bracket_upper_print.3mf) / [sensorlight_bracket_upper_print.stl](file:///Users/mikiken/workspace/3dp/output/sensorlight_bracket_upper_print.stl)
- **STEP（CAD 確認・二次編集用）**:
  - [sensorlight_bracket_assembly.step](file:///Users/mikiken/workspace/3dp/output/sensorlight_bracket_assembly.step)
  - [sensorlight_bracket_upper.step](file:///Users/mikiken/workspace/3dp/output/sensorlight_bracket_upper.step) / [sensorlight_bracket_lower.step](file:///Users/mikiken/workspace/3dp/output/sensorlight_bracket_lower.step)
- **パラメトリックソース & 環境**:
  - [bracket.py](file:///Users/mikiken/workspace/3dp/bracket.py) / [render_views.py](file:///Users/mikiken/workspace/3dp/render_views.py) / [flake.nix](file:///Users/mikiken/workspace/3dp/flake.nix)

---

## 5. Creality K1 推奨スライス設定 & 組立手順

> [!WARNING]
> **屋外使用時のフィラメント選定**: 本運用には耐候性・耐熱性に優れた **PETG** または **ASA** を強く推奨します（PLA はサイズ確認の試作向け）。

- **配置と印刷面のメリット**:
  - 下パーツ（`168.0 × 197.7 × 70.0 mm`）は Creality K1 の 220 × 220 mm ベッドに平置きで収まります。
  - クランプと 105 mm 垂直首の積層方向が連続して高強度になると同時に、**先端の 4 つの M6 ナットポケットが真上（+Z）を向く**ため、**ナットポケット内部にサポートが一切入らず**非常に精度よく造形できます。
- **サポート設定**:
  - **上パーツ**: **サポート不要**
  - **下パーツ**: **ツリーサポート（ビルドプレート上のみ / On Build Plate Only）** を ON（首下面の 8 mm 浮きと、ブロック左右翼下面を支えます）
- **推奨強度設定**: ノズル `0.4 mm` / レイヤー高 `0.20 mm` / **壁ループ数 5〜6 周** / **インフィル 35〜40% Gyroid** / 上下シェル各 5 層以上
- **組立手順**:
  1. 下パーツ先端面の 4 つのポケットに **M6 六角ナット × 4** を差し込みます。
  2. `LAL-315` 本体を正立状態で後方から水平に差し込み、上下左右 4 箇所の穴から **M6 × 12〜15 mm ボルト（＋ワッシャー）** で固定します。
  3. 上パーツ上面の六角ポケットに **M6 六角ナット × 4** を入れ、梁に 1 mm 滑り止めシートを巻いた状態で上下から挟み、下側より **M6 × 35〜40 mm ボルト（＋ワッシャー）** 4 本を均等に締め付けます。
