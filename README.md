# Contrails

myFlightradar24 の書き出しCSVを読み込み、搭乗区間を地球儀・平面地図に描くWebページです。

## すぐに使う

`index.html` をブラウザ（Chrome / Safari / Edge など）で開くだけです。サーバーは不要です。

- 地図ライブラリ（d3, topojson）とフォントはCDNから読み込むため、初回表示にはインターネット接続が必要です。
- 空港座標と世界地図のデータは `index.html` の中に埋め込まれています。
- 読み込んだCSVはブラウザ内だけで処理され、どこにも送信されません。

## ファイル構成

```
flight-atlas/
├── index.html                    そのまま開ける完成版（データ埋め込み済み）
├── src/
│   └── template.html             ページ本体（HTML/CSS/JS）。データ部分は /*DATA*/ のプレースホルダー
├── tools/
│   ├── build_data.py              空港座標・世界地図・国コードを data.js にまとめるスクリプト
│   └── build_page.py              テンプレートに data.js を差し込んで index.html を作るスクリプト
├── sample_flights.csv            デモ用の架空の搭乗記録（41便、myFlightradar24と同じ形式）
├── README.md
├── HOW_IT_WORKS.md               仕組みの図解
└── .github/workflows/pages.yml   GitHub Pages への自動公開
```

## 仕組み

1. **データ準備（Python, ビルド時に1回）**
   `tools/build_data.py` が次の3つを1つのJSファイル（`data.js`）にまとめます。
   - OurAirports の `airports.csv`：定期便のある空港と大・中規模空港に絞り、IATA/ICAOコードと緯度経度を抽出（約5,900空港）
   - world-atlas の `countries-110m.json` と `countries-50m.json`：国境のTopoJSON（Natural Earth由来）。地図を動かしている間は軽い110m、止まると精細な50mで描きます
   - pycountry：ISOの2文字国コード → 3桁の数字コードの対応表（訪れた国を塗るため）
2. **ページ生成**
   `tools/build_page.py` がテンプレートの `/*DATA*/` を `data.js` の中身で置き換え、`index.html` を出力します。
3. **ブラウザ側（JavaScript）**
   - CSVをJSで解析し、`From` / `To` 列の `(HND/RJTT)` のような括弧内コードから空港を特定
   - d3 の地図投影（地球儀：Orthographic、平面：Natural Earth）で国境と大圏ルートを描画
   - 距離は2点間の大圏距離 × 地球半径 6,371 km で計算
   - 昼夜の影は、現在時刻から太陽が真上にある地点を計算し（NOAAの近似式）、その反対側を中心に薄い円を重ねて描画。1分ごとに更新
   - 読み込んだCSVは localStorage に保存し、次回開いたときに復元（言語、表示テーマ、航空会社コードのオン／オフも同様）
   - ルートの色は搭乗回数に応じて青緑→マゼンタのグラデーション（対数目盛り）。再生中も、同じ区間を飛ぶたびに色が深まります
   - 再生中は区間の長さに合わせて自動で拡大し、カメラが機体を追いかけます。着陸すると到着国の国旗（絵文字）を表示します

## iPhone・ほかの端末で見る（GitHub Pages）

`main` に push すると、GitHub Actions（`.github/workflows/pages.yml`）が空港・地図データを取得して `index.html` を作り、GitHub Pages に公開します。iPhone では公開URLを Safari で開き、共有ボタンの「ホーム画面に追加」でアプリのように使えます。

- 搭乗記録CSVはリポジトリに含めません（`.gitignore` で除外）。各端末のページ上で読み込み、その端末のブラウザに保存されます。
- 画面幅640px以下では、再生速度・テーマ・航空会社コード・言語を ⚙ ボタンの中にまとめます。地図は2本指で拡大・縮小でき、空港や線をタップすると詳細を表示します。

## 自分で作り直す（データ更新やコード改造をしたいとき）

Python 3.9以上が必要です。

```bash
pip install pycountry
mkdir -p work/data work/dl
# 空港データ
curl -L -o work/data/airports.csv https://raw.githubusercontent.com/davidmegginson/ourairports-data/main/airports.csv
# 航空会社の国（国旗の表示用）
curl -L -o work/data/airlines.dat https://raw.githubusercontent.com/jpatokal/openflights/master/data/airlines.dat
# 世界地図データ（2つの解像度）
mkdir -p work/dl/package
curl -L -o work/dl/package/countries-110m.json https://cdn.jsdelivr.net/npm/world-atlas@2.0.2/countries-110m.json
curl -L -o work/dl/package/countries-50m.json https://cdn.jsdelivr.net/npm/world-atlas@2.0.2/countries-50m.json

python3 tools/build_data.py work          # → work/data.js
python3 tools/build_page.py work/data.js  # → index.html
```

見た目や機能を変えるときは `src/template.html` を編集し、`build_page.py` を実行し直します。

- 色：`<style>` 冒頭の `:root` ブロック（ライト）と、その下の2つのダーク用ブロック。夜の影の濃さは `--night`
- 宇宙背景（地球儀表示のみ）：`draw()` 冒頭の `space` の部分と、その上で定義している星の模様 `starPat`・大気の光 `glow`
- フォント：`<style>` 冒頭の `--font-body`（本文：BIZ UDPゴシック）と `--font-data`（数字・空港コード：B612 Mono）、および先頭の Google Fonts の `<link>`
- CSVの列の読み取り：`<script>` 内の `toFlights()` 関数
- 日本語・英語の文言：`<script>` 内の `I18N` オブジェクト（`ja` と `en` に同じキーで並んでいます）
- 機種の分類（ナローボディ・ワイドボディ・4発機・リージョナル・ターボプロップ）：`aircraftClass()` 関数の正規表現
- ルートの色：`<style>` 冒頭の `--route-lo`（1回）と `--route`（最多）、計算は `routeT()`（対数目盛り）と `refreshRouteColors()`
- 機体アイコンの形：`AIRFRAMES`（全長・翼幅・後退角・エンジン位置などの数値）
- 再生の速さとズーム：`legMs()`（1×での1区間の飛行時間）、`GROUND_MS`（1×での着陸後に止まる時間）、`legZoom()`（区間ごとの拡大率）。1×／2×／3×ボタンの倍率は `S.speed` で、HTMLの `data-speed` の値を変えれば選べる倍率も変わります
- 星空の流れる向きと量：`patternTransform` の行（符号が向き、`1.6` が量）
- 線の太さ・透明度：`draw()` 関数内の `.attr("stroke-width", ...)` と `.attr("stroke-opacity", ...)`

## データの出典

- 空港：OurAirports（パブリックドメイン）
- 国境：Natural Earth（パブリックドメイン）／ world-atlas（ISC License）
- 航空会社の国：OpenFlights `airlines.dat`（Open Database License）
