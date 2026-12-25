# Tuning data flow

- **Experiment definition** `exp_configs/<group>/<experiment>/`
- **Saved runs** `exp_results_hpc/<group>/<experiment>/<run>/`

## 1. Coarse scan

**Output** Per-job firing rates and voltage metrics on a coarse grid of excitatory and inhibitory background input rates.

### Experiment files

[`exp_configs/batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_rxe_rxi/`](../../exp_configs/batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_rxe_rxi/)

### Network changes in `exp_cfg.py`

- **Select active populations.** `POPS_USED` defines which populations are simulated as neurons.
- **Replace recurrent inputs.** `SURR_INP_ON = 1` and `conns_frozen = 'all'` replace all recurrent inputs to the active populations with Poisson surrogates. `fpath_frozen_rates` points to `target_state_1.csv`, which maps each source `pop_name` to its `target_rate` in Hz.
- **Add background synaptic input.** `add_bkg_spike_input = 1` enables excitatory (`exc`) and inhibitory (`inh`) inputs in `cfg.bkg_spike_inputs[pop]`.
  - `sec` and `noise` — `XE_SEC = XI_SEC = 'soma'` and `noise = 1` give somatic Poisson inputs.
  - `w` — `WX_FROM_JSON = 1` loads the fixed `wx_target[pop]['xe']` and `wx_target[pop]['xi']` weights from `wx_target_psp_0.5_soma_mech1_vrest_pyr_-70.json`. These weights target a somatic PSP amplitude of approximately 0.5 mV.
  - `r` — rate in Hz, initialized to `0` and set per job by `batch_params.py`.
- **Add tonic somatic current.** `USE_IBKG = 1` enables `cfg.IClamp`. Its `amp` values come from `ibkg_mech1_verest_-70_thal_spkthr.json` for active populations listed in the file.
- **Adjust membrane mechanisms.** `MECH_FROM_JSON = 1` loads `mech_changes_1.json`. `modify_net_params()` applies the specified multipliers to cell mechanism parameters.
- **Scale connection weights.** `wmult = 0.25` scales the connection weight matrix and `EEGain = 0.5` applies an additional cortical E–E gain.
- **Set postsynaptic sections.** `modify_net_params()` sets the section list for each pathway from `target_sec_1.json`.

### Scan settings

- **`exp_cfg.py`**
  - `duration = 5000` ms · simulation duration.
  - `t0_calc = 3000` ms · start of the 3–5 s measurement window.
