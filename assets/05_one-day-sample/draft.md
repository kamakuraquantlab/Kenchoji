---
marketing: M06
series_step: 1
status: published
channel: Zenn
canonical_url: https://zenn.dev/kamakuraquant/articles/97a9941e5c0b0a
published_at: 2026-11-27
category: 取引システム開発・運用
topics: ["取引システム", "python", "データ分析", "暗号資産", "parquet"]
type: tech
---

# Komachi で1日分のデータを取ってきて遊ぶ

この記事は、連載の分類では「取引システム開発・運用」にあたります。

これまではクオンツ研究の記事を書いてきましたが、これからは研究の記事と並行して、取引システム開発の知見も発信していきます。システム開発の記事では、バックテストの構築、戦略の実装、本番運用の実践を扱っていく予定です。

今回はその初回として、Komachi で取ってきたデータファイルそのものを覗き、データの構造と読み方、可視化の仕方を紹介します。使うのは2026年6月14日（日曜、日本時間）の1日分です。GMOコインの取引所レバレッジ BTC/JPY（`GMO:BTC_JPY`）の板と約定を開き、価格と約定数量、スプレッドとボラティリティを図にします。最後に同じ日の Binance Spot BTC/USDT（`BINANCE:BTC_USDT`）の板を1ファイル加えて、2つの市場の気配を並べます。

## 1. Komachi の準備

