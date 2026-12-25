# Contrails

myFlightradar24 の書き出しCSVを読み込み、これまでの搭乗区間を地球儀の上に描くWebページです。

公開URL：https://summercontrail.github.io/contrails/

## すぐに使う

- **Mac**：`index.html` をブラウザ（Chrome / Safari など）で開くか、公開URLを開きます。サーバーは不要です。
- **iPhone**：公開URLを Safari で開きます。共有ボタンの「ホーム画面に追加」でアプリのように使えます（全画面表示、専用アイコン）。
- 「CSVを読み込む」で myFlightradar24 のCSVを選ぶと、自分の記録に切り替わります。もう一度押すとサンプルに戻ります。

補足：

- 地図ライブラリ（d3, topojson）とフォントはCDNから読み込むため、表示にはインターネット接続が必要です。
- 空港・地図・都市などのデータは `index.html` の中に埋め込まれています。
- 読み込んだCSVはブラウザ内だけで処理され、どこにも送信されません。端末ごとのブラウザに保存されるので、Mac と iPhone ではそれぞれ一度ずつ読み込みます。

## 画面の機能

| 場所 | 内容 |
|---|---|
| ヘッダー | 雲のロゴと「Contrails」。右に CSV ボタン、▶ 再生、再生速度（▶／▶▶／▶▶▶）、ライト／ダーク（☀／☾）、言語（EN/JP）、「?」（使い方と注記のポップアップ） |
| ヘッダー中央 | 飛行機のアニメーション：乗客が降りて乗り、タキシング → 離陸 → 弧に沿って飛行 → 着陸 → タキシング、を往復（幅1100px以上のときだけ表示） |
| 地図 | 地球儀。ドラッグで回転、ホイール／2本指で拡大（2本指のまま動かすと回転）。区間や空港を選ぶと、そこへ寄って強調。触らずに10秒経つとゆっくり回り、＋−⌂ の下のボタンで止められる（設定はブラウザに保存）。夜の側は暗くなり、人口50万人以上の都市に灯りが点く。背景の星空をたまに UFO が横切る |
| 年の選択 | 年ごとに絞り込み。右に搭乗回数の色見本 |
| 集計 | 便数・総距離・地球何周分・搭乗時間・空港数・国数・最長区間。下の「年ごとに比べる →」で比較ページへ |
| 年ごとの比較（`#years`） | 上部に「地球○周・月まで○%・空の上で○日・いちばん飛んだ年」。グラフは緑→青のグラデーションで、フライト数は飛行機アイコンの積み上げ、飛行距離は飛行機雲、国・地域は国旗の積み上げ、飛行時間と空港は棒。触れると前年比と換算（地球○周分・映画○本分）。下に一覧表。棒や行を押すとその年の地図へ。同じページ内の画面切り替えなので、読み込んだCSVがそのまま使われる |
| 足あと（`#footprints`） | 都市・州・県・国の数と地図。空港は近くの街に置き換えて数え（例：DXB→ドバイ）、便ごとに「＋ 行った街」で地上で訪ねた街を追加できる。着いた空港と次の便の出発空港が違う便は「陸路の候補」として表示。地図は拡大・移動でき、地上の移動を緑の点線で描く。「行き先入りのCSVを書き出す」で、元のCSVに `Visited` 列を足して保存（次回読み込めば復元） |
| ランキング | 区間／空港（国旗つき）／航空会社（国旗つき）／機種／国・地域 |
| 豆知識 | フライトの豆知識をランダムに表示。「ほかの豆知識」で切り替え |
| 再生 | 搭乗順に機体が飛ぶ。再生中に押すと一時停止し、もう一度押すと続きから |

画面幅640px以下（iPhone）では、再生速度・テーマ・言語を設定ボタン（スライダーのアイコン）の中にまとめます。画面幅900px以下で下の一覧から区間や空港を選ぶと、地図まで自動で戻り、地図の左上に選択中のラベル（✕で解除）が出ます。

## ファイル構成

