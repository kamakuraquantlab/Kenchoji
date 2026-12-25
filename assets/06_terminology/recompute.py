"""記事06の表を、同梱の保存集計 output/vocabulary-summary.json から再計算する。

検索は行わない。Google の表示そのものは再現できないので、ここで確かめられるのは
「保存した集計から表の割合と件数が出ること」だけ。

    python recompute.py            # 表を表示
    python recompute.py --check    # 保存済み keep_rate（3桁丸め）との一致も確かめる
"""

import json
import sys
from pathlib import Path

SUMMARY = Path(__file__).resolve().parent / "output" / "vocabulary-summary.json"

# 記事の6つの表と、各表に載せた語（集計のキー）
GROUPS = [
    ("3.1 暗号資産と仮想通貨", ["暗号資産", "仮想通貨"]),
    ("3.2 板", ["板情報", "フル板", "板", "板の厚み", "orderbook", "order book"]),
    ("3.3 約定", ["約定データ", "約定履歴", "取引履歴", "歩み値"]),
    ("3.4 ビットコイン", ["ビットコイン", "btc", "イーサリアム", "eth"]),
    ("3.5 取引所", ["coincheck", "コインチェック", "bitbank", "ビットバンク",
                    "binance", "バイナンス", "gmoコイン", "gmo"]),
    ("3.6 過去データ", ["ヒストリカルデータ", "過去データ", "時系列データ",
                       "マーケットデータ", "出来高"]),
]


def main() -> int:
    data = json.loads(SUMMARY.read_text(encoding="utf-8"))
    terms = data["terms"]
    check = "--check" in sys.argv[1:]
    print(f"期間 {data['observed_start']}〜{data['observed_end']}、"
          f"{data['round_count']} 回、{data['searches']} 検索")
    bad = 0
    for title, keys in GROUPS:
        print(f"\n## {title}")
        print("語 | 語を検索文字列に入れた検索 | 語を検索文字列に入れたとき、候補の行にその語が残った割合 | 語が検索文字列に入っていなくて、候補に出た検索 | 語が検索文字列に入っていなくて、タイトル・説明に出た検索")
        for key in keys:
            t = terms[key]
            rate = t["kept"] / t["shown"]
            print(f"{t['label']} | {t['typed']} | {t['kept']}/{t['shown']}（{rate * 100:.1f}%） | "
                  f"{t['uptake_hits']}/{t['eligible']} | {t['writer_seen']}")
            if check and round(rate, 3) != t["keep_rate"]:
                print(f"  不一致: {key} 再計算 {rate:.4f}、保存値 {t['keep_rate']}")
                bad += 1
    if check:
        print("\n保存済み keep_rate と一致" if bad == 0 else f"\n不一致 {bad} 件")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
