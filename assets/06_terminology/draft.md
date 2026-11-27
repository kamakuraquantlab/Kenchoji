---
marketing: M09
series_step: 2
status: draft
channel: Zenn
---

# 「暗号資産」と「仮想通貨」、「板情報」と「L2」— 同じものを指す言葉と、指さない言葉

## 1. 前の問いから

1日分の板と約定を開くと、同じものに名前がいくつもあることに気づきます。取引所の画面では「板」、英語の資料では order book、データでは `bid0_price` の列です。GMOコインは公開している約定データを「取引履歴」と呼び、日本語の記事では「約定履歴」と書くことが多いでしょう。今回は計算を休み、このシリーズで使う言葉を整理します。どの言い換えなら意味が変わらず、どこから別のものを指すのかを確かめておけば、次から列と時刻を正規化するときに迷いません。

## 2. 法令上の名前は、ある日付で変わった

金融庁は、資金決済法の改正（令和2年5月1日施行）により、法令上「仮想通貨」が「暗号資産」へ呼称変更されたと説明しています。法令や取引所の正式な説明で「暗号資産」が使われるのはこのためです。これは法令上の呼称の変更で、日常の会話や記事で「仮想通貨」と書かれたものが、いつも法令上の定義と同じ範囲を指すとは限りません。 [金融庁「暗号資産の利用者のみなさまへ」](https://www.fsa.go.jp/policy/virtual_currency/index.html)

一方で、読み手の言葉は同じ日に切り替わったわけではありません。筆者は2026年11月18〜23日に、自分で選んだ1,360通りの検索語の組み合わせについて、検索候補や関連する検索語、結果ページのタイトルなどを記録しました。筆者の判定基準では、「暗号資産」より「仮想通貨」、「BTC」より「ビットコイン」が優勢でした。検索の回数を測ったものではなく、分母も筆者が選んだ検索で、時期や環境でも変わる小さな観測です。それでも、二つの呼び方がまだ並んで使われている様子は見えます。本文では正式名の「暗号資産」を使い、見出しや導入で「仮想通貨」が通じやすい場面があることも認めておきます。

## 3. 言い換えてよい言葉、区別すべき言葉

| 日常の言葉 | このシリーズでの言葉・列 | 同じか | 違いが出るところ |
|---|---|---|---|
| ビットコイン / BTC | `BTC`（資産） | 同じ資産 | 市場の名前ではない。どの取引所・どの通貨建てかは別に書く |
| BTC/JPY | `GMO:BTC_JPY`、`GMO:BTC_SPOT` など | 場合による | GMOコインの取引所では現物とレバレッジの両方に BTC/JPY がある。このシリーズでは `GMO:BTC_JPY` がレバレッジ、`_SPOT` が現物 |
| Binance Spot の BTCUSDT | `BINANCE:BTC_USDT` | 同じ市場 | 「BTCUSDT」だけでは先物などの派生商品も指しうる。建値は USDT で円ではなく、国内市場と価格を直接引き算できない |
| 板 / 板情報 / オーダーブック | `OrderBook` | おおむね同じ | 「板」は画面表示も指す。データでは時点ごとのスナップショット |
| 最良気配 / L1 | `bid0_price`、`ask0_price`（数量は `bid0_qty`、`ask0_qty`） | おおむね同じ | L1 は最良気配の数量を含むこともある。スプレッドの計算には価格の2列で足りる |
| 板の厚み / L2 | `bid{n}_price`、`bid{n}_qty` などの段 | おおむね同じ | L2 は価格の段ごとに集約した数量で、板の厚みを測るのに使う。個々の注文（L3）ではなく、収録した段より奥は分からない |
| フル板 | — | 違う | 全価格帯を意味しがちだが、ファイルにあるのは決まった段数まで |
| 約定履歴 / 取引履歴 | `Trade` | 場合による | 市場全体の約定なら同じ。口座画面の「取引履歴」は自分の注文や入出金の記録を指すこともある |
| 1日 | `date=`（JSTの日付） | 場合による | ファイル内の `ts` は UTC の Unix 秒。Binance Vision の日次ファイルは UTC で区切る |

「BTC/JPY のスプレッド」と書いただけでは、どの市場かが決まりません。[スプレッドと手数料の記事](https://zenn.dev/kamakuraquant/articles/59a62dcdce7ef2)では、GMOコインの同じ銘柄が現物とレバレッジに分かれ、手数料体系もスプレッドも異なることを測りました。言葉としては一つでも、データでは別の市場です。

「L2」もよく使われますが、厳密な意味は資料によって揺れます。このシリーズでは、価格の段ごとに集約した数量を、決まった段数だけ時点ごとに記録したものを L2 と呼びます。個々の注文の到着や取消の順序は含みません。市場IDの書き方や時刻の扱いは [kamakuraquantlab.jp](https://kamakuraquantlab.jp/) からたどれる説明と同じ規則にそろえています。

## 4. 自分で確かめるには

言葉と列の対応は、公開約定1日分で確かめられます。Komachi で GMOコインの公開データを取り込み、列の型と先頭行を表示します。 [Komachi](https://github.com/kamakuraquantlab/Komachi) · [GMOコインの取引履歴データ](https://api.coin.z.com/data/trades/)

```sh
python -m pip install kamakuraquantlab-komachi==0.8.1
public_root="$(mktemp -d)"
komachi --root "$public_root" import --market GMO:BTC_JPY --start 2026-06-14 --days 1
komachi --root "$public_root" decode --market GMO:BTC_JPY --date 2026-06-14 --dataset Trade --rows 2
komachi --root "$public_root" stats --market GMO:BTC_JPY --date 2026-06-14 --dataset Trade
```

GMOコインのレバレッジ BTC/JPY の「取引履歴」が、`dataset=Trade`、`exchange=GMO`、`symbol=BTC_JPY`、`date=2026-06-14` の1ファイルになり、主な列は `ts`、`side`、`price`、`size` です（ほかに市場と日付を表す列があります）。`stats` の時刻範囲は UTC で表示され、最初の約定の 2026-06-13T15:00:13.231 から始まります。JSTの6月14日の区切りが、UTCの前日15:00だからです。板の列名を見るには、同じ日の `OrderBook` を Komachi のデータルートに置いて `--dataset OrderBook` を指定します。

使ったデータの収録範囲（マーケット、期間、欠測）とファイル仕様は [Market Archive](https://kamakuraquantlab.jp/tsurugaoka/) に、Komachi と Hase の使い方は[ツールのページ](https://kamakuraquantlab.jp/tool/)にまとめています。

*データ: 鎌倉クオンツラボ*  
*測定コードと出力: [GitHub](https://github.com/kamakuraquantlab/Kenchoji/tree/main/assets/06_terminology)*