```
flight-atlas/
├── index.html                    完成版（データ埋め込み済み）。生成物なので git には入れない
├── places.js                     足あと用の都市データ（約1.8MB、足あと画面を開いたときだけ読み込む）。生成物なので git には入れない
├── assets/                       タブとホーム画面のアイコン（favicon.svg ほか）と manifest.webmanifest
├── src/
│   └── template.html             ページ本体（HTML/CSS/JS）。データ部分は /*DATA*/ のプレースホルダー
├── tools/
│   ├── build_data.py             素材データを work/data.js にまとめるスクリプト
│   ├── build_places.py           GeoNames の都市データを work/places.js にまとめるスクリプト（足あと用）
│   └── build_page.py             テンプレートに data.js を差し込んで index.html を作るスクリプト
├── work/                         素材データと data.js（git には入れない）
├── data/                         自分の搭乗記録CSV（git には入れない）
├── sample_flights.csv            デモ用の架空の搭乗記録（41便、myFlightradar24と同じ形式）
├── README.md
├── HOW_IT_WORKS.md               仕組みの図解
└── .github/workflows/pages.yml   GitHub Pages への自動公開
```

## 仕組み

1. **データ準備（Python）**
   `tools/build_data.py` が次の素材を1つのJSファイル（`work/data.js`）にまとめます。
   - OurAirports の `airports.csv`：定期便のある空港と大・中規模空港に絞り、IATA/ICAOコードと緯度経度を抽出（約5,900空港）
   - OpenFlights の `airlines.dat`：航空会社のコード → 国（ランキングの国旗用）
   - Natural Earth の `populated_places`：人口50万人以上の都市の位置と人口（約1,000都市。夜の灯り用）
   - world-atlas の `countries-110m.json` と `countries-50m.json`：国境（Natural Earth由来）。地図を動かしている間は軽い110m、止まると精細な50mで描きます
   - pycountry：ISOの2文字国コード → 3桁の数字コードの対応表（訪れた国を塗るため）
   `tools/build_places.py` は GeoNames の `cities15000.txt`（人口1.5万人以上の約3.4万都市）と `admin1CodesASCII.txt`（州・県名）から `work/places.js` を作ります。日本語名は別名の中から仮名・漢字のものを選びます。
2. **ページ生成**
   `tools/build_page.py` がテンプレートの `/*DATA*/` を `data.js` の中身で置き換え、`index.html` を出力します。`work/places.js` があれば `index.html` の隣にコピーします。
3. **ブラウザ側（JavaScript）**
   - CSVを解析し、`From` / `To` 列の `(HND/RJTT)` のような括弧内コードから空港を特定
   - d3 の地図投影（Orthographic）で国境と大圏ルートを描画。距離は大圏距離 × 地球半径 6,371 km
   - 昼夜：現在時刻から太陽が真上にある地点を計算し（NOAAの近似式）、その反対側を中心に薄い円を重ねて夜を描画。太陽が地平線の3°下で灯りが点き始め、12°下で最も明るくなる。1分ごとに更新
   - ルートの色は搭乗回数に応じて青緑→マゼンタ（対数目盛り）
   - 再生中は区間の長さに合わせて自動で拡大し、カメラが機体を追いかける。着陸すると到着国の国旗を表示
   - 読み込んだCSV・言語・テーマ・再生速度は localStorage に保存し、次回開いたときに復元
   - 足あとで追加した街は CSV の `Visited` 列（`都市|国|州・県|緯度|経度` を `;` 区切り）に書き、CSVごと localStorage に保存

## 公開（GitHub Pages）

`main` に push すると、GitHub Actions（`.github/workflows/pages.yml`）が素材データをダウンロードして `index.html` を作り、GitHub Pages に公開します。数分で公開URLに反映されます。

自分の搭乗記録CSV・`index.html`・`work/` は `.gitignore` で除外しているので、リポジトリには入りません。

## 自分で作り直す（データ更新やコード改造をしたいとき）

ふだんは `src/template.html` を編集して、次の1行を実行するだけです。

