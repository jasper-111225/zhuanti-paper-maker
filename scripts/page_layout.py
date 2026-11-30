# -*- coding: utf-8 -*-
"""Dump the layout of one PDF page so a figure can be located exactly.

Usage:
    py page_layout.py <pdf> <page> [--y0 Y0] [--y1 Y1]

Prints text lines with bbox, every vector drawing bbox and every embedded image
bbox (only those starting inside the y-window). Use it to choose a crop rect
instead of guessing coordinates from a screenshot.
"""
import argparse

import pymupdf


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("page", type=int)
    ap.add_argument("--y0", type=float, default=0.0)
    ap.add_argument("--y1", type=float, default=10000.0)
    ns = ap.parse_args()

    p = pymupdf.open(ns.pdf)[ns.page - 1]
    for blk in p.get_text("dict")["blocks"]:
        for ln in blk.get("lines", []):
            t = "".join(s["text"] for s in ln["spans"]).strip()
            b = ln["bbox"]
            if t and ns.y0 <= b[1] <= ns.y1:
                print("TXT [%d,%d,%d,%d] %s" % (b[0], b[1], b[2], b[3], t[:60]))
    for dr in p.get_drawings():
        r = pymupdf.Rect(dr["rect"])
        if ns.y0 <= r.y0 <= ns.y1:
            print("DRW [%d,%d,%d,%d]" % (r.x0, r.y0, r.x1, r.y1))
    for im in p.get_images(full=True):
        try:
            r = pymupdf.Rect(p.get_image_bbox(im))
        except Exception:
            continue
        if ns.y0 <= r.y0 <= ns.y1:
            print("IMG [%d,%d,%d,%d]" % (r.x0, r.y0, r.x1, r.y1))


if __name__ == "__main__":
    main()
