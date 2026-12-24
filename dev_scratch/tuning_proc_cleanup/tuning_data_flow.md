# Tuning data flow

- **Experiment definition** `exp_configs/<group>/<experiment>/`
- **Saved runs** `exp_results_hpc/<group>/<experiment>/<run>/`

## 1. Coarse scan

**Output** A firing-rate map over excitatory and inhibitory background input rates for each active population. The map defines the search region for the fine scan.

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

`exp_configs/batch_rxbkg_unconn_state1_mech1/proc_batch.ipynb` joins `cfg/` and `results/` by job ID from the filenames and builds the coarse firing-rate maps.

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
