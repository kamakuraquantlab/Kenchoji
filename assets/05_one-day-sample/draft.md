---
marketing: M06
series_step: 1
status: draft
channel: Zenn
source: Kamakura article/marketing/M06_one-day-sample/draft.md @ f3b4d69
---

# ビットコインの板情報と約定履歴、1日分で何ができる？

## 前の問いから

ここまでの4本は、四つの話題を扱いました。[スプレッドと手数料](https://zenn.dev/kamakuraquant/articles/59a62dcdce7ef2)、[測定間隔で変わるボラティリティ](https://zenn.dev/kamakuraquant/articles/c054d44d00f04e)、[値動きが往復の費用を超えるか](https://zenn.dev/kamakuraquant/articles/8426db0c74ebf1)、そして [Binance と国内市場のリード・ラグ](https://zenn.dev/kamakuraquant/articles/1291db5844632f)です。集計期間は記事ごとに異なり、1日を単位に何日も並べたものも、同じ月を1年離して比べたものもありました。

期間が長くなるほど、単位の取り違えや時刻のずれは集計の中に埋もれます。そこで今回は、日本時間（JST）の1日だけを開きます。対象は GMOコインの取引所レバレッジ BTC/JPY、2026年6月14日（日曜）です。1行ずつ読み、これまでの記事で使った量のうちスプレッド、実現ボラティリティ、2市場のラグ相関を同じ日の図にして、取引所の公開約定データと照合するところまで進めます。図はスプレッドとボラティリティを並べるだけで、トリプルバリアのラベルは計算しません。日曜の1日は代表的な日ではありません。ここで確かめるのはデータの読み方と、図を再現できるかどうかです。

## 公開約定だけで始める

GMOコインは日ごとの約定データを「取引履歴 (trades)」として公開しています。Komachi の `import` はこのファイルを取得し、JSTの日付と共通の Parquet スキーマに区切り直します。この取り込みで得られるのは約定（`Trade`）だけで、過去の板はこの経路では得られません。取引所が配信する現在の板のスナップショットは、これとは別のものです。手元のデータと混ざらないよう、空のディレクトリを `--root` に指定します。 [GMOコインの取引履歴データ](https://api.coin.z.com/data/trades/) · [Komachi](https://github.com/kamakuraquantlab/Komachi)

```sh
python -m pip install kamakuraquantlab-komachi==0.8.1 duckdb==1.4.4 pandas==2.3.3 matplotlib==3.9.2
public_root="$(mktemp -d)"
komachi --root "$public_root" import --market GMO:BTC_JPY --start 2026-06-14 --days 1
komachi --root "$public_root" trades --market GMO:BTC_JPY --date 2026-06-14 --rows 5
komachi --root "$public_root" stats --market GMO:BTC_JPY --date 2026-06-14 --dataset Trade
```

この日の取り込み結果は19,675行で、最初の約定は 00:00:13.231 JST でした。1行には時刻 `ts`（UTCのUnix秒、小数部あり）、売買方向 `side`、価格 `price`、数量 `size` が入っています。先頭の3行は同じミリ秒に価格の異なる売りが並びます。同時刻の行の順序を決めるには、Parquet の行番号も使います。JSTの1日は、UTCの前日15時から当日15時の直前までです。

## 板と約定のファイルをそろえる

スプレッドやボラティリティを描くには、同じ市場・同じ日の板（`OrderBook`）も必要です。板の1行は、ある時点の買い気配（bid）と売り気配（ask）を価格の段ごとに並べたスナップショットで、`bid0_price`、`bid0_qty`、`ask0_price` のように段番号付きの列に入っています。0段目が最良気配です。

以下の手順の前提は、Komachi のデータルートに `GMO:BTC_JPY` の2026年6月14日の `OrderBook` と `Trade` があることだけです。データルートは Komachi を最初に使うときに指定したディレクトリで、ファイルは次の位置にあれば読めます。本稿の図と数値は、この配置に置いた手元のファイルから作りました。

```text
<データルート>/bronze/dataset=OrderBook/exchange=GMO/symbol=BTC_JPY/date=2026-06-14/data.parquet
<データルート>/bronze/dataset=Trade/exchange=GMO/symbol=BTC_JPY/date=2026-06-14/data.parquet
```

ファイルがまだなければ、`komachi download --market GMO:BTC_JPY --start 2026-06-14 --days 1` でこの位置に置けます。ファイルがあれば、次のコマンドで中身を確かめます。

```sh
komachi decode --market GMO:BTC_JPY --date 2026-06-14 --dataset OrderBook --rows 3
komachi trades --market GMO:BTC_JPY --date 2026-06-14 --rows 5
komachi book --market GMO:BTC_JPY --date 2026-06-14 --rows 5
```

`decode` は列の型と先頭行、`book` は各時刻の最良気配を表示します。

## 1日の動きと2種類のローソク足

```sh
python one-day.py --date 2026-06-14 --market GMO:BTC_JPY
```

![GMO BTC/JPY の最良気配・スプレッド・実現ボラティリティと2種類の足](https://raw.githubusercontent.com/kamakuraquantlab/Kenchoji/main/assets/05_one-day-sample/output/market-day.png)

上の3段は、各分の最後の有効な最良買い気配と最良売り気配、仲値に対するスプレッド、直近30分の実現ボラティリティです。スプレッドは (ask−bid)÷仲値をベーシスポイント（bps、1 bps＝0.01%）に換算しています。ボラティリティは、連続した1分仲値の対数リターンの二乗和の平方根です。欠けた分は価格を埋めず、計算に必要な30本がそろうまで空欄になります。ボラティリティの記事で見たとおり、この値は1分という測定間隔を選んだ結果で、間隔を変えれば水準も変わります。

下の2段は正午から1時間の約定です。1分足は時計で区切り、100約定足はその日の先頭から約定を100件ずつまとめます。縦線の細い部分が高値と安値、太い部分が始値と終値です。1分足では約定のない分を描かず、100約定足では1本がカバーする時間が取引の活発さで変わります。1日全体では、有効な最良気配が全1,440分にあり、約定は19,675行、1分足は1,369本、100約定足は197本でした。図に描いたのはこのうち正午から1時間分の足です。100約定足の最後には100件未満の足も残しています。 [図の生成コード](https://github.com/kamakuraquantlab/Kenchoji/blob/main/assets/05_one-day-sample/one-day.py)

## 次の日と比べる

翌日の月曜も同じように描けます。必要なのは同じ市場の6月15日の板と約定で、同じ配置にあれば次の1行で描けます。まだなければ `komachi download --market GMO:BTC_JPY --start 2026-06-15 --days 1` で置きます。

```sh
python one-day.py --date 2026-06-15 --market GMO:BTC_JPY --out another-day
```

翌日の約定は1日全体で38,318行で、日曜の約2倍でした。同じ24時間でも、時間で区切る足と件数で区切る足では1本ずつの意味が変わります。2日だけでは曜日の差とは言えません。

## もう1市場でリード・ラグを試す

`--reference` を付けると、同じ日の Binance Spot BTC/USDT の板と比べます。データルートには、GMO の2ファイルに加えて `BINANCE:BTC_USDT` の同日の `OrderBook` が必要です。公開約定だけでは仲値を作れないため、この図は描けません。Binance の板がまだなければ `komachi download --market BINANCE:BTC_USDT --start 2026-06-14 --days 1` で同じ配置に置きます。

```sh
python one-day.py --date 2026-06-14 --market GMO:BTC_JPY --reference BINANCE:BTC_USDT
```

![GMO と Binance の1秒仲値リターンのリード・ラグ](https://raw.githubusercontent.com/kamakuraquantlab/Kenchoji/main/assets/05_one-day-sample/output/lead-lag.png)

両市場で各秒の最後の板から仲値の1秒リターンを求め、Binance 側を前後にずらして相関を計算します。プラス1秒は、Binance の1秒前のリターンと GMO の現在のリターンの比較です。この日は0秒が0.365、プラス1秒が0.391で、ほかのずれは0.09未満でした。この図は最良気配の仲値を1秒刻みで比べる、読み方の例です。リード・ラグの記事の主測定は数量を指定して板をたどった価格を100ミリ秒刻みで比べたもので、1秒刻みでは500ミリ秒と600ミリ秒を区別できないことも示しました。この1日の図から、6月の秒未満の先行の位置や大きさを推定することはできません。時刻差には取引所や記録側の時計、更新頻度、円建てとUSDT建ての違いも影響します。 [ラグ別相関とペア数](https://github.com/kamakuraquantlab/Kenchoji/blob/main/assets/05_one-day-sample/output/lead-lag.csv)

## 取引所の公開約定データと照合する

手元の約定ファイルが取引所の公開データと同じ内容かは、行単位で確かめられます。GMO はレバレッジの BTC/JPY、Binance は Binance Vision の Spot BTCUSDT の個別約定を、手元のデータルートとは別のディレクトリに取り込みます。 [Binance公開データの仕様](https://github.com/binance/binance-public-data)

```sh
official_root="$(mktemp -d)"
komachi --root "$official_root" import --market GMO:BTC_JPY --start 2026-06-14 --days 1
data_root="$(python -c 'from komachi import data_root; print(data_root())')"
key='bronze/dataset=Trade/exchange=GMO/symbol=BTC_JPY/date=2026-06-14/data.parquet'
python compare-trades.py "$data_root/$key" "$official_root/$key"
```

Binance では市場を `BINANCE:BTC_USDT`、パスを `exchange=BINANCE/symbol=BTC_USDT` に変えます。`compare-trades.py` は `ts`、`side`、`price`、`size` の4列で両ファイルを多重集合として比べ、左右の行数と片側だけにある行数を出します。同一内容の行が複数あれば、その件数まで比べます。検証に使ったファイルでは、この日の GMO 19,675行、Binance 1,439,049行が、公開約定を取り込んだファイルと一致しました。照合できるのは約定だけです。板を照合するには、同じ市場・時刻の独立した板の記録が別に必要です。 [照合コード](https://github.com/kamakuraquantlab/Kenchoji/blob/main/assets/05_one-day-sample/compare-trades.py) · [照合結果](https://github.com/kamakuraquantlab/Kenchoji/blob/main/assets/05_one-day-sample/output/official-trades.tsv)

## 自分で確かめるには

使うのは Komachi 0.8.1、DuckDB 1.4.4、pandas 2.3.3、Matplotlib 3.9.2 です。必要なデータは次のとおりです。

| 試すこと | 必要なファイル（JST 2026年6月14日） | Komachi のコマンド |
|---|---|---|
| 約定を1行ずつ読む | `GMO:BTC_JPY` の `Trade` | 公開データの `import`、またはデータルートの既存ファイル |
| 1日の図と2種類の足 | `GMO:BTC_JPY` の `OrderBook` と `Trade` | データルートの既存ファイル。なければ `download` |
| リード・ラグ | 上記に加えて `BINANCE:BTC_USDT` の `OrderBook` | 同上 |
| 公開約定との照合 | 照合したい `Trade` と、別ルートへの `import` | `import` |

翌日の比較には、同じ市場の6月15日分を用意します。図と照合の数値は手元のファイルで再現したもので、`download` で取り直したファイルとの一致はこの記事では確かめていません。手元のファイルが取引所の公開約定と一致するかは、上の照合で確かめられます。図の数値は、`one-day.py` が標準出力に出す分数・行数・足の本数と、`lead-lag.csv` のラグ別相関で確認できます。 [記録した実行結果](https://github.com/kamakuraquantlab/Kenchoji/blob/main/assets/05_one-day-sample/output/one-day.log)

| 節 | スクリプト | 読むもの | 出力 |
|---|---|---|---|
| 1日の動き、次の日、リード・ラグ | [one-day.py](https://github.com/kamakuraquantlab/Kenchoji/blob/main/assets/05_one-day-sample/one-day.py) | Komachi のデータルートにある板・約定の Parquet | `market-day.png`、`lead-lag.png`、`lead-lag.csv`、標準出力 |
| 公開約定との照合 | [compare-trades.py](https://github.com/kamakuraquantlab/Kenchoji/blob/main/assets/05_one-day-sample/compare-trades.py) | 2つの約定 Parquet | 行数と片側だけの行数（標準出力） |

Komachi が置くファイルの形式やデータの範囲は [kamakuraquantlab.jp](https://kamakuraquantlab.jp/) からたどれます。

## 次の問いへ

1日分を開くと、同じものがいくつもの名前で呼ばれていることに気づきます。GMO は約定のファイルを「取引履歴」と呼び、図では「板情報」を `bid0_price` のような列として読みました。BTC/JPY という表記も、現物とレバレッジのどちらを指すかは書き分けないと分かりません。次の回では計算を休み、記事やデータで使う言葉が、どこまで同じものを指し、どこから別のものになるかを整理します。
