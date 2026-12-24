# A1 baseline tuning pipeline

[Nov 13 manuscript](../../doc/paper/Bkg_paper_Nov13_1.docx) · [Figure data map](../paper_figure_data_oct19/figure_data_map.md) · [Supplementary runs](../paper_figure_data_oct19/supplementary_simulations.md)

**Rectangles** are actions. Rounded rectangles and parallelograms are files, data, model settings, or figures. Paths are relative to the repo. **Config** starts at `exp_configs/`. **HPC** starts at `exp_results_hpc/`.

## 1. Search for background rates

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "nodeSpacing": 26, "rankSpacing": 34, "wrappingWidth": 320}}}%%
flowchart TD
    inputs("<b>Fixed inputs</b><br/>A1 model · resting currents<br/><i>target_state_1.csv</i><br/>Somatic weights for 0.5 mV PSPs")
    inputs --> build["<b>Configure decoupling</b><br/><i>exp_cfg.py</i> in both scans<br/>POPS_USED · conns_frozen = 'all'"]
    build --> surrogate("<b>Decoupled circuit</b><br/>Active cells from POPS_USED<br/>Poisson surrogates at target rates")
    surrogate --> coarse["<b>Run coarse scan</b><br/><i>batch_params.py</i><br/>20 × 20 · rxe × rxi<br/>3–5 s rate window"]
    coarse --> coarseFiles("<b>Coarse results · HPC</b><br/><i>cfg/cfg_*.json</i><br/><i>results/result_*.json</i> · rates, CVs")
    coarseFiles --> fit["<b>Fit fine search regions</b><br/><i>proc_batch.ipynb</i> · cells 29–38<br/>Join by job ID · extract contours"]
    fit --> regions("<b>Fine search regions</b><br/><i>regions/regions_&lt;group&gt;.json</i><br/>Corner · width · height · slope")
    regions --> fine["<b>Run fine scan</b><br/><i>batch_params.py</i><br/>20 × 20 · drxe_num × rxi_num<br/>7–12 s rate window"]
    surrogate --> fine
    fine --> fineFiles("<b>Fine results · HPC</b><br/><i>cfg/cfg_*.json</i><br/><i>results/result_*.json</i> · rates, CVs")
    fineFiles --> select["<b>Select background rates</b><br/><i>select_rx_points.ipynb</i><br/>Interpolate 200 × 200 · smooth<br/>Target contour midpoint"]
    regions --> select
    select --> selected("<b>Selected rate pairs</b><br/><i>rxsel_ctx_sm_21/rx_sel.csv</i><br/><i>rxsel_thal_sm_41/rx_sel.csv</i>")
    selected --> merge["<b>Merge rate tables</b><br/>43 populations · script to confirm"]
    merge --> bg("<b>Combined background rates</b><br/><i>rx_bkg_mid_sm_ctx21_thal41.csv</i>")
    fit --> map("<b>Coarse rate map</b><br/>IT5A · Fig. 2B")
    select --> detail("<b>Fine rate map</b><br/><i>map_figs/&lt;pop&gt;.png</i><br/>IT5A · Fig. 2C")

    classDef data fill:#fff,stroke:#4f6f89,stroke-width:1.5px,color:#1f2937
    classDef action fill:#fff,stroke:#80634c,stroke-width:1.5px,color:#1f2937
    class inputs,surrogate,coarseFiles,regions,fineFiles,selected,bg,map,detail data
    class build,coarse,fit,fine,select,merge action
