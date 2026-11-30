# -*- coding: utf-8 -*-
"""Crop a single figure out of an exam PDF page, stripped of every text line.

Usage:
    py crop_figure.py <work_root> <jobs.json>

work_root: directory that contains  src/<pdf>.pdf  and  crops/
jobs.json: [{"key":"k1q","pdf":"2020AB","page":11,"rect":[122,117,366,244],
             "dpi":300,"wipe":"cjk","contrast":false}, ...]

rect is in PDF points: [x0, y0, x1, y1] — give a GENEROUS rect (a bit larger than
the figure, allowed to overlap the stem line). The script removes the stem and any
neighbouring sentence, then trims to the real ink, so over-sized rects are safe
while under-sized rects silently cut the figure.

wipe: "cjk"  -> white out every text span that contains >=1 Chinese char (stem lines,
                score-sheet headers, '解：' lines). Figure labels (V_0, 4Ω, i_1) carry
                no Chinese and therefore survive.
      "none" -> keep all text (use only for pure-vector pages where the figure labels
                are drawn as text and the rect is already exact).
contrast: true -> percentile normalise + gamma + erode, for pages printed very faint.
"""
import io, json, os, re, sys

import numpy as np
import pymupdf
from PIL import Image, ImageDraw, ImageFilter

CJK = re.compile(r"[\u4e00-\u9fff]")


def wipe_sentences(page, rect, im, dpi):
    sc = dpi / 72.0
    dr = ImageDraw.Draw(im)
    for blk in page.get_text("dict")["blocks"]:
        for ln in blk.get("lines", []):
            for sp in ln["spans"]:
                if not CJK.search(sp["text"]):
                    continue
                x0, y0, x1, y1 = sp["bbox"]
                a = (max(x0, rect.x0), max(y0, rect.y0), min(x1, rect.x1), min(y1, rect.y1))
                if a[2] > a[0] and a[3] > a[1]:
                    dr.rectangle([(a[0] - rect.x0) * sc - 2, (a[1] - rect.y0) * sc - 3,
                                  (a[2] - rect.x0) * sc + 2, (a[3] - rect.y0) * sc + 3],
                                 fill=(255, 255, 255))
    return im


def kill_edge_color(im, band=60, th=38):
    """Score-sheet brackets etc. are printed in red/green; wipe them near the edges only."""
    a = np.array(im.convert("RGB")).astype(int)
    ch = a.max(2) - a.min(2)
    h, w = a.shape[:2]
    mask = np.zeros((h, w), bool)
    mask[:band, :] = True
    mask[-band:, :] = True
    mask[:, :band] = True
    mask[:, -band:] = True
    a[(ch > th) & mask] = 255
    return Image.fromarray(a.astype("uint8"))


def trim_ink(im, margin=10):
    a = np.array(im.convert("RGB")).astype(int)
    ink = a.mean(2) < 175
    rows = np.where(ink.any(1))[0]
    cols = np.where(ink.any(0))[0]
    if len(rows) == 0:
        return im
    box = (max(cols.min() - margin, 0), max(rows.min() - margin, 0),
           min(cols.max() + margin, a.shape[1]), min(rows.max() + margin, a.shape[0]))
    return im.crop(box)


def trim_corner(im):
    """Drop leading/trailing rows that only carry a narrow left-side mark (bracket or stray char)."""
    a = np.array(im.convert("RGB")).astype(int)
    ink = a.mean(2) < 175
    w = a.shape[1]
    r = 0
    while r < ink.shape[0] - 6:
        x = np.where(ink[r])[0]
        if len(x) == 0:
            r += 1
            continue
        if x.max() < 0.45 * w and len(x) < 0.28 * w:
            r += 1
        else:
            break
    b = ink.shape[0] - 1
    while b > r + 6:
        x = np.where(ink[b])[0]
        if len(x) == 0:
            b -= 1
            continue
        if x.max() < 0.45 * w and len(x) < 0.28 * w:
            b -= 1
        else:
            break
    return im.crop((0, max(r - 4, 0), im.size[0], min(b + 5, im.size[1])))


def boost(im):
    g = np.array(im.convert("L")).astype(float)
    lo, hi = np.percentile(g, 2), np.percentile(g, 97)
    g = np.clip((g - lo) / max(hi - lo, 1) * 255, 0, 255) / 255.0
    g = (255 * g ** 2.0).astype("uint8")
    return Image.fromarray(g).filter(ImageFilter.MinFilter(3))


def main():
    root, jobsfile = sys.argv[1], sys.argv[2]
    jobs = json.load(io.open(jobsfile, encoding="utf-8"))
    docs = {}
    for j in jobs:
        pdf = j["pdf"]
        if pdf not in docs:
            docs[pdf] = pymupdf.open(os.path.join(root, "src", pdf + ".pdf"))
        page = docs[pdf][j["page"] - 1]
        rect = pymupdf.Rect(*j["rect"])
        dpi = j.get("dpi", 300)
        out = os.path.join(root, "crops", j.get("out_name", j["key"] + "f.png"))
        page.get_pixmap(dpi=dpi, clip=rect).save(out)
        im = Image.open(out).convert("RGB")
        if j.get("wipe", "cjk") == "cjk":
            im = wipe_sentences(page, rect, im, dpi)
        im = kill_edge_color(im)
        im = trim_ink(im)
        im = trim_corner(im)
        if j.get("contrast"):
            im = boost(im)
        im.save(out)
        print("%-8s %-60s %s" % (j["key"], str([round(v, 1) for v in rect]), im.size))


if __name__ == "__main__":
    main()
