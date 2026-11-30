# -*- coding: utf-8 -*-
"""Rewrite image-only items into "typed stem + standalone figure" items.

Usage:
    py build_items.py <tex_dir> <topic_q.tex> <items.tsv>

items.tsv (UTF-8, TAB separated, 4 columns, '#' starts a comment):
    label_key | stem (LaTeX) | figure width (fraction of \linewidth) | image path
    e.g.  10.\ 2020B	已知 $u_S=2\cos(0.5t)\,\mathrm{V}$，求戴维南等效模型。	0.72	../crops/k1qf.png

For every line that starts with \qimg / \qitem / \qtext / \qblk, if its label
contains label_key, the line is replaced by
    \qblk{<original label>}{<stem>}{<width>}{<image>}
Every key must be consumed exactly once; the script prints leftovers so a typo
never fails silently.
"""
import io, os, re, sys

MAC = re.compile(r"\\(qimg|qitem|qtext|qblk)\{UGLYHACK")
Q2 = re.compile(r"\\(qimg|qitem|qtext|qblk)\{(.*?)\}\{")


def main():
    texdir, topic, tsv = sys.argv[1], sys.argv[2], sys.argv[3]
    path = os.path.join(texdir, topic if topic.endswith(".tex") else topic + ".tex")
    rows = []
    for line in io.open(tsv, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line.strip() or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("\t")]
        if len(parts) != 4:
            raise SystemExit("bad row (need 4 TAB columns): " + line)
        rows.append(parts)

    out, used = [], set()
    for line in io.open(path, encoding="utf-8").read().split("\n"):
        m = Q2.match(line)
        if m:
            label = m.group(2)
            for i, (key, stem, wid, img) in enumerate(rows):
                if i in used or key not in label:
                    continue
                out.append("\\qblk{%s}{%s}{%s}{%s}" % (label, stem, wid, img))
                used.add(i)
                break
            else:
                out.append(line)
        else:
            out.append(line)

    io.open(path, "w", encoding="utf-8").write("\n".join(out))
    missing = [r[0] for i, r in enumerate(rows) if i not in used]
    print("replaced %d / %d, unused keys: %s" % (len(used), len(rows), missing))


if __name__ == "__main__":
    main()
