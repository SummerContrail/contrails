# Contrails の仕組み（図解）

## 1. 全体の流れ

```
【作るとき】Python で実行。データやコードを変えたときだけ

  OurAirports        OpenFlights        Natural Earth           world-atlas            pycountry
  airports.csv       airlines.dat       populated_places        countries-110m/50m     country codes
       │                  │                  │                       │                     │
       └──────────────────┴──────────────────┼───────────────────────┴─────────────────────┘
                                             ▼
                                 ┌──────────────────────┐
                                 │ tools/build_data.py  │   空港・航空会社の国・都市の人口・国境・国コード
                                 └──────────┬───────────┘
                                            ▼
                                 ┌──────────────────────┐
                                 │ work/data.js  1.3 MB │   データ一式（作り直しの材料。消さない）
                                 └──────────┬───────────┘
  ┌──────────────────────┐                  │
  │ src/template.html    │                  │                ★ 手で直すのはここだけ
  │  ... /*DATA*/ ...    │                  │
  └──────────┬───────────┘                  │
             └─────────────┬────────────────┘
                           ▼
                ┌──────────────────────┐
                │ tools/build_page.py  │   /*DATA*/ を data.js の中身で置き換える
                └──────────┬───────────┘
                           ▼
                ┌──────────────────────┐
                │ index.html   1.4 MB  │   完成版（直接は直さない）
                └──────────┬───────────┘
                           │
【見るとき】ブラウザの中だけで動く。サーバー不要
                           ▼
                ┌──────────────────────┐
                │ browser              │ ◀──  flightdiary_*.csv
                │ (Chrome / Safari)    │      myFlightradar24 から書き出した搭乗記録
                └──────────────────────┘      ページ上で読み込む。外部には送信されない
```

### 公開（GitHub Pages）

```
  git push (main)
        │
        ▼
  GitHub Actions  .github/workflows/pages.yml
        │   素材をダウンロード → build_data.py → build_page.py
        ▼
  GitHub Pages ──▶ https://summercontrail.github.io/contrails/
                   Mac / iPhone の Safari・Chrome で開く
```

リポジトリに入るのはコードと説明だけです。`index.html`・`work/`・`data/`（自分の搭乗記録CSV）は `.gitignore` で除外しています。

## 2. template.html と index.html の違い

行数はほぼ同じですが、サイズが約14倍違います。`/*DATA*/` の1行が、1行あたり最大数十万文字のデータ6行に置き換わるためです。

```
  src/template.html                     index.html
  1,595 lines / 105 KB                  1,616 lines / 1.4 MB
  ┌─────────────────────────┐           ┌─────────────────────────┐
  │                         │           │ <!doctype> <head> ...   │  +12 lines
  │ <title> <style> CSS     │ ────────▶ │ <title> <style> CSS     │  same
  │ <script>/*DATA*/        │ ────────▶ │ <script>                │
  │                         │           │   AIRPORTS_RAW  airports│  6 lines
  │                         │           │   CC_NUM        codes   │  1.3 MB
  │                         │           │   AIRLINE_CC    airlines│
  │                         │           │   CITIES_RAW    cities  │
  │                         │           │   WORLD_TOPO_110 map    │
  │                         │           │   WORLD_TOPO_50  map    │
  │ <script> JS (app code)  │ ────────▶ │ <script> JS (app code)  │  same
  │                         │           │ </body></html>          │  +3 lines
  └─────────────────────────┘           └─────────────────────────┘
```

- 左の template.html は、人が読んで直すためのファイルです。
- 右の index.html は、そのまま開いて使うための完成品で、スクリプトが毎回作り直します。
- そのため、**index.html を直接直しても、次に作り直したときに消えます。**

## 3. ファイル一覧

```
flight-atlas/
├── index.html               完成版。ダブルクリックで開く        ← 生成物
├── places.js                足あと用の都市データ（開いたときだけ読む）← 生成物
├── src/
│   └── template.html        ページ本体 HTML / CSS / JS          ← 編集するのはここ
├── tools/
│   ├── build_data.py        素材 → work/data.js
│   ├── build_places.py      GeoNames の都市 → work/places.js（足あと用）
│   └── build_page.py        template.html + data.js → index.html
├── work/
│   ├── data/  dl/           ダウンロードした素材
│   └── data.js              データ一式（build_page.py の材料）
├── data/
│   └── flightdiary_*.csv    自分の搭乗記録（日付つき。最新を使う）
├── sample_flights.csv       デモ用の架空の記録
├── .venv/                   Python 環境（pycountry 入り）
├── .github/workflows/       GitHub Pages への自動公開
├── README.md                詳しい説明
└── HOW_IT_WORKS.md          この図
```

## 4. やりたいこと別の手順

| やりたいこと | 手順 |
|---|---|
| 地図を見る | `index.html` か公開URLをブラウザで開き、最新の `data/flightdiary_*.csv` を読み込む |
| 搭乗記録を更新する | myFlightradar24 から CSV を書き出し、ページ上で読み込み直す（作り直し不要） |
| 見た目や機能を変える | `src/template.html` を編集 → `python3 tools/build_page.py work/data.js` |
| iPhone で見る | 変更を commit して GitHub に push → 数分後に公開URLを Safari で開く |
| 空港・都市などのデータを新しくする | README の手順で素材を取得 → `build_data.py` → `build_page.py` |

## 注意

`work/data.js` は `index.html` を作り直すのに必要です。消さないでください。
消えてしまった場合は、`work/data/` と `work/dl/` の素材から `build_data.py` で作り直せます。素材も消えた場合は、README の手順でダウンロードし直します。
