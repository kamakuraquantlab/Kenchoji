# Kenchoji — notes for AI agents

**起草は private の Kamakura `article/`、移管後の正本はこの Kenchoji `assets/`。**
新しい記事をここで書き始めない。記事は人が95%と承認し、人が時期を判断したときに
Kamakura から `assets/NN_short_title/` へ move されて（コピーではない）初めて
ここに来る。以後の正本は `assets/NN_short_title/draft.md` だけで、Kamakura に
同じ原稿は残らない。

- **見え方。** このリポジトリは public。move した作業ツリーと未 push の commit は
  ローカルにしかなく、まだネットに出ない。push すると GitHub 上で誰でも読めるが、
  `articles/` にファイルがない間、または `published: false` の間は Zenn には出ない。
  `published: true` を含む push は Zenn 公開になる。push は人の承認があるときだけ。
- **最終確認。** `assets/` で人と一緒に、日本語の仕上げ、スクリプトの再現性、
  リンクを確かめる。
- **公開。** 人の公開承認の後に初めて `articles/<slug>.md` を作り、下の手順で
  公開する。承認前に `articles/` のコピーを作らない。
- **公開後。** 訂正は `assets/` の正本で行い、同じ slug の `articles/<slug>.md` を
  再生成し、人が承認した push で Zenn を更新する。
- **一回限りの例外。** `assets/05_one-day-sample/`・`assets/06_terminology/` と
  `articles/97a9941e5c0b0a.md`・`articles/3c978c8fb52e79.md`
  は、この方針より前からある既存 slug としてそのまま保つ。05は2026-11-27に人が公開承認、
  06は `published: false` のまま公開承認待ち。

This repo holds the published articles of 鎌倉クオンツラボ and the scripts, figures and
results behind them. It is linked to Zenn through GitHub: **every push to `main`
deploys `articles/` to zenn.dev**. Read the Zenn CLI guide before touching
`articles/`: https://zenn.dev/zenn/articles/zenn-cli-guide

## Layout

```
assets/NN_slug/draft.md   # the article you edit (source of truth after the move)
assets/NN_slug/*.py       # analysis scripts
assets/NN_slug/output/    # JSON results, logs, figures (*.png)
articles/<zenn-slug>.md   # what Zenn deploys; generated from draft.md
```

To find which draft belongs to which Zenn file, read the draft's `canonical_url`
frontmatter field (it ends in the Zenn slug) or the Zenn 自動デプロイ table in
`README.md`.

## Editing and publishing

1. Edit `assets/NN_slug/draft.md`. Never edit the body of `articles/*.md` by hand.
2. Only after the owner approves publication (or, once published, a
   correction), regenerate `articles/<slug>.md` from the draft:
   - keep the existing Zenn frontmatter of `articles/<slug>.md` as is, except
     `type:` and the selected five `topics:` below;
   - replace everything below it with the draft body, minus the draft's own
     frontmatter (`slate`, `publish`, `status`, …) and minus the leading `# title`
     line (Zenn shows `title` from frontmatter; the body has no H1);
   - if the draft's H1 title changed, update `title:` to match;
   - copy the draft's selected `type:` and all five `topics:` to the generated
     frontmatter. Topics consist of exactly one series category tag first and
     four article-specific words. Replace the old list; do not append a sixth
     topic or ask the owner to choose a slot again. Do not copy internal
     `category:`, and preserve `published`, publication dates and the slug.
     The owner's 2026-11-29 topics request authorizes updating only these
     metadata fields locally in the existing seven article files; their body
     sync and any push still require the usual approval.

3. Check the two files agree: the body of `articles/<slug>.md` must equal the draft
   body without its frontmatter and H1.
4. Commit and push to `main` when the owner approves the push. The push is the
   deploy. Put `[skip ci]` in the commit message to push without deploying
   (e.g. script-only changes); the files are still public once pushed.
5. Deploy results and errors show on the Zenn dashboard; the user checks it.

Number fixes in published articles are made in place, with no 訂正 notice.

## Three categories (owner, 2026-11-29)