Komachi の導入は、README の[クイックスタート](https://github.com/kamakuraquantlab/Komachi#1-クイックスタート)をご参照ください。README には[AI エージェントに任せる](https://github.com/kamakuraquantlab/Komachi#6-ai-エージェントに任せる)節もあり、Claude Code や Codex などのエージェントと一緒に導入を進められます。

## 2. 1日分を取ってくる

データは Komachi の保存先に置かれます。保存先は初期設定で決めたディレクトリです（既定は `$HOME/kamakuraquantlab-data`）。この記事のパスはこの既定値で示します。変更している場合は、ご自身の保存先に読み替えてください。

```sh
komachi download --market GMO:BTC_JPY --start 2026-06-14 --days 1
komachi import   --market GMO:BTC_JPY --start 2026-06-14 --days 1
```

2つのコマンドは、データの出どころが違います。

- `komachi download` は、鎌倉クオンツラボが収録したデータを取ってきます。Coincheck と bitbank の市場では、板（`OrderBook`）と約定（`Trade`）の両方が収録データです。`GMO:BTC_JPY` と `BINANCE:BTC_USDT` で取ってくるのは板です（Komachi の README にある `komachi markets` の表示例では、この2市場の dataset は `OrderBook` です）。
- `komachi import` は、取引所自身が公開している約定の履歴を取り込みます。Komachi が対応しているのは Binance と GMOコインで、GMO は[取引履歴データ](https://api.coin.z.com/data/trades/)、Binance は Binance Vision の日次ファイルが取り込み元です。取り込むのは約定（`Trade`）だけです。

## 3. どこに何が置かれたか

`local` で、保存先に何があるかを確かめます。

```sh
komachi local
```

```text
$HOME/kamakuraquantlab-data

market                   dataset     days  periods
GMO:BTC_JPY              OrderBook      1  2026-06-14
GMO:BTC_JPY              Trade          1  2026-06-14
```

この記事の CLI の出力は、実際の出力から手元の絶対パスだけを `$HOME/kamakuraquantlab-data` に置き換えて載せています。省いた所は `……（省略）` の形で示し、それ以外は出力のままです。

ファイルは次の位置にあります。1市場・1データセット・JSTの1日ごとに1つの Parquet ファイルです。

```text
$HOME/kamakuraquantlab-data/bronze/dataset=OrderBook/exchange=GMO/symbol=BTC_JPY/date=2026-06-14/data.parquet
$HOME/kamakuraquantlab-data/bronze/dataset=Trade/exchange=GMO/symbol=BTC_JPY/date=2026-06-14/data.parquet
```

`date=2026-06-14` は JST の1日で、UTC では6月13日15時から6月14日15時の直前までにあたります。ファイルの中の時刻 `ts` は UTC の Unix 秒（小数部あり）です。

### 3.1 約定（Trade）

`decode` は列の型と先頭の行を、そのまま表示します。

```sh
komachi decode --market GMO:BTC_JPY --date 2026-06-14 --dataset Trade --rows 5
```

```text
Schema:
  ts                   double
  side                 int64
  price                double
  size                 double
  dataset              dictionary<values=string, indices=int32, ordered=0>
  exchange             dictionary<values=string, indices=int32, ordered=0>
  symbol               dictionary<values=string, indices=int32, ordered=0>
  date                 dictionary<values=string, indices=int32, ordered=0>

First 5 row(s):
             ts  side       price   size dataset exchange   symbol        date
0  1.781363e+09     1  10292542.0  0.001   Trade      GMO  BTC_JPY  2026-06-14
1  1.781363e+09     1  10292143.0  0.020   Trade      GMO  BTC_JPY  2026-06-14
2  1.781363e+09     1  10292126.0  0.004   Trade      GMO  BTC_JPY  2026-06-14
3  1.781363e+09     1  10292307.0  0.001   Trade      GMO  BTC_JPY  2026-06-14
4  1.781363e+09     1  10289000.0  0.014   Trade      GMO  BTC_JPY  2026-06-14
```

ファイル自体の列は `ts`、`side`、`price`、`size` の4つです。後ろの4列はディレクトリ名（`dataset=…/exchange=…`）から読み取った列です。`side` は約定を起こした側（アグレッサー）で、0が買い、1が売りです。`size` の単位は BTC です。`ts` はこの表示では指数表記に丸められるので、時刻は `trades` で読みます。

```sh
komachi trades --market GMO:BTC_JPY --date 2026-06-14 --rows 5
```

```text
GMO:BTC_JPY  2026-06-14  Trade  19,675 trades  $HOME/kamakuraquantlab-data/bronze/dataset=Trade/exchange=GMO/symbol=BTC_JPY/date=2026-06-14/data.parquet

time (JST)    side             price            size
00:00:13.231  sell   10,292,542.0000      0.00100000
00:00:13.231  sell   10,292,143.0000      0.02000000
00:00:13.231  sell   10,292,126.0000      0.00400000
00:00:38.921  sell   10,292,307.0000      0.00100000
00:01:00.764  sell   10,289,000.0000      0.01400000

first 5 of 19,675. Use --rows N, or --tail for the end of the day.
```

この日の約定は19,675行です。先頭の3行は同じミリ秒に価格の異なる売りが並んでいます。1つの売り注文が板の複数の段に当たったようにも見えますが、注文を識別する列はないので、同じ注文かどうかはこのファイルからは判別できません。

### 3.2 板（OrderBook）

板の1行は、ある時刻の買い気配（bid）と売り気配（ask）を、価格の段ごとに並べたスナップショットです。

```sh
komachi decode --market GMO:BTC_JPY --date 2026-06-14 --dataset OrderBook --rows 3
```

```text
Schema:
  ts                   double
  bid0_price           double
  bid0_qty             double
  ……（bid1_price〜bid19_qty の38行を省略）
  ask0_price           double
  ask0_qty             double
  ……（ask1_price〜ask19_qty の38行を省略）
  dataset              dictionary<values=string, indices=int32, ordered=0>
  exchange             dictionary<values=string, indices=int32, ordered=0>
  symbol               dictionary<values=string, indices=int32, ordered=0>
  date                 dictionary<values=string, indices=int32, ordered=0>

First 3 row(s):
……（85列×3行の表を省略）
```

`bid0_price` から `bid19_price` まで、買い・売りそれぞれ20段の価格と数量が入っています。0段目が最良気配です。最良気配だけを時刻付きで読むなら `book` を使います。

```sh
komachi book --market GMO:BTC_JPY --date 2026-06-14 --rows 5
```

```text
GMO:BTC_JPY  2026-06-14  OrderBook  169,850 snapshots  $HOME/kamakuraquantlab-data/bronze/dataset=OrderBook/exchange=GMO/symbol=BTC_JPY/date=2026-06-14/data.parquet

time (JST)            best bid        best ask      spread
00:00:00.798   10,291,909.0000 10,293,289.0000  1,380.0000
00:00:01.808   10,291,909.0000 10,293,802.0000  1,893.0000
00:00:02.317   10,291,999.0000 10,293,420.0000  1,421.0000
00:00:02.823   10,291,999.0000 10,293,420.0000  1,421.0000
00:00:03.329   10,291,909.0000 10,293,802.0000  1,893.0000

first 5 of 169,850. Use --rows N, or --tail for the end of the day.
```

この日の GMO の板は169,850行で、間隔の中央値は約0.5秒でした。`book` の `spread` は ask−bid を価格の単位（ここでは円）で表したものです。

板には売り・買いそれぞれ20段の気配が入っていますが、ここでは最良買い気配と最良売り気配だけを表示しています。

## 4. 価格と約定数量を並べる

Komachi には作図の機能がないので、図は短い Python スクリプト（後述の `plot.py`）で描きます。ファイルの場所を Komachi に尋ね、読み込みと作図を pandas と Matplotlib で行います。

まず6月14日 12:40〜12:50 JST の10分間について、上段に板の最良気配と約定価格、下段に約定数量を、同じ時間軸で並べました。

![GMO BTC/JPY の最良気配・約定価格と10秒ごとの約定数量、2026年6月14日 12:40〜12:50 JST](https://raw.githubusercontent.com/kamakuraquantlab/Kenchoji/main/assets/05_one-day-sample/output/gmo-price-volume.png)

- 上段：青と橙の線は、板の各スナップショットの最良買い気配と最良売り気配（円）です。次のスナップショットまで値を保った階段として描いています。緑の上向き三角は買いの約定、赤の下向き三角は売りの約定の価格です。
- 下段：10秒ごとの約定数量の合計（BTC）を、買い（緑）と売り（赤）に分けて積み上げた棒です。価格の軸とは別の軸です。約定のない10秒は高さ0です。

この10分間の約定は151件（買い74件、売り77件）、合計4.234 BTC でした。いちばん高い棒は12:44:50〜12:45:00の1.515 BTC で、ほとんどが買いです。上段でも、同じ時刻に価格の違う買いの約定が縦に並び、その直後に気配が上に動いています。約定は数件の大きな塊に集まり、その間の数十秒は約定のない時間が続きます。1日全体の約定数量は335.757 BTC でした。

## 5. スプレッドとボラティリティを1枚に

同じ板から、スプレッドと実現ボラティリティを1分単位で求めて重ねました。どちらもベーシスポイント（bps、1 bps＝0.01%）なので、同じ縦軸に描けます。

![GMO BTC/JPY のスプレッドと30分実現ボラティリティ、2026年6月14日 JST](https://raw.githubusercontent.com/kamakuraquantlab/Kenchoji/main/assets/05_one-day-sample/output/gmo-spread-vol.png)

- 各分の値は、その分に最後に記録された有効な板から取ります。有効とは、最良気配の bid と ask がどちらも有限の数で、bid>0 かつ ask≥bid であることです（この日の GMO と Binance の板では全行が該当しました）。
- スプレッド（青）＝(ask−bid)÷仲値×10,000。仲値は (bid+ask)÷2 です。
- ボラティリティ（橙）＝連続する1分仲値の対数リターンについて、直近30本の二乗和の平方根×10,000。年率換算はしていません。
- 板のない分は値を埋めず、その分を含む計算は空欄にします。この日は全1,440分に板がありました。ボラティリティは30本のリターンがそろう00:30から描かれ、値は1,410個です。

この日のスプレッドの中央値は1.78 bps、30分ボラティリティの中央値は14.4 bps、最大は43.6 bpsでした。スプレッドは1日を通しておおむね4 bps以下に収まっています。一方、ボラティリティは時間帯によって3倍以上動きます。ボラティリティの値は1分という測定間隔と30分という窓を選んだ結果で、[ボラティリティの記事](https://zenn.dev/kamakuraquant/articles/c054d44d00f04e)で見たとおり、間隔を変えれば水準も変わります。

## 6. もう1ファイルで、Binance との関係を調べる

GMO だけを眺めていると、この値動きが国内だけのものか、海外の市場と一緒に動いているのかが気になってきます。同じ日の Binance の板を1ファイル加えて、関係を見てみましょう。

```sh
komachi download --market BINANCE:BTC_USDT --start 2026-06-14 --days 1
komachi local
```

```text
$HOME/kamakuraquantlab-data

market                   dataset     days  periods
BINANCE:BTC_USDT         OrderBook      1  2026-06-14
GMO:BTC_JPY              OrderBook      1  2026-06-14
GMO:BTC_JPY              Trade          1  2026-06-14
```

置き場所も形式も GMO の板と同じなので、同じ `book` でそのまま読めます。

```sh
komachi book --market BINANCE:BTC_USDT --date 2026-06-14 --rows 5
```

```text
BINANCE:BTC_USDT  2026-06-14  OrderBook  856,710 snapshots  $HOME/kamakuraquantlab-data/bronze/dataset=OrderBook/exchange=BINANCE/symbol=BTC_USDT/date=2026-06-14/data.parquet

time (JST)            best bid        best ask      spread
00:00:00.014       64,220.9600     64,220.9700      0.0100
00:00:00.114       64,220.9600     64,220.9700      0.0100
00:00:00.214       64,220.9600     64,220.9700      0.0100
00:00:00.314       64,220.9600     64,220.9700      0.0100
00:00:00.414       64,220.9600     64,220.9700      0.0100

first 5 of 856,710. Use --rows N, or --tail for the end of the day.
```

Binance の板は0.1秒間隔で、この日は856,710行でした。

### 6.1 2つの市場の気配を1つのグラフに

GMO はレバレッジ取引の円建て、Binance は現物の USDT 建てです。通貨が違うので、価格をそのまま同じ軸に載せることはできません。そこで、市場ごとに自分自身の基準の仲値を決め、そこからの対数の差を bps で表しました。

- 基準：12:40:00 JST の時点で最後に記録された有効な板の仲値（GMO は12:39:59.989の10,337,642.5円、Binance は12:39:59.914の64,483.785 USDT）。
- 縦軸：10,000×ln(気配÷その市場の基準仲値)。単位は bps です。
- 4本の線：GMO の bid と ask（実線）、Binance の bid と ask（破線）。どれも板のスナップショットごとの階段です。

![GMO BTC/JPY と Binance BTC/USDT の最良気配を、それぞれ12:40の仲値を基準に bps で表したもの、2026年6月14日 12:40〜12:50 JST](https://raw.githubusercontent.com/kamakuraquantlab/Kenchoji/main/assets/05_one-day-sample/output/gmo-binance-quotes.png)

時間帯は、価格と約定数量の図と同じ10分間です。Binance の bid と ask はほぼ1本に重なって見えます。この10分間のスプレッドの中央値は Binance が0.002 bps（呼値の0.01 USDT）、GMO が2.60 bpsでした。12:43台の下落や12:47台の上昇のように、大きな動きは両市場でほぼ同じ時間帯に現れています。一方、線の上下の位置の差、たとえば GMO の線が Binance の線より上にある時間は、この図では解釈しません。その差には、基準とした時点の仲値の取り方、円と USDT の為替、レバレッジ取引と現物の価格差が混ざっていて、この図からは区別できないからです。

### 6.2 1日のリード・ラグ

この日1日について、両市場の1秒ごとの仲値リターンを作り、Binance 側を前後にずらして GMO 側との相関を計算しました。

- 各秒の値は、その秒に最後に記録された有効な板の仲値です。板のない秒は埋めずに欠測とします。
- リターンは、連続する2秒の仲値の対数差です。どちらかの秒が欠測ならそのリターンも欠測です。
- ずれ（ラグ）は −5秒から+5秒までです。**プラスのラグは、Binance の数秒前のリターンと GMO の現在のリターンの組み合わせです。** プラス側で相関が高ければ、Binance の動きが先に現れていることになります。
- 両方がそろった秒だけを使います。板のあった秒は GMO が86,157秒、Binance が86,396秒（86,400秒中）で、組み合わせの数はラグごとに85,911〜85,916でした。

![GMO BTC/JPY と Binance BTC/USDT の1秒仲値リターンのリード・ラグ、2026年6月14日 JST](https://raw.githubusercontent.com/kamakuraquantlab/Kenchoji/main/assets/05_one-day-sample/output/lead-lag.png)

相関はラグ0秒で0.365、+1秒で0.391と、この2点に集中しています。−1秒（GMO が先）は0.084、それ以外のラグは0.07未満でした。1日分だけで検定もしていないので、これは読み方の例です。1秒刻みでは秒未満の先行の位置は分かりません。100ミリ秒刻みでの測定は[リード・ラグの記事](https://zenn.dev/kamakuraquant/articles/1291db5844632f)で扱っています。

## 7. 自分で確かめるには

図と数値は、スクリプト1本で作りました。上の `download` と `import` で保存先に3つのファイルがそろった後、作業用のディレクトリに `plot.py` を保存し、そこで実行します。

```sh
python -m pip install pyarrow==22.0.0 pandas==2.3.3 numpy==2.3.3 matplotlib==3.9.2
curl -fsSLO https://raw.githubusercontent.com/kamakuraquantlab/Kenchoji/main/assets/05_one-day-sample/plot.py
python plot.py --out output
```

- 確認した環境は Python 3.13、Komachi 0.8.1 です。
- `plot.py` は `komachi.bronze.file(市場, データセット, 日付)` で、保存先にあるファイルの場所を受け取ります。ファイルが足りなければ、Komachi の `MissingData` エラーで止まります。
- 出力は `output/` の `gmo-price-volume.png`、`gmo-spread-vol.png`、`gmo-binance-quotes.png`、`lead-lag.png`、`lead-lag.csv`（ラグ別の相関と組み合わせ数）、`plot.log`（行数・件数・中央値などの記録）です。

[図の生成コード](https://github.com/kamakuraquantlab/Kenchoji/blob/main/assets/05_one-day-sample/plot.py) · [ラグ別相関](https://github.com/kamakuraquantlab/Kenchoji/blob/main/assets/05_one-day-sample/output/lead-lag.csv) · [記録した実行結果](https://github.com/kamakuraquantlab/Kenchoji/blob/main/assets/05_one-day-sample/output/plot.log)

使ったデータの収録範囲（マーケット、期間、欠測）とファイル仕様は [Market Archive](https://kamakuraquantlab.jp/tsurugaoka/) に、Komachi と Hase の使い方は[ツールのページ](https://kamakuraquantlab.jp/tool/)にまとめています。

*データ: 鎌倉クオンツラボ*  
*測定コードと出力: [GitHub](https://github.com/kamakuraquantlab/Kenchoji/tree/main/assets/05_one-day-sample)*
