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

## 3. Fine scan

**Output** Per-population firing rates on a 20 × 20 grid inside each fitted search region.

### Experiment files

[`exp_configs/batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_drxe_rxi/`](../../exp_configs/batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_drxe_rxi/)

| File | Role |
| --- | --- |
| `exp_cfg.py` | Sets `EXP_LABEL` and `POPS_USED` for each run, configures the disconnected network, and writes the per-job results. |
| `regions/regions_<EXP_LABEL>.json` | Fitted parallelogram for each population, from [coarse scan processing](#2-coarse-scan-processing). `exp_cfg.py` loads it into `cfg.drxe_rxi_regions`. |
| `batch_params.py` | Maps each grid index pair to excitatory and inhibitory background input rates for each population. |

### Shared settings

- **`exp_cfg.py`**
  - `duration = 12000` ms · simulation duration.
  - `t0_calc = 7000` ms · start of the 7–12 s measurement window.
  - Uses the [coarse-scan network settings](#network-changes-in-exp_cfgpy). It replaces all recurrent inputs with Poisson surrogates at the rates in `target_state_1.csv` and uses `wmult = 0.25` and `EEGain = 0.5`.
  - Loads background synaptic weights from `wx_target_psp_0.5_soma_mech1_vrest_pyr_-70.json`. Both background inputs are somatic Poisson inputs. `batch_params.py` supplies their rates.
- **`batch_params.py`**
  - `N_DRXE = N_RXI = 20` · `drxe_num` and `rxi_num` each range from 0 to 19.

### Set the input rates in `batch_params.py`

`post_update()` uses the same index pair `(m, j) = (drxe_num, rxi_num)` for every population in the job. Each population uses its own `regions[pop]` geometry, with `q = rxi_rxe_slope`.

```text
rxi(j)       = rxi0 + j * drxi / (N_RXI - 1)
rxe_right(j) = rxe0 + (rxi(j) - rxi0) / q
rxe(m, j)    = rxe_right(j) - drxe + m * drxe / (N_DRXE - 1)
```

1. Scan `rxi` from bottom to top and `rxe` from left to right within each row.
2. Replace exact zeros with `0.001` Hz. Exclude a population at that grid point if either rate is negative. Skip the simulation if every population is excluded.
3. Write `rxe` and `rxi` to `cfg.bkg_spike_inputs[pop]['exc']['r']` and `cfg.bkg_spike_inputs[pop]['inh']['r']` for the retained populations.

### Runs used for background-rate selection

`EXP_LABEL` selects the region file and names the run directory. `POPS_USED` defines the population group before exclusions at individual grid points. The [shared settings](#shared-settings) apply to all 13 runs.

| `EXP_LABEL` | `POPS_USED` | Input file under `regions/` |
| --- | --- | --- |
| `it2` | IT2 | `regions_it2.json` |
| `it3` | IT3 | `regions_it3.json` |
| `it4` | ITP4, ITS4 | `regions_it4.json` |
| `it5` | IT5A, IT5B | `regions_it5.json` |
| `it6` | IT6 | `regions_it6.json` |
| `ct` | CT5A, CT5B, CT6 | `regions_ct.json` |
| `pt5b` | PT5B | `regions_pt5b.json` |
| `pv` | PV2, PV3, PV4, PV5A, PV5B, PV6 | `regions_pv.json` |
| `som` | SOM2, SOM3, SOM4, SOM5A, SOM5B, SOM6 | `regions_som.json` |
| `vip` | VIP2, VIP3, VIP4, VIP5A, VIP5B, VIP6 | `regions_vip.json` |
| `ngf` | NGF1, NGF2, NGF3, NGF4, NGF5A, NGF5B, NGF6 | `regions_ngf.json` |
| `tc_htc_tcm` | TC, HTC, TCM | `regions_tc_htc_tcm.json` |
| `ti_tim_ire_irem` | TI, TIM, IRE, IREM | `regions_ti_tim_ire_irem.json` |

### Fine-scan saved results

All 13 runs are under this save directory.

```text
exp_results_hpc/batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_drxe_rxi/2d_20x20_psp_0.5_xsec_soma_soma/
```

**Per-job JSON files**

- **`cfg/cfg_<job>_drxe_<m>_rxi_<j>.json`**
  - `simConfig.drxe_num` and `simConfig.rxi_num` · grid indices. The common upper-corner filename is `cfg_00399_drxe_19_rxi_19.json`.
- **`results/result_<job>_drxe_<m>_rxi_<j>.json`** · written by `exp_cfg.py` in `post_run()`
  - `rates` · mean firing rate in Hz by population over 7–12 s. Excluded populations have no entry for that grid point.
  - `v_med_min`, `v_med_max`, `v_thresh_avg`, `v_thresh_std` · per-population voltage metrics for the diagnostic maps.

**Handoff** The config and result JSONs feed [background-rate selection](#4-select-background-rates).

### Fine-scan run directories

These directories are relative to the [fine-scan save directory](#fine-scan-saved-results).

- `exp_it2_sz_20_20_t_7.0_12.0_wx_psp_0.5_wmult_0.25_ee_0.5_lsec_0_xsec_soma_soma/`
- `exp_it3_sz_20_20_t_7.0_12.0_wx_psp_0.5_wmult_0.25_ee_0.5_lsec_0_xsec_soma_soma/`
- `exp_it4_sz_20_20_t_7.0_12.0_wx_psp_0.5_wmult_0.25_ee_0.5_lsec_0_xsec_soma_soma/`
- `exp_it5_sz_20_20_t_7.0_12.0_wx_psp_0.5_wmult_0.25_ee_0.5_lsec_0_xsec_soma_soma/`
- `exp_it6_sz_20_20_t_7.0_12.0_wx_psp_0.5_wmult_0.25_ee_0.5_lsec_0_xsec_soma_soma/`
- `exp_ct_sz_20_20_t_7.0_12.0_wx_psp_0.5_wmult_0.25_ee_0.5_lsec_0_xsec_soma_soma/`
- `exp_pt5b_sz_20_20_t_7.0_12.0_wx_psp_0.5_wmult_0.25_ee_0.5_lsec_0_xsec_soma_soma/`
- `exp_pv_sz_20_20_t_7.0_12.0_wx_psp_0.5_wmult_0.25_ee_0.5_lsec_0_xsec_soma_soma/`
- `exp_som_sz_20_20_t_7.0_12.0_wx_psp_0.5_wmult_0.25_ee_0.5_lsec_0_xsec_soma_soma/`
- `exp_vip_sz_20_20_t_7.0_12.0_wx_psp_0.5_wmult_0.25_ee_0.5_lsec_0_xsec_soma_soma/`
- `exp_ngf_sz_20_20_t_7.0_12.0_wx_psp_0.5_wmult_0.25_ee_0.5_lsec_0_xsec_soma_soma/`
- `exp_tc_htc_tcm_sz_20_20_t_7.0_12.0_wx_psp_0.5_wmult_0.25_ee_0.5_lsec_0_xsec_soma_soma/`
- `exp_ti_tim_ire_irem_sz_20_20_t_7.0_12.0_wx_psp_0.5_wmult_0.25_ee_0.5_lsec_0_xsec_soma_soma/`

## 4. Select background rates

**Notebook** [`select_rx_points.ipynb`](../../exp_configs/batch_rxbkg_unconn_state1_mech1/select_rx_points.ipynb), section `Main`.

**Output** One excitatory and inhibitory background input-rate pair per population, plus diagnostic plots.

### Inputs

| File | Used for |
| --- | --- |
| `cfg/cfg_*.json` and `results/result_*.json` | Grid indices and measured firing rates (`rates[pop]`) from the [13 fine runs](#fine-scan-run-directories). |
| `regions/regions_<EXP_LABEL>.json` | Boundaries of each population's search region. |
| `target_state_1.csv` | Target firing rate `r0` in Hz (`target_rate` by `pop_name`). |
| `wx_target_psp_0.5_soma_mech1_vrest_pyr_-70.json` | Fixed excitatory and inhibitory synaptic weights for the output CSV. |

The notebook reads the fine-run hierarchy under `exp_results/`. The region, target, and weight files are under the [fine-scan experiment config directory](../../exp_configs/batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_drxe_rxi/).

### Search region and map coordinates

The fine-scan region is a parallelogram in `(rxe, rxi)`. At each `rxi`, measure the horizontal offset `δe` from the right edge at that height. This makes the map rectangular in `(δe, rxi)`.

| Map coordinate | Lower bound | Upper bound |
| --- | --- | --- |
| `δe` · excitatory rate offset | `−drxe` (left edge) | `0` (right edge) |
| `rxi` · inhibitory input rate | `rxi0` (bottom edge) | `rxi0 + drxi` (top edge) |

`drxe` and `drxi` in the region JSON are the width and height in Hz. The notebook labels the offset axis `drxe`. Grid points skipped in the fine scan remain missing within these bounds.

### Choose one rate pair per population

1. **Build the firing-rate map.** Join the fine-scan configs and results by job ID. Place each measured population rate at its grid point.
2. **Interpolate and smooth.** Linearly interpolate the map from 20 × 20 to 200 × 200 over the same bounds. Apply Gaussian smoothing using the valid samples and keep the missing-data mask.
3. **Draw the target contour.** Find the line where the smoothed firing rate equals the population target `r0`. Each point on this line represents a candidate input-rate pair.
4. **Take the middle point.** Follow the contour points in the order returned by Matplotlib. If there are multiple segments, append their point lists in that order. Choose the middle point by counting points along the list. With two middle points, use the second.
5. **Recover the input rates.** Read `rxi` from the selected point. Add its horizontal offset `δe` to `rxe_right(rxi)`, the right-edge rate at that height from the [fine-scan equations](#set-the-input-rates-in-batch_paramspy). Clamp `rxe` to zero if negative and round both rates to integer Hz for the CSV.

**Code** `load_job_idx()` and `load_data()` join the fine results. `prepare_maps()` interpolates and smooths the map, extracts the contour, and picks the midpoint. `calc_rxe()` converts the selected offset to the excitatory input rate.

### Processing runs

Both passes use `n_grid = 200` and `σ = sm_win / 3.5` per axis. `pop_groups` selects the input fine runs. `proc_label` and `sm_win` form the output directory name.

| `proc_label` | Input fine runs | Populations | `sm_win` | σ (interpolated grid cells) | Output directory |
| --- | --- | ---: | ---: | ---: | --- |
| `ctx` | 11 cortical groups | 36 | 21 | 6 | `rxsel_ctx_sm_21/` |
| `thal` | `tc_htc_tcm`, `ti_tim_ire_irem` | 7 | 41 | 11.7 | `rxsel_thal_sm_41/` |

### Tables and model handoff

The notebook writes both output directories alongside the fine runs, under

```text
exp_results/batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_drxe_rxi/2d_20x20_psp_0.5_xsec_soma_soma/
```

The saved copies are available under the same path in `exp_results_hpc/`.

| File in each output directory | Contents |
| --- | --- |
| `rx_sel.csv` | One row per population. `rxe` and `rxi` are the selected input rates in Hz. `wxe`, `wxi`, `xe_sec`, and `xi_sec` give the weights and somatic sections. |
| `rx_sel_info.json` | Per-population selection settings, contour vertex index, rectangular coordinates (`x_sel`, `y_sel`), and unrounded input rates (`rxe_sel`, `rxi_sel`). |

- **Combined CSV** [`rx_bkg_mid_sm_ctx21_thal41.csv`](../../exp_configs/batch_rxbkg_state1_mech1/net_newsec_var_seed/rx_bkg_mid_sm_ctx21_thal41.csv) in `exp_configs/batch_rxbkg_state1_mech1/net_newsec_var_seed/`. Its 36 cortical rows and 7 thalamic rows match the two `rx_sel.csv` exports. ***The CSV merge step has yet to be traced.***
- **Table S3** Lists the same 43 input-rate pairs.
- **Model input** `exp_cfg.py` reads the combined CSV in `_build_bkg_spike_inputs()` to configure the background rates, weights, and sections.

### Plots

#### Notebook outputs

- `plot_maps()` overlays the target contour and selected point on the smoothed maps.
- `plot_slice()` compares measured and smoothed firing rates at the grid row nearest the selected `rxi`.
- The notebook saves one `map_figs/<pop>.png` per population in each output directory.

#### Fig. 2C · IT5A rate map

The manuscript labels the red dot as the chosen background input pair. The [replay](fig2c_replay/README.md) compares the manuscript and the notebook outputs on the same axes.

| Source | Contour | Horizontal offset `δe` (kHz) | Inhibitory input `rxi` (kHz) |
| --- | ---: | ---: | ---: |
| Archived selection and notebook replay, Gaussian `sm_win = 21` | 5 Hz | −2.572 | 2.081 |
| Fig. 2C, measured from the raster | ≈2 Hz | −3.620 | 2.279 |
| Fig. 2C reconstruction, box `sm_win = 71` | 2 Hz | −3.617 | 2.282 |

- **Search region** The panel bounds and the four steps of its missing-data mask match the IT5A fine grid.
- **Selected rates** The selection CSV, Table S3, model input CSVs, and saved simulation configs all give `rxe = 8705` Hz and `rxi = 2081` Hz for IT5A.
- **Plotted contour** The Gaussian selection map gives 1.74 Hz at the manuscript dot. The box-filtered reconstruction closely matches the manuscript contour and red dot on the same IT5A grid.

***The original Fig. 2C export has yet to be traced.***

#### Fig. 2D–E · Validation with fixed background rates

- **D** IT5A firing-rate trace from one realization. The seed, plot input, and export have yet to be traced.
- **E** Boxplot of IT5A mean firing rates. The box, median, mean, and whiskers match the summaries from the 6–10 s cortical validation run within raster precision.

**Fig. 2E archive** `exp_results_hpc/batch_rxbkg_unconn_state1_mech1/net_newsec_var_seed/exp_ctx_unconn_nseed_15_t_6.0_10.0_wmult_0.25_ee_0.5/`.

| Statistic (Hz) | Fig. 2E raster | Archived 6–10 s results |
| --- | ---: | ---: |
| Lower whisker | 4.856 | 4.854 |
| First quartile | 4.948 | 4.946 |
| Median | 5.089 | 5.087 |
| Mean | 5.105 | 5.104 |
| Third quartile | 5.224 | 5.223 |
| Upper whisker | 5.467 | 5.464 |

All 14 saved configs use `rxe = 8705` Hz and `rxi = 2081` Hz for IT5A with all recurrent connections frozen. The archive contains 14 result JSONs and lacks seed 1003. The manuscript caption specifies 15 trials. ***The Fig. 2E export and its exact trial count have yet to be traced.***

The [7–10 s cortical validation run](#5-validate-background-rates-in-all-surrogate-cortex) also uses the Table S3 pair and supplies Fig. 3C and the Table S5 `All-surr.` column. Its IT5A boxplot statistics differ from Fig. 2E.

## 5. Validate background rates in all-surrogate cortex

**Outputs** Blue `Surr.` boxplots in Fig. 3C and the `All-surr.` column of Table S5. Fig. 3A shows the circuit setup.

### Experiment files

The scripts and input files listed below are in [`exp_configs/batch_rxbkg_state1_mech1/net_newsec_ee_fade_var_seed/`](../../exp_configs/batch_rxbkg_state1_mech1/net_newsec_ee_fade_var_seed/).

**`exp_cfg.py`** · `EXP_LABEL = 'ctx_unconn'`

| Setting | Value or input file |
| --- | --- |
| Active populations | `POPS_USED` · all 36 cortical populations (`PYR_POPS`, `PV_POPS`, `SOM_POPS`, `VIP_POPS`, `NGF_POPS`). |
| Surrogate connections | `SURR_INP_ON = 1`, `conns_frozen = 'all'`. Both intracortical and thalamocortical inputs come from Poisson surrogates. `target_state_1.csv` sets the source populations' firing rates and the targets used to calculate cortical rate errors. |
| Background synaptic input | `rx_bkg_mid_sm_ctx21_thal41.csv` supplies the [selected rates](#4-select-background-rates), weights, and somatic sections. This run uses the 36 cortical rows. `noise = 1` and `replace_bkg_spikes_by_ou = 0` give Poisson input. Rates are floored at `0.001` Hz. |
| Tonic current | `ibkg_mech1_verest_-70_thal_spkthr.json` supplies baseline `IClamp` amplitudes for the listed cortical populations. |
| Membrane mechanisms | `mech_changes_1.json` supplies the parameter changes applied by `modify_net_params()`. |
| Connection weights | `wmult = 0.25`, `EEGain = 0.5`. |
| Postsynaptic sections | `target_sec_1.json` sets the section lists by pathway in `modify_net_params()`. |
| Simulation and rate window | `duration = 10000` ms, `t0_calc = 7000` ms. Rates are measured over 7–10 s. |

**`batch_params.py`**

- `N_SEEDS = 15` gives `seed_main = 1000, …, 1014`.
- `post_update()` sets the stimulation, connection, and surrogate base seeds to `seed_main`, `2 × seed_main`, and `3 × seed_main`. Excitatory and inhibitory background seeds are `seed_main + 10000 + n` and `seed_main + 20000 + n`, where `n` is the zero-based population index in `POPS_USED`.

### Saved results

```text
exp_results_hpc/batch_rxbkg_state1_mech1/net_newsec_ee_fade_var_seed/exp_ctx_unconn_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5/
```

| Per-trial file | Used for |
| --- | --- |
| `cfg/cfg_<job>_seed_<seed>.json` | Run settings and per-population inputs in `simConfig`. For seeds 1000 and 1014, the saved rates, weights, and sections for all 36 cortical populations match the input CSV. |
| `results/result_<job>_seed_<seed>.json` | `rates[pop]` gives the measured firing rate in Hz. Use the 36 active cortical keys and omit the surrogate keys ending in `frz`. `t_limits_r = [7, 10]` in all 15 files. |

Job IDs run from `00000` to `00014`. `exp_cfg.py` writes the summary in `post_run()` using `calc_rates_and_cvs()`. The population rate is the total spike count in 7–10 s divided by the number of cells and by 3 s.

### Rate errors and boxplots

**Analysis notebook** [`exp_configs/batch_rxbkg_state1_mech1/net_newsec_ee_fade_var_seed/compare_rates.ipynb`](../../exp_configs/batch_rxbkg_state1_mech1/net_newsec_ee_fade_var_seed/compare_rates.ipynb)

| Input | What the notebook reads |
| --- | --- |
| `results/result_<job>_seed_<seed>.json` under the [saved `ctx_unconn` run](#saved-results-1) | One file per seed. `rates[pop]` is the simulated mean firing rate for cortical population `pop` over 7–10 s. The notebook labels this run `surr`. |
| [`exp_configs/batch_rxbkg_state1_mech1/net_newsec_ee_fade_var_seed/target_state_1.csv`](../../exp_configs/batch_rxbkg_state1_mech1/net_newsec_ee_fade_var_seed/target_state_1.csv) | One target firing rate (`target_rate`, in Hz) per population (`pop_name`). |

1. **Calculate signed errors.** For each population and seed, subtract that population's target firing rate from its simulated mean firing rate. The result is one error in Hz. `center=True` enables this subtraction in `plot_rates()`.
2. **Fig. 3C.** The first `plot_rates()` definition in the notebook (section “Plot rate distr. across seeds”) draws one vertical boxplot per population from its 15 errors. The three axes show `PYR_POPS + NGF_POPS`, `PV_POPS + SOM_POPS`, and `VIP2, VIP3` (32 populations in total). The boxes show quartiles, with a median line, a mean marker, and 1.5-IQR whiskers.
3. **Table S5.** Report the mean and sample standard deviation of the same 15 errors for each of the 36 populations. All 36 values match the manuscript `All-surr.` column at its reported precision. IT5A gives `0.06 ± 0.14` Hz from the selected input pair `rxe = 8705` Hz and `rxi = 2081` Hz.

**Local inputs for replay** All 15 summaries and the seed-1000 config are in [`data/snapshots/ctx_surr/`](../paper_figure_data_oct19/data/snapshots/ctx_surr/). The [figure data index](../paper_figure_data_oct19/figure_data_map.md) records the source selection. ***The final Fig. 3C assembly and export have yet to be traced.***
