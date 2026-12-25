# Fig. 2C replay

Replay the IT5A background-rate selection from the production 20 × 20 fine scan. The script runs the existing `select_rx_points.ipynb` functions for map allocation, interpolation, smoothing, contour extraction, midpoint selection, rate conversion, and plotting.

## Run locally

Run from the repository root with Python 3.10, NumPy, pandas, Matplotlib, SciPy, xarray, and Pillow. The replay was checked in `netpyne_batch` with Matplotlib 3.9.0 and xarray 2023.6.0.

```sh
python dev_scratch/tuning_proc_cleanup/fig2c_replay/replay.py
```

The `data/` directory contains the IT5A grid summaries, the archived IT5A selection, and crops of the manuscript panel and colorbar. The script reads the search region and target rate from the tracked experiment configs. The replay works offline with these inputs.

- [`output/comparison.png`](output/comparison.png) shows the manuscript, the archived selection replay, and a reconstruction of the panel on the same axes. The white × marks the manuscript dot's estimated position.
- [`output/comparison.json`](output/comparison.json) records the selected coordinates, the check against the archived selection and model CSV, and the comparison with the manuscript pixels.

## Findings

| Source | Contour | Smoothing window | Offset, inhibitory rate (kHz) |
| --- | ---: | --- | ---: |
| Archived IT5A selection replay | 5 Hz | Gaussian, `sm_win = 21` | −2.572, 2.081 |
| Manuscript Fig. 2C | ≈2 Hz from the panel colorbar | | −3.620, 2.279 |
| Fig. 2C reconstruction on the same IT5A grid | 2 Hz | Box, `sm_win = 71` | −3.617, 2.282 |

- The 5 Hz replay matches the archived contour vertex and yields `rxe = 8705` Hz and `rxi = 2081` Hz. The model CSV and Table S3 use this pair.
- At the manuscript dot, the raw scan interpolates to 1.69 Hz and the archived smoothing gives 1.74 Hz.
- Colors on both sides of the manuscript contour give a median of 1.94 Hz across ten raster rows. With the notebook's alternative box filter, the 2 Hz reconstruction places the marker within about 4 Hz in map coordinates. The RMS distance from the ten raster contour samples to the nearest reconstructed vertices is about 14 Hz. One raster pixel spans about 21 Hz horizontally and 17 Hz vertically.
- The reconstruction identifies a close match for the panel using the IT5A fine scan. The original export settings and code remain unverified.

## Refresh source data

Run the same command with `--refresh` to rebuild `data/` from `exp_results_hpc/` and `doc/paper/Bkg_paper_Nov13_1.docx`. This mode uses the sibling `sim_data_analyzer` repository to read the fine-scan result JSONs. It reads the `it5` run in `2d_20x20_psp_0.5_xsec_soma_soma/`, the IT5A row from `rxsel_ctx_sm_21/rx_sel_info.json`, and the embedded Fig. 2 image from the DOCX.

Each CSV row keeps the job ID, the two indices from the paired `cfg_*.json` and `result_*.json` filenames, and IT5A's firing rate, CV, and voltage statistic. The script checks the indices in the four configs surrounding the manuscript dot and in the upper-corner config. Each result uses the 7–12 s window. The marker coordinates are estimates from the raster, calibrated using the visible −6 and 0 kHz ticks on x and 0 and 4 kHz ticks on y. The contour color estimate uses the 2.5 and 12.5 Hz ticks on the colorbar.