Source of truth: Kamakura `plan/03_article-writing.md` §1.1 rule 8. Every
article, 00 included, belongs to exactly one category, says so in a short
sentence in its introduction, and carries `category: <名称>` and one category
tag plus four article-specific words in `topics:` (five in total). Set
`type: idea` for current 00/06 and `type: tech` for the others. Zenn has native
Tech/Idea categories via `type`; it has no custom `category:` field. The draft
`category:` is internal and never copied to Zenn. Last verified 2026-11-29:
[CLI guide](https://zenn.dev/zenn/articles/zenn-cli-guide),
[Tech/Idea guide](https://zenn.dev/tech-or-idea).

| # | 名称 | Tag | Covers | Here |
|---|---|---|---|---|
| 1 | クオンツ研究 | `クオンツ研究` | market analysis, quantitative tests, strategy and hypothesis research | 01, 02, 03, 04 |
| 2 | 取引システム開発・運用 | `取引システム` | data loading, backtests, strategy implementation, system internals, production operation | 05 |
| 3 | 番外編 | `番外編` | walks, word choice, behind-the-scenes pieces | 00, 06 |

Category 3 is not forced into a Komachi reproduction guide or the common
closing sentence. Applying the tag to Zenn is step 2 of the procedure above.

## Writing rules for articles 01 onward

These apply to articles 01 onward in `assets/`, published ones included (owner,
2026-11-27). Article 00 (`00_kamakura-sampo`, 鎌倉散歩) is exempt from both
the common closing and section-number rules. Since 2026-11-29 the common
closing **sentence** is limited to categories 1 and 2; 06 (番外編) keeps the
two credit lines and section numbers. A change to a published draft is a correction: regenerate its
`articles/<slug>.md` as above.

1. **Common closing.** In categories 1 and 2 the body ends with this exact
   sentence, once, then a blank line and the two final credit lines, which are
   the last lines (06: the credit lines only). Do not
   end with a `次の問いへ` section or a preview of the next article; the
   reproduction guide, references, data notes and article-specific caveats come
   before the sentence. The credit lines are identical in every article (both
   italic, two trailing spaces as a hard break after the first, link label
   `GitHub`); only `NN_folder` changes to the article's own `assets/` folder.

   ```markdown
   使ったデータの収録範囲（マーケット、期間、欠測）とファイル仕様は [Market Archive](https://kamakuraquantlab.jp/tsurugaoka/) に、Komachi と Hase の使い方は[ツールのページ](https://kamakuraquantlab.jp/tool/)にまとめています。

   *データ: 鎌倉クオンツラボ*  
   *測定コードと出力: [GitHub](https://github.com/kamakuraquantlab/Kenchoji/tree/main/assets/NN_folder)*
   ```
2. **Section numbers.** Number every body H2 `## 1.`, `## 2.`, …, H3 `### 1.1`,
   H4 `#### 1.1.1`. Do not number the H1 title, the frontmatter or `#` lines
   inside code blocks. Section references (`§3`, `3.2 節`) use these numbers.

## Zenn rules that bite

- Zenn frontmatter: `title`, `emoji` (one emoji), `type` (`tech` or `idea`),
  `topics` (array, e.g. `["python", "データ分析"]`), `published` (`true`/`false`).
- **Never rename or delete a file in `articles/`.** The filename is the slug;
  renaming creates a second article, and deleting a file does not delete the
  article on Zenn (that is done from the dashboard).
- **Do not add `published_at` to an already-published article.** It can be set
  only once and never changed.
- New article slugs: 12–50 chars of `a-z0-9`, `-`, `_`. `npx zenn new:article`
  generates a random 14-hex slug, matching the existing ones. Start with
  `published: false` until the user says to publish.
- Preview locally with `npx zenn preview` (http://localhost:8000).

## Images and code links

Figures stay in `assets/NN_slug/output/`. Reference them, and the script
directories, by absolute GitHub URL so they work on Zenn:

- image: `https://raw.githubusercontent.com/kamakuraquantlab/Kenchoji/main/assets/NN_slug/output/<file>.png`
- code: `https://github.com/kamakuraquantlab/Kenchoji/tree/main/assets/NN_slug`

Relative repo paths (`assets/NN_slug/...`) do not resolve on Zenn. If you move a
file under `assets/`, every published article pointing at it breaks until the
URLs are updated and pushed.

## New article checklist

New articles are drafted in Kamakura `article/`, not here. This checklist
starts when the owner has moved one into `assets/`.

1. Receive `assets/NN_slug/` (draft, scripts, output) as moved from Kamakura,
   keeping its folder name. Do not create a new draft here.
2. Review it with the owner in `assets/`: Japanese wording, script
   reproducibility, links. Figures and code use the absolute GitHub URLs below.
   For first-party navigation, link to the [official homepage](https://kamakuraquantlab.jp/)
   or public [Komachi](https://github.com/kamakuraquantlab/Komachi), plus the two
   links of the common closing sentence below. Keep the
   article focused on market data and reproducible work. In categories 1 and
   2, include the reproduction guide before the common closing sentence; follow
   the category rule and the two writing rules below.
3. After the owner approves publication, pick the Zenn slug and create
   `articles/<slug>.md` with Zenn frontmatter (its `type` and five `topics`
   copied from the draft, including one category tag) and the body generated as above.
4. After publishing: set `canonical_url` and `published_at` in the draft's
   frontmatter, and add a row to both tables in `README.md` (公開済みの記事 and
   Zenn 自動デプロイ).

## Git

Work directly on `main` in this checkout; no branches or worktrees.
