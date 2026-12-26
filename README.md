# Kenchoji

鎌倉クオンツラボの記事と、検証に使った分析スクリプト・図表・集計結果を公開するリポジトリです。

公式サイト: https://kamakuraquantlab.jp/

## 公開までの流れ

記事の起草は非公開のリポジトリ（Kamakura `article/`）で行い、このリポジトリでは新しい記事を書き始めません。

1. 非公開リポジトリで人と反復し、人が完成度95%と承認します。
2. 人が移管の時期を明示して判断したら、記事のフォルダをこのリポジトリの `assets/NN_slug/` へ移動します（コピーではなく移動で、非公開側に正本を残しません）。以後の正本は `assets/NN_slug/draft.md` です。
3. このリポジトリは公開リポジトリです。移動してもローカルにある間はネットに出ませんが、push すると Zenn に未公開でも GitHub 上で誰でも読めます。push は人の承認があるときだけ行います。
4. `assets/` で人と一緒に、日本語の仕上げ、スクリプトの再現性、リンクを最終確認します。
5. 人が公開を承認してから `articles/<slug>.md` を作り、下の「Zenn 自動デプロイ」の手順で公開します。
6. 公開後の訂正は `assets/` の正本で行い、同じ slug の `articles/` を再生成して、承認された push で Zenn を更新します。

`assets/05_one-day-sample/`・`assets/06_terminology/` と、対応する `articles/` の2ファイルは、この流れより前からある既存 slug のため、そのままの配置を保ちます。05は2026-11-27に公開承認済み、06は2026-12-25に公開しました。

記事ごとの `assets/NN_slug/` には、本文を `draft.md` に置きます。
分析を伴う記事には、スクリプト、必要なライブラリ、実行方法、測定対象の期間を記載します。
本文には、スクリプトの置き場所として**このリポジトリの該当ディレクトリの URL** を書きます。
下書きのままのリポジトリ内パス（`assets/NN_slug/`）では、Zenn の読者は辿り着けません。
認証情報、非公開のインフラ情報、再配布が認められていない市場データは公開しません。

公開後は、公開日と Zenn の記事 URL を記録します。
その後の訂正は、このリポジトリと Zenn の両方に反映します。
読者向けの正式な公開先は Zenn です。Zenn への反映は GitHub 連携の自動デプロイで行います（末尾の「Zenn 自動デプロイ」を参照）。

## 記事の分類

2026-11-29 から、記事を主目的で次の三つに分け、各記事の導入で分類を示し、分類タグを一つ付けます。

| 分類 | 分類タグ | 扱う内容 | このリポジトリの記事 |
|---|---|---|---|
| クオンツ研究 | `クオンツ研究` | 市場分析、定量検証、戦略・仮説の研究 | 01・02・03・04 |
| 取引システム開発・運用 | `取引システム` | データの読込、バックテスト構築、戦略の実装、システム内部、本番運用 | 05 |
| 番外編 | `番外編` | 散歩、言葉選び、調査の舞台裏など一息つく記事 | 00・06 |

分類とトピックは `assets/NN_slug/draft.md` のfrontmatterが正本です。Zennの投稿カテゴリは `type: tech|idea` で、独自の3分類を入れる `category:` 欄はありません。`category:` は内部管理用とし、Zennには分類タグ1語＋記事の内容に合う4語の計5topicsを設定します。00・06はidea、ほかはtechです。2026-11-29に既存7記事のtopicsをローカル更新しました。本文の同期と公開・pushは別途承認後に行います。

## 公開済みの記事

