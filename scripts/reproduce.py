#!/usr/bin/env python3
"""
Reproducible source-data audit of Chan et al., Nature (2020),
doi:10.1038/s41586-020-2513-4, Extended Data Fig. 10d vs 10g.

Usage (from the repository root):
    python3 scripts/reproduce.py            # verify checksums, recompute every reported number
    python3 scripts/reproduce.py --figures  # also regenerate the evidence figures in figures/

Exit status is 0 only if every check passes. Requires: openpyxl
(matplotlib, numpy and Pillow are needed only for --figures).
Author: lordmaster (mithril-logic)
"""
import hashlib
import os
import sys

import openpyxl
from openpyxl.utils import column_index_from_string as ci

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
FIGS = os.path.join(ROOT, "figures")
XLSX = os.path.join(DATA, "41586_2020_2513_MOESM15_ESM.xlsx")
IMG = os.path.join(DATA, "EDF10_nihms-1589127-f0014.jpg")
SHEET = "EDF 10 d,g,j,m"
FIRST_ROW = 5  # first single-cell row

FAILURES = []
N_CHECKS = 0


def check(label, condition, detail=""):
    global N_CHECKS
    N_CHECKS += 1
    status = "PASS" if condition else "FAIL"
    if not condition:
        FAILURES.append(label)
    print(f"  [{status}] {label}" + (f"  -> {detail}" if detail else ""))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_columns(ws):
    cols = {}
    for c in ["A", "B", "D", "E", "G", "H", "K", "L", "O", "P"]:
        vals = [ws.cell(row=r, column=ci(c)).value for r in range(FIRST_ROW, ws.max_row + 1)]
        while vals and vals[-1] is None:
            vals.pop()
        cols[c] = vals
    return cols


def analyse():
    wb = openpyxl.load_workbook(XLSX, data_only=False)
    ws = wb[SHEET]
    formulas = sum(1 for row in ws.iter_rows() for c in row
                   if isinstance(c.value, str) and c.value.startswith("="))
    headers = {
        "d_block": ws.cell(row=1, column=ci("A")).value,
        "g_block": ws.cell(row=1, column=ci("G")).value,
        "d_sample": ws.cell(row=3, column=ci("D")).value,
        "g_sample": ws.cell(row=3, column=ci("G")).value,
        "d_erk": ws.cell(row=4, column=ci("D")).value,
        "d_stat5": ws.cell(row=4, column=ci("E")).value,
        "g_erk": ws.cell(row=4, column=ci("G")).value,
        "g_stat5": ws.cell(row=4, column=ci("H")).value,
    }
    cols = load_columns(ws)
    wb.close()
    return formulas, headers, cols


