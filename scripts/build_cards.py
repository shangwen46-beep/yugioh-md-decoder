#!/usr/bin/env python3
"""由卡片資料 CSV 產生 cards.json。

用法：python3 scripts/build_cards.py 新的monsters.csv
更新卡片資料時一律用這支腳本，不要手動改 cards.json，規則請看 DATA_RULES.md。
"""
import csv, json, sys, os

# 規則 1：MD稀有度為空白的卡視為「尚未進入遊戲」，不收進 cards.json。
# 規則 2：遊戲內卡名與資料庫譯名不同時，以遊戲內為準（ID -> 遊戲內名稱）。
#         新卡名稱有出入時，請在這裡新增，不要只改 cards.json（下次更新會被蓋掉）。
NAME_OVERRIDES = {
    15778492: "遊戲自遊機GG",
    45538320: "精靈術的使役魔",
    59106048: "魔女工藝・育種希德",
    77157846: "暗翳之信仰者 朦朧裘德",
    77435268: "正義盟軍 D.D.隔離",
    79561872: "怦然期待的梅爾菲們",
    90091224: "四天之龍 暗反叛超量龍",
}
# 規則 3：不在猜卡答案池的卡（聯名合作卡等）不是在這裡處理，
#         而是 index.html 的 EXCLUDED_ANSWER_IDS（卡仍可當猜測、但不會是候選答案）。
#         這裡只負責在資料檔更新後提醒：排除名單裡的卡還在不在資料裡。
EXCLUDED_ANSWER_IDS_EXPECTED = {49858495, 68075840}

def main(csv_path):
    here = os.path.dirname(os.path.abspath(__file__))
    out_path = os.path.join(here, "..", "cards.json")
    with open(csv_path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    kept, blank = [], []
    for r in rows:
        (kept if r["MD稀有度"].strip() else blank).append(r)
    ids = [int(r["ID"]) for r in kept]
    assert len(ids) == len(set(ids)), "ID 重複"
    cards = []
    for r in kept:
        cid = int(r["ID"])
        name = NAME_OVERRIDES.get(cid, r["中文名"])
        cards.append({"id": cid, "name": name, "type": r["種類"], "attr": r["屬性"],
                      "race": r["種族"], "lv": r["星數/連結"], "atk": r["攻"], "def": r["守"]})
    # 與現有 cards.json 比較
    old = {}
    if os.path.exists(out_path):
        old = {c["id"]: c for c in json.load(open(out_path, encoding="utf-8"))}
    new = {c["id"]: c for c in cards}
    print(f"收錄 {len(cards)} 張；稀有度空白而略過 {len(blank)} 張")
    print(f"新增 {len(set(new)-set(old))}、移除 {len(set(old)-set(new))}、內容變動 {sum(1 for i in new if i in old and new[i]!=old[i])}")
    for i in sorted(set(new) & set(old)):
        if new[i] != old[i]:
            print(f"  變動 {i}: {old[i]['name']} -> {new[i]['name']}" if old[i]['name'] != new[i]['name'] else f"  變動 {i}: {new[i]['name']} (非名稱欄位)")
    for i, n in NAME_OVERRIDES.items():
        if i not in new:
            print(f"警告：覆寫名稱的卡 {i}（{n}）不在新資料裡")
    for i in sorted(EXCLUDED_ANSWER_IDS_EXPECTED - set(new)):
        print(f"注意：排除名單的卡 {i} 已不在資料裡，可考慮從 index.html 移除")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(json.dumps(cards, ensure_ascii=False, separators=(",", ":")))
    print("已寫入 cards.json；請接著：1) 更新 index.html 頁尾與 README 的總數 2) 更新 TOOL_VERSION 3) 用遊戲實測比對張數")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
