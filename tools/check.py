"""data.json の問題データをざっと点検する。  python tools/check.py（build.py の最後にも自動で実行される）"""
import json, os, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, "data.json"), encoding="utf-8"))
TB = {x["n"]: x for x in d if x.get("r") == "TB"}
ng = []
for q in (x for x in d if x.get("r") == "Q"):
    i, k = q["id"], q.get("k")
    for f in ("t", "e"):
        if not q.get(f): ng.append(f"{i}: {f} がない")
    if k == "one" and not (isinstance(q.get("a"), int) and 0 <= q["a"] < len(q["o"])): ng.append(f"{i}: a が不正")
    if k == "multi" and not (isinstance(q.get("a"), list) and len(q["a"]) >= 2 and all(0 <= a < len(q["o"]) for a in q["a"])): ng.append(f"{i}: multi の a が不正")
    if k == "sel" and any(r["a"] not in q["opts"] for r in q["rows"]): ng.append(f"{i}: sel の分類名が opts にない")
    if k == "match" and any(len(p) != 2 for p in q["o"]): ng.append(f"{i}: match の組が不正")
    if q.get("lv") not in (1, 2): ng.append(f"{i}: lv（難易度 1 か 2）がない")
    if q.get("lv") == 2 and q["d"] == "d0": ng.append(f"{i}: 入門（第1〜8回）は lv 1 にする")
for n, b in TB.items():
    c = b.get("cls", {})
    if c.get("seg") and len(c["seg"]) != len(c["lines"]): ng.append(f"第{n}回: seg と lines の数が違う")
    qp = {i + 1 for i, p in enumerate(b.get("pages", [])) if "quiz" in p}
    wp = {l["sc"] for l in c.get("lines", []) if l.get("w")}
    if not wp or qp != wp: ng.append(f"第{n}回: 確認の問題のページと、止まる行(w)が合わない")
    if c.get("lines") and not c.get("seg"): ng.append(f"第{n}回: 音声の seg がない")
# ---- 警告（build は止めない。中身の修正は別に行う）----
import re
warn = []
G = {g["t"].lower() for g in d if g.get("r") == "G"} | {a.lower() for g in d if g.get("r") == "G" for a in g.get("al", [])}
for n, b in sorted(TB.items()):
    pg = b.get("pages", [])
    if not pg or "まとめ" not in pg[-1].get("t", ""):
        warn.append(f"第{n}回: 最後のページが「まとめ」ではない")
    for i, p in enumerate(pg):
        if "quiz" in p:
            z = p["quiz"]
            if not all(z.get(f) not in (None, "") for f in ("q", "o", "e")) or not isinstance(z.get("a"), int):
                warn.append(f"第{n}回 {i + 1}ページ: 確認の問題の項目（q・o・a・e）が欠けている")
            continue
        if not p.get("t"):
            warn.append(f"第{n}回 {i + 1}ページ: 見出し（t）がない")
        if not (p.get("svg") or p.get("code")):
            warn.append(f"第{n}回 {i + 1}ページ: 図（svg か code）がない")
        nb = len(re.sub(r"<[^>]+>", "", p.get("b", "")))
        if nb > 300:   # 長い本文は読まれない。要点は本文、手順は steps、補足は more へ（DESIGN.md 6章）
            warn.append(f"第{n}回 {i + 1}ページ: 本文（b）が {nb}字（150字くらいにして、補足は more へ）")
        if "undefined" in json.dumps(p, ensure_ascii=False):
            warn.append(f"第{n}回 {i + 1}ページ: 「undefined」という文字がある")
        m = re.search(r'viewBox="([\d.\-]+) [\d.\-]+ ([\d.]+) ', p.get("svg", ""))
        if m:
            lo, w = float(m.group(1)), float(m.group(2))
            for a, r in re.findall(r'<circle cx="([\d.\-]+)" cy="[\d.\-]+" r="([\d.]+)"', p["svg"]):
                if float(a) - float(r) < lo - 0.5 or float(a) + float(r) > lo + w + 0.5:
                    warn.append(f"第{n}回 {i + 1}ページ: 図の部品が表示範囲の外にはみ出している"); break
    miss = [t for t in b.get("terms", []) if t.lower() not in G]
    if miss:
        warn.append(f"第{n}回: 用語集にない用語 {len(miss)}個（{'、'.join(miss[:6])}{'…' if len(miss) > 6 else ''}）")
# 本番レベル（lv 2）なのに、図・出力も構成図も、場面の手がかり（機器名・アドレス・IF・コマンド・数値）もない問題
SCENE = re.compile(r"(R|SW|S|PC|AP|WLC)-?[0-9A-Z]|\d+\.\d+\.\d+\.\d+|[0-9a-f]{1,4}::|(Gi|Fa|G|Se|Eth)\d|\d|VLAN ?\d|[a-z][a-z-]+ [a-z][a-z-]+|0x|<b>|「")
LV2_OK = set("""P40-19 P49-13 P49-12 P46-20 P50-20 P50-21 P23-12 P25-07 P39-17 P39-15 P37-14 P38-08 P40-17 P42-13
P40-18 P44-15 P36-27 P27-08 P28-10 P45-12 P31-21 P48-26 P48-20 P41-05 N30-03 N29-04 P17-08 P37-18
P39-09 P44-14""".split())  # 目で見て基準を満たすと判断した問題
for q in (x for x in d if x.get("r") == "Q"):
    if q.get("lv") == 2 and q["id"] not in LV2_OK and not q.get("x") and not q.get("fig") and not SCENE.search(q.get("t", "")):
        warn.append(f"{q['id']}: 本番レベル（lv 2）なのに、図も場面の手がかりもない（lv 1 にするか、場面のある問題文にする）")
# 覚え方 m は15〜30字（INSTRUCTIONS.md）
for q in (x for x in d if x.get("r") == "Q"):
    if q.get("m") and not 15 <= len(q["m"]) <= 30:
        warn.append(f"{q['id']}: 覚え方（m）が {len(q['m'])}字（15〜30字にする）")
if warn:
    print(f"警告 {len(warn)}件（build は止めない）：\n" + "\n".join("  " + w for w in warn))
print("\n".join(ng) or "問題なし"); sys.exit(1 if ng else 0)