def main():
    print("Checksums")
    expected = {}
    with open(os.path.join(DATA, "SHA256SUMS")) as f:
        for line in f:
            h, name = line.split()
            expected[name] = h
    for name, h in sorted(expected.items()):
        got = sha256(os.path.join(DATA, name))
        check(f"SHA-256 of data/{name}", got == h, got)

    formulas, hd, cols = analyse()

    print("Sheet layout")
    check("sheet contains the source-data block labelled 'Ext Data Figure 10d'",
          hd["d_block"] == "Source data for Ext Data Figure 10d", repr(hd["d_block"]))
    check("sheet contains the source-data block labelled 'Ext Data Figure 10g'",
          hd["g_block"] == "Source data for Ext Data Figure 10g", repr(hd["g_block"]))
    check("10d LAX7R block is labelled 'LAX7R, pre-treatment'",
          hd["d_sample"] == "LAX7R, pre-treatment", repr(hd["d_sample"]))
    check("10g block is labelled 'LAX7R, post treatment'",
          hd["g_sample"] == "LAX7R, post treatment", repr(hd["g_sample"]))
    check("column headers are PeakArea_P_ERK then PeakArea_P_STAT5 in both blocks",
          (hd["d_erk"], hd["d_stat5"], hd["g_erk"], hd["g_stat5"]) ==
          ("PeakArea_P_ERK", "PeakArea_P_STAT5", "PeakArea_P_ERK", "PeakArea_P_STAT5"))
    check("sheet holds only hardcoded values (no formulas)", formulas == 0, f"{formulas} formulas")

    D, E, G, H = cols["D"], cols["E"], cols["G"], cols["H"]
    print("Core comparison: 10d LAX7R pre-treatment vs 10g LAX7R post-treatment")
    check("10d LAX7R pre-treatment has 1,461 single-cell rows", len(D) == 1461 and len(E) == 1461,
          f"D={len(D)}, E={len(E)}")
    check("10g LAX7R post-treatment has 1,461 single-cell rows", len(G) == 1461 and len(H) == 1461,
          f"G={len(G)}, H={len(H)}")
    n = min(len(D), len(E), len(G), len(H))
    eq_dh = sum(1 for i in range(n) if D[i] == H[i])
    eq_eg = sum(1 for i in range(n) if E[i] == G[i])
    md1 = max(abs(D[i] - H[i]) for i in range(n))
    md2 = max(abs(E[i] - G[i]) for i in range(n))
    check("col D (10d P-ERK) equals col H (10g P-STAT5) in every row, same row order",
          eq_dh == 1461, f"{eq_dh}/1461 identical, max abs diff {md1}")
    check("col E (10d P-STAT5) equals col G (10g P-ERK) in every row, same row order",
          eq_eg == 1461, f"{eq_eg}/1461 identical, max abs diff {md2}")
    eq_dg = sum(1 for i in range(n) if D[i] == G[i])
    check("without the swap the columns do not match (control)", eq_dg < 10,
          f"D equals G in only {eq_dg}/1461 rows")

    nz_d = len(set(v for v in D if v != 0))
    nz_e = len(set(v for v in E if v != 0))
    check("col D holds 1,446 distinct non-zero values", nz_d == 1446, str(nz_d))
    check("col E holds 20 distinct non-zero values", nz_e == 20, str(nz_e))
    dp_pre = sum(1 for a, b in zip(D, E) if a > 0 and b > 0)
    dp_post = sum(1 for a, b in zip(G, H) if a > 0 and b > 0)
    check("7 double-positive cells in 10d LAX7R pre-treatment, and 7 in 10g",
          dp_pre == 7 and dp_post == 7, f"pre={dp_pre}, post={dp_post}")

    print("Dynamic range of P-STAT5 across the five samples in the sheet")
    stat5 = {"10d LAX7 pre": "B", "10d LAX7R pre": "E", "10g LAX7R post": "H",
             "10j JFK125R pre": "L", "10m JFK125R post": "P"}
    erk = {"10d LAX7 pre": "A", "10d LAX7R pre": "D", "10g LAX7R post": "G",
           "10j JFK125R pre": "K", "10m JFK125R post": "O"}
    max_stat5 = {k: max(cols[c]) for k, c in stat5.items()}
    max_erk = {k: max(cols[c]) for k, c in erk.items()}
    for k in stat5:
        print(f"      {k:18s} max P-ERK = {max_erk[k]:12,.1f}   max P-STAT5 = {max_stat5[k]:12,.1f}")
    others = [v for k, v in max_stat5.items() if k != "10g LAX7R post"]
    check("P-STAT5 maximum in the other four samples is below 280,000",
          max(others) < 280000, f"max = {max(others):,.1f}")
    check("P-STAT5 maximum in 10g LAX7R post equals the 10d LAX7R pre P-ERK maximum (1,253,055.1)",
          max_stat5["10g LAX7R post"] == max_erk["10d LAX7R pre"],
          f"{max_stat5['10g LAX7R post']:,.1f}")
    check("10g LAX7R post P-STAT5 maximum is more than 4x the next-highest sample's",
          max_stat5["10g LAX7R post"] > 4 * max(others),
          f"ratio = {max_stat5['10g LAX7R post'] / max(others):.2f}")

    if "--figures" in sys.argv:
        make_figures(cols)

    print()
    if FAILURES:
        print(f"{N_CHECKS - len(FAILURES)}/{N_CHECKS} checks passed; FAILED: " + "; ".join(FAILURES))
        sys.exit(1)
    print(f"{N_CHECKS}/{N_CHECKS} checks passed")