- **`batch_params.py`**
  - `get_batch_params()` defines `rxe = linspace(1, RXE_MAX, 20)` and `rxi = linspace(1, RXI_MAX, 20)`, in Hz. `RXE_MAX` and `RXI_MAX` are set in this file for each run variant. The historical values are listed under [Saved results](#saved-results).
  - For each of the 400 rate pairs, `post_update()` copies `cfg.rxe` to `cfg.bkg_spike_inputs[pop]['exc']['r']` and `cfg.rxi` to `cfg.bkg_spike_inputs[pop]['inh']['r']` for every active population.

### Saved results

All 13 runs share this save directory.

```text
exp_results_hpc/batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_rxe_rxi/2d_20x20_psp_0.5_xsec_soma_soma/
```

Run directory pattern. `<E>` and `<I>` are the `rxe` and `rxi` upper bounds in kHz as formatted in the directory name.

```text
exp_<label>_wx_psp_0.5_sz_20_20_rxmax_<E>_<I>_rxmin_1_1_t_3.0_5.0_wmult_0.25_ee_0.5_lensec_0_xsec_soma_soma/
```

**Per-job JSON files**

- **`cfg/cfg_<job>_rxe_<Hz>_rxi_<Hz>.json`**
  - `rxe` and `rxi` · grid coordinates in Hz.
- **`results/result_<job>_rxe_<Hz>_rxi_<Hz>.json`** · result metrics
  - `rates` · firing rates in Hz by population. Fine-region fitting uses the active populations.
  - `v_med_min`, `v_med_max`, `v_thresh_avg`, `v_thresh_std` · per-population voltage metrics for the voltage maps.

**Runs used for Table S7**

All runs below use 20 × 20 points, 5 s per job, and a 3–5 s rate window. In `batch_params.py`, `RXE_MAX` and `RXI_MAX` are the upper bounds in Hz for the excitatory (`rxe`) and inhibitory (`rxi`) background input rates. Each listed config is the upper grid corner. Its matching result file has the same job suffix under `results/`.

| Region | Run label | Active populations | `RXE_MAX` (Hz) | `RXI_MAX` (Hz) | Saved config |
| --- | --- | --- | ---: | ---: | --- |
| Cortex | `it2` | IT2 | 20000 | 4000 | `cfg/cfg_00399_rxe_20000_rxi_4000.json` |
| Cortex | `it3` | IT3 | 25000 | 5000 | `cfg/cfg_00399_rxe_25000_rxi_5000.json` |
| Cortex | `it4` | ITP4, ITS4 | 25000 | 5000 | `cfg/cfg_00399_rxe_25000_rxi_5000.json` |
| Cortex | `it5` | IT5A, IT5B | 25000 | 5000 | `cfg/cfg_00399_rxe_25000_rxi_5000.json` |
| Cortex | `it6` | IT6 | 25000 | 5000 | `cfg/cfg_00399_rxe_25000_rxi_5000.json` |
| Cortex | `ct` | CT5A, CT5B, CT6 | 25000 | 5000 | `cfg/cfg_00399_rxe_25000_rxi_5000.json` |
| Cortex | `pt5b` | PT5B | 25000 | 4000 | `cfg/cfg_00399_rxe_25000_rxi_4000.json` |
| Cortex | `pv` | PV2, PV3, PV4, PV5A, PV5B, PV6 | 15000 | 2500 | `cfg/cfg_00399_rxe_15000_rxi_2500.json` |
| Cortex | `som` | SOM2, SOM3, SOM4, SOM5A, SOM5B, SOM6 | 10000 | 5000 | `cfg/cfg_00399_rxe_10000_rxi_5000.json` |
| Cortex | `vip` | VIP2, VIP3, VIP4, VIP5A, VIP5B, VIP6 | 10000 | 5000 | `cfg/cfg_00399_rxe_10000_rxi_5000.json` |
| Cortex | `ngf` | NGF1, NGF2, NGF3, NGF4, NGF5A, NGF5B, NGF6 | 15000 | 3000 | `cfg/cfg_00399_rxe_15000_rxi_3000.json` |
| Thalamus | `tc_htc_tcm_ibkg_spkthr` | TC, HTC, TCM | 15000 | 3000 | `cfg/cfg_00399_rxe_15000_rxi_3000.json` |
| Thalamus | `ti_tim_ire_irem` | TI, TIM, IRE, IREM | 15000 | 1500 | `cfg/cfg_00399_rxe_15000_rxi_1500.json` |

### Data passed to fine-region fitting

See [Coarse scan processing](#2-coarse-scan-processing) for the join, plots, and fine-search regions.

### Coarse scan run directories

These 13 directories are relative to the [coarse scan save directory](#saved-results).

- `exp_it2_wx_psp_0.5_sz_20_20_rxmax_20.0_4.0_rxmin_1_1_t_3.0_5.0_wmult_0.25_ee_0.5_lensec_0_xsec_soma_soma/`
- `exp_it3_wx_psp_0.5_sz_20_20_rxmax_25.0_5.0_rxmin_1_1_t_3.0_5.0_wmult_0.25_ee_0.5_lensec_0_xsec_soma_soma/`
- `exp_it4_wx_psp_0.5_sz_20_20_rxmax_25.0_5.0_rxmin_1_1_t_3.0_5.0_wmult_0.25_ee_0.5_lensec_0_xsec_soma_soma/`
- `exp_it5_wx_psp_0.5_sz_20_20_rxmax_25.0_5.0_rxmin_1_1_t_3.0_5.0_wmult_0.25_ee_0.5_lensec_0_xsec_soma_soma/`
- `exp_it6_wx_psp_0.5_sz_20_20_rxmax_25.0_5.0_rxmin_1_1_t_3.0_5.0_wmult_0.25_ee_0.5_lensec_0_xsec_soma_soma/`
- `exp_ct_wx_psp_0.5_sz_20_20_rxmax_25.0_5.0_rxmin_1_1_t_3.0_5.0_wmult_0.25_ee_0.5_lensec_0_xsec_soma_soma/`
- `exp_pt5b_wx_psp_0.5_sz_20_20_rxmax_25.0_4.0_rxmin_1_1_t_3.0_5.0_wmult_0.25_ee_0.5_lensec_0_xsec_soma_soma/`
- `exp_pv_wx_psp_0.5_sz_20_20_rxmax_15.0_2.5_rxmin_1_1_t_3.0_5.0_wmult_0.25_ee_0.5_lensec_0_xsec_soma_soma/`
- `exp_som_wx_psp_0.5_sz_20_20_rxmax_10.0_5.0_rxmin_1_1_t_3.0_5.0_wmult_0.25_ee_0.5_lensec_0_xsec_soma_soma/`
- `exp_vip_wx_psp_0.5_sz_20_20_rxmax_10.0_5.0_rxmin_1_1_t_3.0_5.0_wmult_0.25_ee_0.5_lensec_0_xsec_soma_soma/`
- `exp_ngf_wx_psp_0.5_sz_20_20_rxmax_15.0_3.0_rxmin_1_1_t_3.0_5.0_wmult_0.25_ee_0.5_lensec_0_xsec_soma_soma/`
- `exp_tc_htc_tcm_ibkg_spkthr_wx_psp_0.5_sz_20_20_rxmax_15.0_3.0_rxmin_1_1_t_3.0_5.0_wmult_0.25_ee_0.5_lensec_0_xsec_soma_soma/`
- `exp_ti_tim_ire_irem_wx_psp_0.5_sz_20_20_rxmax_15.0_1.5_rxmin_1_1_t_3.0_5.0_wmult_0.25_ee_0.5_lensec_0_xsec_soma_soma/`

## 2. Coarse scan processing

**Notebook** [`proc_batch.ipynb`](../../exp_configs/batch_rxbkg_unconn_state1_mech1/proc_batch.ipynb), section `2D batch (rxe, rxi)`. The notebook collects the maps, fits the fine-search regions, displays the plots, and exports the region JSONs.

### Collect the maps

1. Read `simConfig.rxe` and `simConfig.rxi` from each `cfg/cfg_*.json`. `extract_batch_params_to_xr()` maps the sorted `(rxe, rxi)` grid to job IDs parsed from the filenames. [`batch_utils.py`](../../analysis/ou_tuning/batch_utils.py)
2. Read the matching `results/result_<job>_*.json` and populate the `rxe × rxi × pop` dataset. `rates[pop]` gives the coarse firing-rate map. Voltage metrics feed the diagnostic plots.

### Fit the fine-search region

**Implementation** `proc_batch.ipynb`. The thalamic fit and JSON export are in the cell containing `r_left = 0.5` and `json.dump()`.

1. Extract two contours of population firing rate. The low level `r_left` is 0.5 Hz for every population. The high level is a fixed value per cortical group or the target firing rate of each thalamic population.
   - **Cortex.** Use the original map. For each level, keep the segment containing the smallest `rxe`.
   - **Thalamus.** Smooth the map with a Gaussian (σ = 1 coarse-grid cell per axis). For each level, keep the longest segment with at least four points.
2. Draw a straight line through the leftmost and rightmost points of the high-rate contour. Its slope is `q = Δrxi / Δrxe`. Along the low-rate contour, take the largest horizontal gap `d₀ = max(rxe_line(rxi) − rxe_low)`.
3. Expand the strip to width `(1 + marg_l) × d₀`. Shift the fitted line right by `marg_r × d₀` to form the strip's right edge. Set the lower `rxi` to the coarse grid minimum (1 Hz) and the upper `rxi` to that of the rightmost high-rate contour point. If the lower-right corner has `rxe < 0`, raise the lower edge until that corner reaches `rxe = 0`.
4. Save `q` to three decimal places and the four geometry values in 10 Hz steps. The thalamic notebook cell rounds `q` before computing the edges and truncates the four geometry values to 10 Hz.

### Processing runs used for Table S7

Each row takes one coarse run directory (`exp_name_sub`) and its active populations (`pops_used`). All runs use the same low contour level, `r_left = 0.5` Hz. The thalamic high contour levels come from `target_state_1.csv`. [Population groups](#saved-results) · [Coarse scan run directories](#coarse-scan-run-directories)

| Input coarse run label | High contour level (Hz) | `marg_l` | `marg_r` | `smooth_sigma` (grid cells) | Output JSON |
| --- | --- | ---: | ---: | --- | --- |
| `it2` | 30 | 0.3 | 0.1 | Raw map | `regions_it2.json` |
| `it3` | 10 | 0.3 | 0.1 | Raw map | `regions_it3.json` |
| `it4` | 10 | 0.3 | 0.1 | Raw map | `regions_it4.json` |
| `it5` | 10 | 0.3 | 0.1 | Raw map | `regions_it5.json` |
| `it6` | 10 | 0.3 | 0.1 | Raw map | `regions_it6.json` |
| `ct` | 10 | 0.3 | 0.1 | Raw map | `regions_ct.json` |
| `pt5b` | 10 | 0.3 | 0.1 | Raw map | `regions_pt5b.json` |
| `pv` | 60 | 0.3 | 0.1 | Raw map | `regions_pv.json` |
| `som` | 60 | 0.3 | 0.1 | Raw map | `regions_som.json` |
| `vip` | 60 | 0.3 | 0.1 | Raw map | `regions_vip.json` |
| `ngf` | 10 | 0.3 | 0.1 | Raw map | `regions_ngf.json` |
| `tc_htc_tcm_ibkg_spkthr` | TC 8, HTC 8, TCM 2 | 0.8 | 0.8 | 1 | `regions_tc_htc_tcm.json` |
| `ti_tim_ire_irem` | TI 15, TIM 10, IRE 15, IREM 10 | 0.5 | 0.7 | 1 | `regions_ti_tim_ire_irem.json` |

### Processing outputs

#### Coarse plots

`proc_batch.ipynb` displays the original firing-rate heatmap with the fitted region overlaid and both input-rate axes in kHz. Fig. 2B uses IT5A from the `it5` run and the IT5A geometry in `regions_it5.json`.

***The final Fig. 2B export step has yet to be traced.***

#### `regions_<exp_label>.json`

1. **Export from coarse processing.** `proc_batch.ipynb` writes `regions_<exp_label>.json` next to the source run's `cfg/` and `results/` directories.

   ```text
   exp_results/batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_rxe_rxi/<exp_name_sub>/
   ```

2. **Transfer manually.** Place the fitted region JSONs in the fine-scan experiment config directory. This is a manual step in the paper workflow.

   ```text
   exp_configs/batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_drxe_rxi/regions/
   ```

3. **Load into the fine scan.** Fine-scan `exp_cfg.py` loads `regions_<EXP_LABEL>.json` from this directory into `cfg.drxe_rxi_regions`. `batch_params.py` uses `regions[pop]` to place each population's grid.

**File contents.** `regions` contains the geometry for each population. `params` contains the input selection and fitting settings for that processing pass.

| JSON field | Value written by the notebook |
| --- | --- |
| `regions[pop]` | Fitted geometry. `rxe0`, `rxi0` give the lower-right corner. `drxe` is the horizontal width and `drxi` the vertical height, all in Hz. `rxi_rxe_slope` gives the edge slope `q`. |
| `params.exp_name_sub` | Source coarse run directory relative to `exp_results/<exp_name>/`. |
| `params.r_levels` | `[low, high]` for a shared high contour, or `[low, [high₁, high₂, …]]` for population-specific high contours in `pops_used` order. Values are in Hz. |
| `params.r_margins` | `[marg_l, marg_r]` used in this fitting pass. |
| `params.smooth_sigma` | Gaussian standard deviation used in the thalamic fits. |
