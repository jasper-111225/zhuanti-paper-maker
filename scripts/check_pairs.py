# -*- coding: utf-8 -*-
"""Check that every topic's question file and answer file line up.

Usage:
    py check_pairs.py <tex_dir> [topic ...]

Only serial-numbered items count: continuation blocks ("××（续）") and appendix
entries ("附：…") are legal extra items and are ignored by the count. Reports:
item counts, first misaligned labels, answer-only labels, and empty-label items
(a macro whose label brace is empty, which renders as a blank header).
"""
import io, os, re, sys

QM = re.compile(r"\\(qitem|qimg|qblk|qtext|qt)\{(.*?)\}")
AM = re.compile(r"\\(aitem|aimg|aimgtwo|itemhead)\{(.*?)\}")
NUM = re.compile(r"^\s*\d+\.\s*")


def norm(label):
    s = label.replace("\\ ", " ").replace("\\", "")
    s = re.sub(r"^\s*\d+\.\s*", "", s)
    s = s.replace("（续）", "")
    s = re.sub(r"[（(]\s*\d+\s*分\s*[)）]", "", s)
    s = s.replace("、", "").replace("，", "").replace(",", "")
    s = re.sub(r"[（）()\s]", "", s)
    return s


def load(path, mac):
    if not os.path.exists(path):
        return None
    labs = []
    for line in io.open(path, encoding="utf-8").read().split("\n"):
        m = mac.match(line)
        if m:
            labs.append(m.group(2))
    return labs


def main():
    texdir = sys.argv[1]
    topics = sys.argv[2:] or sorted({os.path.basename(f)[:-6].replace("_q", "")
                                     for f in os.listdir(texdir) if f.endswith("_q.tex")})
    for t in topics:
        t = t.replace("_q", "").replace(".tex", "")
        q = load(os.path.join(texdir, t + "_q.tex"), QM)
        a = load(os.path.join(texdir, t + "_a.tex"), AM)
        if q is None or a is None:
            print("%-10s tex missing" % t)
            continue
        empt = [i + 1 for i, l in enumerate(q) if not l.strip()]
        qn = [x for x in q if NUM.match(x)]
        an = [x for x in a if NUM.match(x)]
        flag = "OK " if len(qn) == len(an) else "!! "
        print("%s%-10s 题 %2d  答 %2d%s" % (flag, t, len(qn), len(an),
                                           ("  空标签题 %s" % empt) if empt else ""))
        if len(qn) != len(an):
            qi, ai = [norm(x) for x in qn], [norm(x) for x in an]
            shown = 0
            for i in range(min(len(qi), len(ai))):
                if qi[i] != ai[i] and shown < 4:
                    print("      #%d  题=%s  ||  答=%s" % (i + 1, qn[i], an[i]))
                    shown += 1
            extra = [x for x in an if norm(x) not in qi]
            if extra:
                print("      答案独有：", " | ".join(extra[:6]))


if __name__ == "__main__":
    main()