```

| Script | Settings |
| --- | --- |
| *`exp_cfg.py`* in both scans | `POPS_USED` → `pops_active`, `conns_frozen = 'all'`, `fpath_frozen_rates` → *`target_state_1.csv`*. `XE_SEC = XI_SEC = 'soma'`. |
| *`run_exp.py`* | Shared runner. Passes these settings to `SubnetParamBuilder2` for each job. |
| Coarse *`batch_params.py`* | `N_RXE = N_RXI = 20`. Both axes start at 1 Hz. The IT5 run uses maxima of 25,000 Hz (`rxe`) and 5,000 Hz (`rxi`). |
| Fine *`batch_params.py`* | `N_DRXE = N_RXI = 20`. Maps grid indices to rates using `rxe0`, `rxi0`, `drxe`, `drxi`, `rxi_rxe_slope`. Excludes populations with negative background rates at that point. |
| *`select_rx_points.ipynb`* | Cells 5–9 and 14–16. Gaussian σ is 6 grid cells for cortex and about 11.7 for thalamus. Selected rates are rounded to integer Hz. |

| Files | Repo-relative location |
| --- | --- |
| Configs and notebooks | *`exp_configs/batch_rxbkg_unconn_state1_mech1/`* → *`pops_inpsur_newsec_var_rxe_rxi/`* and *`pops_inpsur_newsec_var_drxe_rxi/`*. |
| Fixed weight and current files | *`wx_target_psp_0.5_soma_mech1_vrest_pyr_-70.json`* and *`ibkg_mech1_verest_-70_thal_spkthr.json`* in both scan folders. |
| Coarse IT5A job JSONs | *`exp_results_hpc/batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_rxe_rxi/2d_20x20_psp_0.5_xsec_soma_soma/`* → *`exp_it5_wx_psp_0.5_sz_20_20_rxmax_25.0_5.0_rxmin_1_1_t_3.0_5.0_wmult_0.25_ee_0.5_lensec_0_xsec_soma_soma/{cfg,results}/`* |
| Fine IT5A job JSONs | *`exp_results_hpc/batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_drxe_rxi/2d_20x20_psp_0.5_xsec_soma_soma/`* → *`exp_it5_sz_20_20_t_7.0_12.0_wx_psp_0.5_wmult_0.25_ee_0.5_lsec_0_xsec_soma_soma/{cfg,results}/`* |
| Local selector outputs | *`exp_results/batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_drxe_rxi/2d_20x20_psp_0.5_xsec_soma_soma/`* → *`rxsel_ctx_sm_21/`*, *`rxsel_thal_sm_41/`*. The notebook exports *`rx_sel_info.json`* and *`map_figs/`* alongside each CSV. |
| Combined background CSV | *`exp_configs/batch_rxbkg_state1_mech1/net_newsec_var_seed/rx_bkg_mid_sm_ctx21_thal41.csv`*. All 43 rows match the local selections on `rxe`, `rxi`, `wxe`, `wxi`, `xe_sec`, `xi_sec`. |

## 2. Compare subcircuits and learn thalamic corrections

```mermaid
flowchart TD
    bg[/"Config · <b>rx_bkg_mid_sm_ctx21_thal41.csv</b>"/]
    bg --> cmp["Decoupled validation · cortex and thalamus comparisons<br/><b>net_newsec_ee_fade_var_seed/</b><br/><b>exp_cfg.py</b> + <b>batch_params.py</b> + <b>conn_fader.py</b>"]
    cmp --> comparisons[/"HPC · <b>net_newsec_ee_fade_var_seed/exp_*/</b><br/><b>results/result_*.json</b> · 15 seeds · 7–10 s"/]
    comparisons --> errors["Subtract target rates<br/><b>compare_rates.ipynb</b> · cortex<br/><b>compare_ctrl_res.ipynb</b> · thalamic surrogate series"]
    errors --> figs[/"Figs. 3–5 · rate errors"/]
    comparisons --> extra[/"Fig. 2D–E · IT5A validation<br/>Fig. S1 · thalamic freeze and fade"/]
    bg --> control["Run uncorrected and feedback conditions · 220 s<br/><b>net_newsec_ctrl_var_seed/exp_cfg.py</b> + <b>batch_params.py</b><br/><b>rate_ctrl.py</b> + <b>mod/RateController2.mod</b>"]
    control --> traces[/"HPC · <b>net_newsec_ctrl_var_seed/exp_thal_*/</b><br/><b>ctrl/ctrl_*.pkl</b> · zvec<br/><b>results/result_*.json</b> · 200–220 s"/]
    traces --> export["Final zvec × mu_gain · median over 15 seeds<br/><b>compare_ctrl_res.ipynb</b>"]
    export --> corrections[/"Config · <b>ibkg_ctrl_1.json</b>"/]
    corrections --> validate["Test fixed median currents<br/><b>net_newsec_ctrl_var_seed/exp_cfg.py</b> + <b>batch_params.py</b>"]
    validate --> medFiles[/"HPC · <b>exp_thal_nseed_15_t_200.0_220.0_ictrl_*/results/</b><br/><b>result_*.json</b>"/]
    medFiles --> thalPlots["Compare rates and corrections<br/><b>compare_ctrl_res.ipynb</b>"]
    traces --> thalPlots
    corrections --> thalPlots
    thalPlots --> thalFig[/"Fig. 5D–E · Tables S4, S6"/]
    traces --> ctrlFig[/"Figs. S5–S6 · controller traces"/]

    classDef data fill:#e0f2fe,stroke:#0369a1,color:#0f172a
    classDef action fill:#fef3c7,stroke:#92400e,color:#0f172a
    class bg,comparisons,figs,extra,traces,corrections,medFiles,thalFig,ctrlFig data
    class cmp,errors,control,export,validate,thalPlots action