| 記事 | 公開日 | Zenn | 本文・関連ファイル |
|---|---|---|---|
| 鎌倉散歩 — これから書くことについて | 2026-09-17 | [読む](https://zenn.dev/kamakuraquant/articles/2679ccc6c71416) | [本文](assets/00_kamakura-sampo/draft.md) |
| スプレッドだけでは安さは分からない：国内暗号資産 12 市場の取引コスト比較 | 2026-09-27 | [読む](https://zenn.dev/kamakuraquant/articles/59a62dcdce7ef2) | [本文](assets/01_spread-vs-fees/draft.md)・[スクリプトと集計結果](assets/01_spread-vs-fees/) |
| 同じ銘柄でもボラティリティは同じか？ Binance と国内市場を測定間隔で比べる | 2026-10-03 | [読む](https://zenn.dev/kamakuraquant/articles/c054d44d00f04e) | [本文](assets/02_volatility-estimation/draft.md)・[スクリプトと集計結果](assets/02_volatility-estimation/) |
| その値動きは、取引コストを超えられるか | 2026-10-29 | [読む](https://zenn.dev/kamakuraquant/articles/8426db0c74ebf1) | [本文](assets/03_spread-vol-triple-barrier/draft.md)・[スクリプトと集計結果](assets/03_spread-vol-triple-barrier/) |
| Binance の先行は 1 年で変わったか — 2025 年 8 月と 2026 年 8 月を 100 ms で比べる | 2026-11-18 | [読む](https://zenn.dev/kamakuraquant/articles/1291db5844632f) | [本文](assets/04_binance-lead-lag/draft.md)・[スクリプトと集計結果](assets/04_binance-lead-lag/) |
| Komachi で1日分のデータを取ってきて遊ぶ | 2026-11-27 | [読む](https://zenn.dev/kamakuraquant/articles/97a9941e5c0b0a) | [本文](assets/05_one-day-sample/draft.md)・[スクリプトと図](assets/05_one-day-sample/) |
| 「暗号資産」と「仮想通貨」、どう使い分ける？ Google検索2,130回の観測から | 2026-12-25 | [読む](https://zenn.dev/kamakuraquant/articles/3c978c8fb52e79) | [本文](assets/06_terminology/draft.md)・[スクリプトと集計結果](assets/06_terminology/) |

プロローグは今後の執筆方針を紹介する記事のため、分析スクリプトや数値の検証結果はありません。

## Zenn 自動デプロイ

Zenn の GitHub 連携による自動デプロイを有効にしています。
`main` ブランチの `articles/` 以下の Markdown が、そのまま Zenn に反映されます。
ファイル名（拡張子を除く）が Zenn の記事スラッグです。

`articles/*.md` の本文は `assets/NN_slug/draft.md` と同じ内容で、先頭の frontmatter だけ Zenn 用（`title`・`emoji`・`type`・`topics`・`published`）です。
本文を直すときは両方を揃えてください。
図表やスクリプトは `assets/NN_slug/` に置き、本文からは GitHub の URL（`https://raw.githubusercontent.com/kamakuraquantlab/Kenchoji/main/assets/...`）で参照します。

| 記事ファイル | 本文・関連ファイル | Zenn URL |
|---|---|---|
| [articles/2679ccc6c71416.md](articles/2679ccc6c71416.md) | [assets/00_kamakura-sampo/](assets/00_kamakura-sampo/) | https://zenn.dev/kamakuraquant/articles/2679ccc6c71416 |
| [articles/59a62dcdce7ef2.md](articles/59a62dcdce7ef2.md) | [assets/01_spread-vs-fees/](assets/01_spread-vs-fees/) | https://zenn.dev/kamakuraquant/articles/59a62dcdce7ef2 |
| [articles/c054d44d00f04e.md](articles/c054d44d00f04e.md) | [assets/02_volatility-estimation/](assets/02_volatility-estimation/) | https://zenn.dev/kamakuraquant/articles/c054d44d00f04e |
| [articles/8426db0c74ebf1.md](articles/8426db0c74ebf1.md) | [assets/03_spread-vol-triple-barrier/](assets/03_spread-vol-triple-barrier/) | https://zenn.dev/kamakuraquant/articles/8426db0c74ebf1 |
| [articles/1291db5844632f.md](articles/1291db5844632f.md) | [assets/04_binance-lead-lag/](assets/04_binance-lead-lag/) | https://zenn.dev/kamakuraquant/articles/1291db5844632f |
| [articles/97a9941e5c0b0a.md](articles/97a9941e5c0b0a.md) | [assets/05_one-day-sample/](assets/05_one-day-sample/) | https://zenn.dev/kamakuraquant/articles/97a9941e5c0b0a |
| [articles/3c978c8fb52e79.md](articles/3c978c8fb52e79.md) | [assets/06_terminology/](assets/06_terminology/) | https://zenn.dev/kamakuraquant/articles/3c978c8fb52e79 |