def make_figures(cols):
    import numpy as np
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image

    os.makedirs(FIGS, exist_ok=True)
    D, E, G, H = cols["D"], cols["E"], cols["G"], cols["H"]

    # Figure 1: source-data scatter plots
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.8), dpi=150)
    ax[0].scatter(D, E, s=6, c="#1f4e79", alpha=0.6)
    ax[0].set_title("Source Data 10d: LAX7R, pre-treatment\ncol D (P-ERK) vs col E (P-STAT5)")
    ax[1].scatter(G, H, s=6, c="#a32020", alpha=0.6)
    ax[1].set_title("Source Data 10g: LAX7R, post treatment\ncol G (P-ERK) vs col H (P-STAT5)")
    ax[2].scatter(D, E, s=22, facecolors="none", edgecolors="#1f4e79", label="10d (P-ERK, P-STAT5)")
    ax[2].scatter(H, G, s=6, c="#a32020", alpha=0.7, label="10g with axes swapped (col H, col G)")
    ax[2].set_title("10g plotted with its two columns swapped\noverlays 10d exactly (1,461/1,461 cells)")
    ax[2].legend(loc="upper right", fontsize=8)
    for a in ax:
        a.set_xlabel("P-ERK peak area [AUC]" if a is not ax[2] else "x value")
        a.set_ylabel("P-STAT5 peak area [AUC]" if a is not ax[2] else "y value")
        a.ticklabel_format(style="sci", scilimits=(0, 0), axis="both")
    fig.suptitle("Chan et al., Nature 2020 (10.1038/s41586-020-2513-4), MOESM15, sheet 'EDF 10 d,g,j,m'",
                 fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "fig1_source_data_swap.png"))
    plt.close(fig)

    # Figure 2: published panels, bottom row of Extended Data Fig. 10
    im = Image.open(IMG).convert("RGB")
    # Crop windows (pixels) around each bottom-row panel, including its title and axis labels.
    panels = [
        ("Published 10d (left)\nLAX7, pre-treatment", (30, 1355, 420, 1792)),
        ("Published 10d (right)\nLAX7R, pre-treatment", (425, 1355, 730, 1792)),
        ("Published 10g\nLAX7R, post-DPH-Tram", (735, 1355, 1095, 1792)),
        ("Published 10j\nJFK125R, pre-treatment", (1100, 1355, 1495, 1792)),
        ("Published 10m\nJFK125R, post-BCI-Ruxo", (1500, 1355, 1860, 1792)),
    ]
    fig, ax = plt.subplots(1, 5, figsize=(18, 4.6), dpi=150)
    for a, (title, box) in zip(ax, panels):
        a.imshow(im.crop(box))
        a.set_title(title, fontsize=9)
        a.axis("off")
    fig.suptitle("Published Extended Data Fig. 10, bottom row (x = P-ERK, y = P-STAT5). "
                 "Panel 10g is the transpose of the LAX7R pre-treatment distribution.", fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "fig2_published_panels.png"))
    plt.close(fig)

    # Figure 3: zoomed published 10g vs Source Data 10g (arcsinh scale) showing the 7 double-positive dots
    G_arr = np.asarray(G, dtype=float)
    H_arr = np.asarray(H, dtype=float)
    dp_mask = (G_arr > 0) & (H_arr > 0)
    scale = 20000.0
    gx, gy = np.arcsinh(G_arr / scale), np.arcsinh(H_arr / scale)

    fig, ax = plt.subplots(1, 2, figsize=(10.5, 5.0), dpi=150)
    ax[0].imshow(im.crop((808, 1455, 1088, 1742)))
    ax[0].set_title("Published Extended Data Fig. 10g (zoomed)\n7 interior double-positive dots match swapped 10d", fontsize=10)
    ax[0].axis("off")

    ax[1].scatter(gx[~dp_mask], gy[~dp_mask], s=10, c="#222222", alpha=0.55, label="Single-positive / zero cells (n = 1,454)")
    ax[1].scatter(gx[dp_mask], gy[dp_mask], s=42, c="#b31b1b", zorder=5, label="7 double-positive cells (swapped from 10d)")
    ax[1].set_title("Source Data 10g (arcsinh(AUC / 20,000))\nSame 7-dot constellation: left trio, mid triangle, upper-right", fontsize=10)
    ax[1].set_xlabel("P-ERK, arcsinh(AUC / 20,000)")
    ax[1].set_ylabel("P-STAT5, arcsinh(AUC / 20,000)")
    ax[1].set_xlim(-0.35, 3.6)
    ax[1].set_ylim(-0.35, 5.1)
    ax[1].legend(loc="upper right", fontsize=8)
    fig.suptitle("Published panel 10g was plotted directly from the swapped 10d source data", fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "fig3_published_10g_constellation.png"))
    plt.close(fig)
    print("figures written to figures/")


if __name__ == "__main__":
    main()