```

## 3. Evaluate full A1

```mermaid
flowchart TD
    inputs[/"Config · <b>rx_bkg_mid_sm_ctx21_thal41.csv</b><br/><b>ibkg_ctrl_1.json</b>"/]
    inputs --> run["Apply fixed currents · fade cortical E–E at 8–10 s<br/><b>net_newsec_var_seed/exp_cfg.py</b> + <b>batch_params.py</b><br/><b>conn_fader.py</b>"]
    run --> rates[/"HPC · <b>exp_a1_ee_fade_nseed_15_t_15.0_20.0_ictrl_*/</b><br/><b>results/result_*.json</b>"/]
    run --> spikes[/"HPC · <b>exp_a1_ee_fade_nseed_3_t_15.0_20.0_ictrl_*/</b><br/><b>pkl/data_00000_seed_1000.pkl</b>"/]
    rates --> plot["Rate errors · raster · 5 ms bins, Gaussian σ = 5 ms<br/><b>net_newsec_ee_fade_var_seed/compare_rates.ipynb</b>"]
    spikes --> plot
    plot --> figs[/"Fig. 6A–C"/]
    spikes --> dynamics["Plot population rate traces<br/>Plotting script to confirm"]
    dynamics --> supp[/"Figs. S3–S4"/]
    inputs --> variants["Compare fading × corrections<br/><b>net_newsec_ctrl_var_seed/exp_cfg.py</b> + <b>batch_params.py</b>"]
    variants --> variantRates[/"HPC · <b>net_newsec_ctrl_var_seed/exp_a1_*_t_10.0_15.0_*/</b><br/><b>results/result_*.json</b>"/]
    variantRates --> figS2[/"Fig. S2 · rate errors"/]

    classDef data fill:#e0f2fe,stroke:#0369a1,color:#0f172a
    classDef action fill:#fef3c7,stroke:#92400e,color:#0f172a
    class inputs,rates,spikes,figs,supp,variantRates,figS2 data
    class run,plot,dynamics,variants action
```

| Files | Repo-relative location |
| --- | --- |
| Experiment configs and plotting notebooks | **`exp_configs/batch_rxbkg_state1_mech1/`** → `net_newsec_ee_fade_var_seed/`, `net_newsec_ctrl_var_seed/`, `net_newsec_var_seed/` |
| Subcircuit and full A1 results | **`exp_results_hpc/batch_rxbkg_state1_mech1/`** → same family directories. The [figure data map](../paper_figure_data_oct19/figure_data_map.md) lists exact run names and job files. |
| Cached thalamic comparisons | **`dev_scratch/thal_frz/analysis/collected/`**. See the [supplementary run inventory](../paper_figure_data_oct19/supplementary_simulations.md) for Fig. S1 and the Fig. S2 cohorts. |

## Open provenance checks

- IT5A rate and CV fields were checked in the HPC summaries `result_00000_rxe_1_rxi_1.json` and `result_00014_drxe_14_rxi_0.json`. Still to check: saved job configs, the exact cortical region fit, and Fig. 2D–E inputs. The manuscript's coarse-scan subsection says 3–5 s. Its Methods summary shows `35 s`.
- Find the original CSV merge step, the exact Fig. S1 and S5–S6 plotting sources, and the historical `subnet_tuner` revision.
- Upstream calibration references are in [doc/tuning.md](../../doc/tuning.md). Historical exports still need tracing if included in the package.
