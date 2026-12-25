# Background input validation in connected circuits

The [selected background inputs](tuning_data_flow_unconn.md#tables-and-model-handoff) are tested with recurrent connections active from the start. The three configurations are the cortical subcircuit, the thalamic subcircuit, and the full thalamocortical model. These runs use fixed background input and baseline tonic currents.

## 1. Configure the experiments

Each experiment directory contains `exp_cfg.py`, `batch_params.py`, and the input files below. The cortical and short thalamic runs use [`exp_configs/batch_rxbkg_state1_mech1/net_newsec_ee_fade_var_seed/`](../../exp_configs/batch_rxbkg_state1_mech1/net_newsec_ee_fade_var_seed/). The long thalamic run and the full A1 baseline use [`exp_configs/batch_rxbkg_state1_mech1/net_newsec_ctrl_var_seed/`](../../exp_configs/batch_rxbkg_state1_mech1/net_newsec_ctrl_var_seed/).

### Shared inputs and settings

| File or setting | Use |
| --- | --- |
| `rx_bkg_mid_sm_ctx21_thal41.csv` | Selected excitatory and inhibitory Poisson input rates, weights, and sections for each active population. `exp_cfg.py` clips the input rates below at 0.001 Hz. |
| `target_state_1.csv` | Target firing rates by population. These set the rates of any surrogate sources and provide the reference for the firing-rate errors. |
| `ibkg_mech1_verest_-70_thal_spkthr.json` | Baseline tonic current amplitudes for `IClamp`. |
| `mech_changes_1.json`, `target_sec_1.json` | Membrane mechanism changes and postsynaptic sections by pathway. |
| `exp_cfg.py` connectivity settings | `SURR_INP_ON = 1` builds the specified subnetwork. `CONNS_FROZEN` is empty. Connections among active populations are live. Inputs from populations outside an isolated subcircuit use fixed-rate Poisson surrogates. |
| `exp_cfg.py` weight scaling | `wmult = 0.25`, `EEGain = 0.5`. |
| `batch_params.py` | 15 trials with `seed_main` from 1000 to 1014. The stimulation, connection, and surrogate base seeds are `seed_main`, `2 * seed_main`, and `3 * seed_main`. |

### Active populations and pathways

| Configuration | Active populations | Recurrent pathways | Surrogate inputs |
| --- | --- | --- | --- |
| Connected cortical subcircuit | 36 cortical populations | Intracortical | Thalamocortical |
| Connected thalamic subcircuit | 7 thalamic populations | Intrathalamic | Corticothalamic |
| Full thalamocortical model | All 43 populations | Intracortical, intrathalamic, thalamocortical, and corticothalamic | None |

## 2. Locate the saved runs

The paths below are relative to `exp_results_hpc/batch_rxbkg_state1_mech1/`. Each run has 15 trials. The saved `cfg/cfg_<JOB>_seed_<SEED>.json` records the simulation settings. The matching `results/result_<JOB>_seed_<SEED>.json` contains the population firing rates in `rates`. Job IDs span `00000`–`00014`, and seeds span `1000`–`1014`.

| Configuration | `EXP_LABEL` | Duration | Rate window | Result directory |
| --- | --- | ---: | ---: | --- |
| Cortex | `ctx_ee_1` | 10 s | 7–10 s | `net_newsec_ee_fade_var_seed/`<br>`exp_ctx_ee_1_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5` |
| Thalamus, main figure | `thal` | 220 s | 200–220 s | `net_newsec_ctrl_var_seed/`<br>`exp_thal_nseed_15_t_200.0_220.0_wmult_0.25_ee_0.5` |
| Thalamus, supplementary figure | `thal_ee_1` | 10 s | 7–10 s | `net_newsec_ee_fade_var_seed/`<br>`exp_thal_ee_1_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5` |
| Full A1 | `a1_ee_full_ictrl_0` | 15 s | 10–15 s | `net_newsec_ctrl_var_seed/`<br>`exp_a1_ee_full_ictrl_0_nseed_15_t_10.0_15.0_wmult_0.25_ee_0.5` |

`exp_cfg.py` writes the rate summary from `post_run()` via `calc_rates_and_cvs()`. For each active population it divides the spike count in the rate window by the number of cells and by the window length in seconds.

## 3. Calculate errors and make the figures

1. Read the 15 rate summaries for the selected run. Keep the active population keys in `rates`.
2. Join each measured rate to `target_rate` by `pop_name` in the experiment's `target_state_1.csv`. For each population and seed, calculate **measured rate − target rate** in Hz.
3. Plot one box per population and condition from its 15 signed errors. Tables S5 and S6 report the mean and sample standard deviation across those same errors.

| Run | Analysis and selection | Manuscript output |
| --- | --- | --- |
| Cortex | [`exp_configs/batch_rxbkg_state1_mech1/net_newsec_ee_fade_var_seed/compare_rates.ipynb`](../../exp_configs/batch_rxbkg_state1_mech1/net_newsec_ee_fade_var_seed/compare_rates.ipynb). Select `full` in the grouped vertical `plot_rates()` with `center=True`. Plot PYR + NGF, PV + SOM, and VIP2 + VIP3 (32 populations). | Fig. 3C orange boxes. Table S5 `Original` includes all 36 populations. Fig. 3B shows the circuit setup. |
| Thalamus, main figure | [`exp_configs/batch_rxbkg_state1_mech1/net_newsec_ctrl_var_seed/compare_ctrl_res.ipynb`](../../exp_configs/batch_rxbkg_state1_mech1/net_newsec_ctrl_var_seed/compare_ctrl_res.ipynb). The `orig` entry loads the 220 s run. Plot `TC, HTC, TI, IRE, TCM, TIM, IREM` with `center=True`. | Fig. 5D orange boxes. Table S6 `Original` includes all seven populations. Fig. 5B shows the circuit setup. |
| Thalamus, supplementary figure | Select `Fully recurrent` in [`thalamus_fading_rates_per_seed.csv`](../paper_figure_data_oct19/data/tables/thalamus_fading_rates_per_seed.csv). The CSV contains the 7–10 s rates and targets for each seed and population. Plot the same seven populations as in Fig. 5D. | Fig. S1 red boxes. |
| Full A1 | Select `a1_no_fade_no_corr` in [`supplementary_a1_control_rates.csv`](../paper_figure_data_oct19/data/tables/supplementary_a1_control_rates.csv). The CSV contains per-seed rates and signed errors for all 43 populations. Plot PYR + NGF in A, PV + SOM in B, VIP2 + VIP3 in C, and the seven thalamic populations in D. | Fig. S2A–D blue boxes, labeled `No E–E fading, no correction` in the legend. |

### Select runs in the analysis notebooks

`exp_names_sub` maps each notebook label to a saved run directory. The load cell reads that run's result JSONs into `R_all` under the same label. Both notebooks default to `exp_results/`. To read the mounted archive, point the result path in the experiment definition cell at `exp_results_hpc/` before loading the JSONs.

| Panel and notebook | Run selection and plotting |
| --- | --- |
| **Fig. 3C** · `net_newsec_ee_fade_var_seed/compare_rates.ipynb` | In `exp_names_sub`, uncomment `surr` (all-surrogate cortex) and `full` (recurrent cortex, `ctx_ee_1`). The current selection loads full A1 runs. Rerun the JSON load cell, then use the first `plot_rates()` definition under “Plot rate distr. across seeds”. For each of the three population groups listed above, call it with `exp_labels=['surr', 'full']` and `center=True`. |
| **Fig. 5D** · `net_newsec_ctrl_var_seed/compare_ctrl_res.ipynb` | Run cells 0–5 (zero-based), ending at “Rate error boxplots”. `orig` (recurrent thalamus, 200–220 s window) is already active. The default plotting call includes all four conditions. To plot only the blue and orange series, pass `exp_labels=['surr', 'orig']` to `plot_rates(THAL_POPS, **par)`. |

### Local results and figure checks

| Run | Local replay inputs | Check against the November manuscript |
| --- | --- | --- |
| Cortex | [`ctx_full/`](../paper_figure_data_oct19/data/snapshots/ctx_full/) | All 36 means and sample SDs match the Table S5 `Original` column at its reported precision. |
| Thalamus, main figure | [`thal_orig/`](../paper_figure_data_oct19/data/snapshots/thal_orig/) | All seven means and sample SDs match the Table S6 `Original` column at its reported precision. |
| Thalamus, supplementary figure | [`thalamus_fading_rates_per_seed.csv`](../paper_figure_data_oct19/data/tables/thalamus_fading_rates_per_seed.csv), `Fully recurrent` rows. The seed-1000 config is in the mounted run directory. | TC and HTC mean errors of 14.29 and 10.51 Hz match the red markers in Fig. S1 within image precision. |
| Full A1 | [`a1_no_fade_no_corr/`](../paper_figure_data_oct19/data/snapshots/supplementary/a1_no_fade_no_corr/) | TC and VIP2 mean errors of 17.83 and 16.27 Hz match the blue markers in Fig. S2 within image precision. |

***The original Fig. S1 and S2 plotting calls and the final figure assembly and exports have yet to be traced.*** The text referring to Fig. S2 orange uses the correction-only condition. The no-intervention baseline in this document is the blue series, as labeled in the figure and caption.
