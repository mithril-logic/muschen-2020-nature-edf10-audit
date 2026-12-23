# Source-data audit of Chan et al., *Nature* (2020): Extended Data Fig. 10d vs 10g

**Author:** lordmaster (mithril-logic)

This repository documents an anomaly in the publisher-hosted source data of one *Nature* paper from the Müschen lab. Every number below is computed directly from the unmodified files bundled in [`data/`](data/), and every claim is re-checked by [`scripts/reproduce.py`](scripts/reproduce.py). The observations describe the published data and figure; they do not attribute intent to any individual.

## Paper

**Chan et al., *Nature* (2020).** "Signalling input from divergent pathways subverts B cell transformation."
Lai N. Chan, Mark A. Murakami, Mark E. Robinson, Rebecca Caeser, Teresa Sadras, Jaewoong Lee, Kadriye Nehir Cosgun, Kohei Kume, Vishal Khairnar, Gang Xiao, Mohamed A. Ahmed, Eamon Aghania, Gauri Deb, Christian Hurtz, Seyedmehdi Shojaee, Chao Hong, Petri Pölönen, Mandon A. Nix, Zhengshan Chen, Chun Wei Chen, Jianjun Chen, Andreas Vogt, Merja Heinäniemi, Olli Lohi, Arun P. Wiita, Shai Izraeli, Huimin Geng, David M. Weinstock & Markus Müschen (senior and corresponding author).
*Nature* 583, 845-851, published online 22 July 2020. DOI: [10.1038/s41586-020-2513-4](https://doi.org/10.1038/s41586-020-2513-4) (PMID 32699415, PMC7394729).

## Summary

**Airtight finding.** In the Source Data file for Extended Data Fig. 10 (`41586_2020_2513_MOESM15_ESM.xlsx`, sheet `EDF 10 d,g,j,m`), the 1,461 single-cell measurements deposited for **Extended Data Fig. 10g** (LAX7R B-ALL cells isolated from mouse bone marrow after in vivo DPH + trametinib treatment) are identical, cell by cell and in the same row order, to the 1,461 measurements deposited for **Extended Data Fig. 10d, right panel** (LAX7R cells before in vivo treatment), with the two phosphoprotein columns exchanged. The published Extended Data Fig. 10g shows the transposed distribution.

Two measurements of the same single cells cannot agree to the last stored decimal across 1,461 cells. A second, independent sample taken from relapsed tumours in mice after four weeks of combination therapy cannot reproduce the pre-treatment sample's 1,461 measurements exactly, let alone with the P-ERK and P-STAT5 channels swapped.

## What the source data show

The sheet labels the two blocks "Source data for Ext Data Figure 10d" and "Source data for Ext Data Figure 10g". Within them:

| Block | Sample label | P-ERK column | P-STAT5 column | Rows |
|---|---|---|---|---:|
| 10d | `LAX7R, pre-treatment` | D | E | 1,461 |
| 10g | `LAX7R, post treatment` | G | H | 1,461 |

* **Column D (10d P-ERK) equals column H (10g P-STAT5) in 1,461 of 1,461 rows**, with a maximum absolute difference of 0. Column D contains 1,446 distinct non-zero values, many stored to 9 or more decimals.
* **Column E (10d P-STAT5) equals column G (10g P-ERK) in 1,461 of 1,461 rows**, with a maximum absolute difference of 0.
* Without the swap the columns do not match: column D equals column G in only 2 of 1,461 rows.
* The sheet contains no formulas, only hardcoded values.
* Example rows (Excel row: 10d as P-ERK, P-STAT5 | 10g as P-ERK, P-STAT5):
  * Row 736: (96118.8312960418, 26779.7671581306) | (26779.7671581306, 96118.8312960418)
  * Row 1062: (144028.82981158, 57240.0940192463) | (57240.0940192463, 144028.82981158)
  * Row 183: (0, 82348.6361293234) | (82348.6361293234, 0)

![Source data scatter plots](figures/fig1_source_data_swap.png)

### Dynamic-range check on which way the swap runs

Across the five single-cell samples in the same sheet, the largest P-STAT5 value stays below 280,000, while P-ERK reaches about 1.25 to 1.38 million in the ERK-driven samples:

| Sample | Max P-ERK | Max P-STAT5 |
|---|---:|---:|
| 10d LAX7, pre-treatment | 236,777.0 | 240,904.7 |
| 10d LAX7R, pre-treatment | 1,253,055.1 | 237,216.6 |
| **10g LAX7R, post treatment** | 237,216.6 | **1,253,055.1** |
| 10j JFK125R, pre-treatment | 351,582.3 | 278,239.3 |
| 10m JFK125R, post treatment | 1,381,031.5 | 239,644.0 |

The 10g post-treatment block is the only one whose P-STAT5 values reach 1.25 million, and that maximum is exactly the P-ERK maximum of the 10d LAX7R pre-treatment block. This fits the post-treatment block being the pre-treatment block with its channels exchanged, rather than the reverse.

## What the published figure shows

The legend describes panel d as single-cell phosphoprotein analysis of LAX7 and LAX7R "prior to in vivo treatment", and panels g and m as the same analysis of LAX7R and JFK125R cells isolated from bone marrow after treatment, "to elucidate the clonal composition" of the post-treatment leukaemia.

In the published bottom row, the x axis is ERK-pT202/Y204 and the y axis is STAT5-pY694:

* **10d, right (LAX7R, pre-treatment):** the main density lies along the x axis (high P-ERK, low P-STAT5), matching Source Data 10d.
* **10g (LAX7R, post-DPH-Tram):** the main density lies along the y axis (high P-STAT5, low P-ERK), which is the 10d distribution with its axes exchanged, and it shows the scattered double-positive cells in the interior.
* The other panels (10d left, 10j, 10m) have their own distinct shapes.

So the published panel 10g is consistent with the swapped source data, and the problem is not confined to the uploaded spreadsheet. More specifically, zooming into published panel 10g shows all **7 double-positive interior cells** in the exact geometric constellation of the swapped 10d rows—a vertical trio on the left (rows 736, 1294, 1450), a flat triangle in the middle (rows 741, 960, 1058), and a single higher outlier to the upper right (row 1062)—confirming that the published figure panel itself was plotted from the transposed 10d dataset.

![Published panels](figures/fig2_published_panels.png)

![Published 10g vs Source Data 10g 7-dot constellation](figures/fig3_published_10g_constellation.png)

## Novelty

As of 22 December 2026, the For Better Science post of 8 December 2026 ([The Thrifty Herr Müschen](https://forbetterscience.com/2026/12/08/the-thrifty-herr-muschen/)) mentions this DOI only for a Western blot reuse involving a 2015 *Cancer Cell* figure, and web searches for this DOI together with Extended Data Fig. 10, LAX7R or the source data returned no report of this swap. PubPeer could not be checked directly because its search page did not render. The finding appears to be new, but that has not been confirmed on PubPeer.

## Data files

See [`data/MANIFEST.md`](data/MANIFEST.md) for file descriptions, sizes, SHA-256 checksums and official URLs.

| File | Contents | SHA-256 |
|---|---|---|
| `data/41586_2020_2513_MOESM15_ESM.xlsx` | Source Data Extended Data Fig. 10 | `7344a8bf7089f5676ae6c2b0e54a64604bde89b89a425a899f8c951e52086632` |
| `data/EDF10_nihms-1589127-f0014.jpg` | Published Extended Data Fig. 10 image | `5c69f7d1431ce23dea51573ab5e413edb86deefc5f58c74135ab378a48a6c3fb` |
| `data/PMC7394729.xml` | Full-text XML (legend and citation) | `2a61408977d99f29f82e4c8c94bcdfd8982f9c92af1d6fea2a88c7fc7cc66a7f` |

## Reproducing

```bash
git clone https://github.com/mithril-logic/muschen-2020-nature-edf10-audit
cd muschen-2020-nature-edf10-audit
pip install -r scripts/requirements.txt
python3 scripts/reproduce.py             # verifies checksums and recomputes every number above
python3 scripts/reproduce.py --figures   # also regenerates the three figures in figures/
```

The script exits with status 0 only if all 20 checks pass, and prints `20/20 checks passed`. Only `openpyxl` is needed for the checks; `matplotlib`, `numpy` and `Pillow` are needed only for `--figures`.

## Repository layout

```
README.md                 this write-up
figures/                  evidence figures (regenerated by scripts/reproduce.py --figures)
scripts/reproduce.py      verification script
scripts/requirements.txt  Python dependencies
data/                     unmodified source files
data/MANIFEST.md          file list, descriptions, sizes, SHA-256, official URLs
data/SHA256SUMS           SHA-256 checksums of the bundled files
```

## Licence note

The bundled source files are unmodified copies of the publisher's and PMC's files for the article, included for criticism and review. The images in `figures/` are plots computed from those files and crops of the published figure with added titles.
