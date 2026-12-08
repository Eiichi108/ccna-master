"""作業指示（Markdown）の「修正前の全文 → 修正後の全文」の書き方の項目を、まとめて適用する。

使い方: python tools/apply_fulltext.py 指示ファイル 開始行 終了行 [--dry]
- 「対象ファイル：`src/lessons/lNN.json`」とページ番号（pages[N] / ページ：N / ページ：pN）で場所を決める。
- 「修正前…」「修正後…」の行のあとの最初の「> 」で始まる行を、その本文の全文として読む。
  見出し t・ポイント p は「修正前の見出し `t`：`…`」のように同じ行の `…` を読む。
- 同じページに何度も出てくるときは、最後の「修正後」を最終形とする。
- 今の値が「修正前」のどれとも一字一句同じでなければ、書き換えずに報告する。
"""
import re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import srcio

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def parse(lines):
    cur_f = cur_p = None
    want = None  # (kind, field)
    ops = {}  # (file, page, field) -> {"before": set, "after": str}
    for ln in lines:
        m = re.search(r"対象ファイル[：:]\s*`(src/lessons/l\d+\.json)`", ln)
        if m: cur_f = m.group(1); cur_p = None
        m = re.search(r"pages\[(\d+)\]", ln) or re.match(r"\s*-\s*ページ(?:番号)?(?:（0始まり）)?[：:]\s*p?(\d+)", ln)
        if m: cur_p = int(m.group(1))
        m = re.search(r"(修正前|修正後)の(見出し\s*`t`|ポイント\s*`p`)[：:]\s*`([^`]*)`", ln)
        if m and cur_f is not None and cur_p is not None:
            fld = "t" if "t" in m.group(2) else "p"
            o = ops.setdefault((cur_f, cur_p, fld), {"before": set(), "after": None})
            if m.group(1) == "修正前": o["before"].add(m.group(3))
            else: o["after"] = m.group(3)
            continue
        if re.search(r"(修正前|修正後)の\s*(`b`|b\s|該当テキスト|テキスト)", ln):
            kind = "before" if "修正前" in ln else "after"
            want = (kind, "b")
            if re.search(r"[：:][^：:（）]*と同じ", ln):
                want = None  # 「修正前の `b`：P23-07 の項と同じ。」のように本文がない
            continue
        m = re.match(r"\s*>\s?(.*)$", ln)
        if m and want and cur_f is not None and cur_p is not None:
            o = ops.setdefault((cur_f, cur_p, "b"), {"before": set(), "after": None})
            if want[0] == "before": o["before"].add(m.group(1).rstrip())
            else: o["after"] = m.group(1).rstrip()
            want = None
    return ops


def main():
    path, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    dry = "--dry" in sys.argv
    lines = open(path, encoding="utf-8").read().splitlines()[a - 1:b]
    # --skip=名前1,名前2：見出し（### の行）にその名前を含む項目を、次の見出しまで読み飛ばす
    skips = [s for x in sys.argv if x.startswith("--skip=") for s in x[7:].split(",") if s]
    if skips:
        kept, drop = [], False
        for ln in lines:
            if ln.startswith("#"):
                drop = any(s in ln for s in skips)
            if not drop: kept.append(ln)
        lines = kept
    ops = parse(lines)
    docs, done, skip = {}, [], []
    for (rel, pg, fld), o in sorted(ops.items()):
        fp = os.path.join(ROOT, rel)
        d = docs.setdefault(fp, srcio.load(fp))
        P = d["pages"][pg]
        now = P.get(fld, "")
        if not o["after"]:
            skip.append(f"{rel} p{pg} {fld}: 修正後の全文が読めない"); continue
        if now == o["after"]:
            skip.append(f"{rel} p{pg} {fld}: もう修正後になっている"); continue
        if now not in o["before"]:
            skip.append(f"{rel} p{pg} {fld}「{P.get('t')}」: 今の本文が修正前と一致しない"); continue
        P[fld] = o["after"]
        done.append(f"{rel} p{pg} {fld}「{P.get('t')}」")
    if not dry:
        for fp, d in docs.items(): srcio.save(fp, d)
    print(f"適用 {len(done)}件" + ("（試しのみ）" if dry else ""))
    for x in done: print("  ○", x)
    print(f"飛ばした {len(skip)}件")
    for x in skip: print("  ×", x)


if __name__ == "__main__":
    main()
