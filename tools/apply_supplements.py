"""作業指示（Markdown）の「教科書の既存ページの本文 b の末尾に文を足す」項目を、まとめて適用する。

使い方: python tools/apply_supplements.py 指示ファイル 開始行 終了行 [--dry]
指示の各項目は次の形を読む（スクリプト52の形）:
  ### 項目名
  - ファイル: `src/lessons/lNN.json`、ページ pK（見出し「…」）
  - 末尾の目印: 「…」
  - 追加する文: 「…」
見出しが違う・本文の末尾が目印と合わない・同じ文がもう入っている項目は、書き換えずに報告する。
"""
import re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import srcio

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def plain(s):
    return re.sub(r"\s+", "", re.sub(r"<[^>]+>", "", s or ""))


def items(text):
    for blk in re.split(r"\n(?=### )", text):
        name = blk.splitlines()[0].lstrip("# ").strip()
        f = re.search(r"ファイル:\s*`([^`]+)`、ページ\s*p(\d+)（見出し「(.+?)」）", blk)
        mk = re.search(r"末尾の目印:\s*「(.+)」\s*$", blk, re.M)
        add = re.search(r"追加する文:\s*「(.+)」\s*$", blk, re.M)
        if f and mk and add:
            yield name, f.group(1), int(f.group(2)), f.group(3), mk.group(1), add.group(1)


def main():
    path, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    dry = "--dry" in sys.argv
    lines = open(path, encoding="utf-8").read().splitlines()
    text = "\n".join(lines[a - 1:b])
    docs, done, skip = {}, [], []
    for name, rel, pg, title, mark, add in items(text):
        fp = os.path.join(ROOT, rel)
        d = docs.setdefault(fp, srcio.load(fp))
        P = d["pages"][pg]
        body = P.get("b", "")
        if P.get("t") != title:
            skip.append(f"{name}: 見出しが違う（今は「{P.get('t')}」）"); continue
        if plain(add) in plain(body):
            skip.append(f"{name}: もう入っている"); continue
        if not plain(body).endswith(plain(mark)):
            skip.append(f"{name}: 本文の末尾が目印と合わない（今の末尾「…{re.sub('<[^>]+>', '', body)[-40:]}」）"); continue
        P["b"] = body + add
        done.append(f"{name}: {rel} p{pg}「{title}」")
    if not dry:
        for fp, d in docs.items():
            srcio.save(fp, d)
    print(f"適用 {len(done)}件" + ("（試しのみ・保存していない）" if dry else ""))
    for x in done: print("  ○", x)
    print(f"飛ばした {len(skip)}件")
    for x in skip: print("  ×", x)


if __name__ == "__main__":
    main()