```bash
python3 tools/build_page.py work/data.js && open index.html
```

`work/` の素材ごと作り直すとき（データを新しくしたいとき、`work/` を消してしまったとき）は、次のとおりです。Python 3.9以上と pycountry が必要です（`.venv` に入っています）。

```bash
mkdir -p work/data work/dl/package
curl -L -o work/data/airports.csv https://raw.githubusercontent.com/davidmegginson/ourairports-data/main/airports.csv
curl -L -o work/data/airlines.dat https://raw.githubusercontent.com/jpatokal/openflights/master/data/airlines.dat
curl -L -o work/data/populated_places.geojson https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_populated_places_simple.geojson
curl -L -o work/dl/package/countries-110m.json https://cdn.jsdelivr.net/npm/world-atlas@2.0.2/countries-110m.json
curl -L -o work/dl/package/countries-50m.json https://cdn.jsdelivr.net/npm/world-atlas@2.0.2/countries-50m.json
curl -L -o work/data/cities15000.zip https://download.geonames.org/export/dump/cities15000.zip && unzip -o work/data/cities15000.zip -d work/data
curl -L -o work/data/admin1CodesASCII.txt https://download.geonames.org/export/dump/admin1CodesASCII.txt

.venv/bin/python tools/build_data.py work   # → work/data.js
.venv/bin/python tools/build_places.py work # → work/places.js
python3 tools/build_page.py work/data.js    # → index.html
```

### どこを直せば何が変わるか（すべて `src/template.html`）

- 色：`<style>` 冒頭の `:root` ブロック（ライト）と、その下の2つのダーク用ブロック。夜の影の濃さは `--night`
- フォント：`--font-body`（本文：BIZ UDPゴシック）、`--font-data`（空港コードなど：B612 Mono）、タイトルは `.brand h1`（Fraunces）。読み込みは先頭の Google Fonts の `<link>`
- ロゴの雲：ヘッダーの `<svg class="logo">` の円の組み合わせ
- 日本語・英語の文言と豆知識：`I18N` オブジェクト（`ja` と `en` に同じキーで並ぶ。豆知識は `trivia` の配列）
- 航空会社名・国の手直し：`AIRLINE_NAMES`（表示名）と `AIRLINE_COUNTRY`（国）。キーは2文字の航空会社コード
- CSVの列の読み取り：`toFlights()`
- 機種の分類：`aircraftClass()` の正規表現。再生中の機体の形は `AIRFRAMES`
- ルートの色：`--route-lo`（1回）と `--route`（最多）。計算は `routeT()` と `refreshRouteColors()`
- 再生の速さとズーム：`legMs()`、`GROUND_MS`、`legZoom()`
- 夜の灯り：都市の読み込みは `CITIES`、明るさと大きさは `draw()` 内の `gLights` の部分、色は `#map .lights circle`
- UFO：`ufoFlight()`（形・速さ・現れる間隔）
- 星空の流れる向きと量：`patternTransform` の行
- 宇宙背景：`draw()` 内の `space` の部分と、星の模様 `starPat`・大気の光 `glow`

### ヘッダーの飛行機アニメーションについて

`.skyway` の部分です。乗客の動き（`pax-…`）と、機体の位置・高さ・傾き・飛行機雲（`sky-x`・`sky-y`・`sky-trail`）のキーフレームは、弧に沿って動くよう細かい時点ごとに計算した値が並んでいます。動きの形を変えるときは、手で直すより計算し直すほうが確実なので、Claude に頼むのがおすすめです。大きさ・色・1往復の秒数（`26s`）は CSS の値を直接変えられます。

## データの出典

- 空港：OurAirports（パブリックドメイン）
- 国境・都市の人口：Natural Earth（パブリックドメイン）／ world-atlas（ISC License）
- 航空会社の国：OpenFlights `airlines.dat`（Open Database License）
- 足あとの都市・州・県：GeoNames `cities15000` / `admin1CodesASCII`（CC BY 4.0）
