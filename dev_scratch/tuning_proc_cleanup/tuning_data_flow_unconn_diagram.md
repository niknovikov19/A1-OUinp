# Background tuning data flow

The numbered stages follow [Tuning data flow](tuning_data_flow_unconn.md). Blue capsules show **data**, green rectangles show **experiments**, lavender rectangles show **processing notebooks**, and pale amber capsules show **manuscript figures and tables**.

Within each run, the five-digit `<JOB>` pairs a config in `cfg` with a measurement in `results`. Each 20 × 20 scan uses IDs `00000`–`00399`. The fine scan can skip jobs with no valid population.

```mermaid
%%{init: {"theme": "dark", "layout": "elk", "elk": {"nodePlacementStrategy": "LINEAR_SEGMENTS"}, "flowchart": {"padding": 11, "nodeSpacing": 38, "rankSpacing": 30, "wrappingWidth": 680}, "themeVariables": {"fontSize": "15px", "lineColor": "#b9c8dc", "textColor": "#e7effb", "edgeLabelBackground": "#222936"}}}%%
flowchart TD
    subgraph scans["<b>batch_rxbkg_unconn_state1_mech1</b>"]
        coarse["<b>1. Coarse scan — 43 populations in 13 groups</b><br/><i>exp_configs/<b>batch_rxbkg_unconn_state1_mech1</b>/</i><br/><b>pops_inpsur_newsec_var_rxe_rxi</b><br/><i>exp_cfg.py</i> — set surrogate input rates from <i>target_state_1.csv</i><br/><i>batch_params.py</i> — vary rxe and rxi on a 20 × 20 grid"]
        coarseJobs(["<b>Coarse results — one directory per run</b><br/><i>exp_results/<b>batch_rxbkg_unconn_state1_mech1</b>/</i><br/><i><b>pops_inpsur_newsec_var_rxe_rxi</b>/</i><br/><b>2d_20x20_psp_0.5_xsec_soma_soma</b><br/>`exp_&lt;EXP_LABEL&gt;_&lt;SETTINGS&gt;` — 13 run directories"])
        labelExamples["<b>Examples of &lt;EXP_LABEL&gt;</b><br/>it2 — IT2<br/>it5 — IT5A and IT5B<br/>pv — PV populations"]:::note
        coarseCfg(["<b>Background input rates — 400 JSON per run</b><br/>`cfg/cfg_&lt;JOB&gt;_rxe_&lt;RXE&gt;_rxi_&lt;RXI&gt;.json`<br/>Set by <i>batch_params.py</i><br/>20 values per axis from 1 Hz to each run’s upper limit"])
        coarseRates(["<b>Firing rates over 3–5 s — 400 JSON per run</b><br/>`results/result_&lt;JOB&gt;_rxe_&lt;RXE&gt;_rxi_&lt;RXI&gt;.json`<br/>Computed from simulated spikes"])
        fit["<b>2. Fit fine-search regions</b><br/><i>exp_configs/<b>batch_rxbkg_unconn_state1_mech1</b>/proc_batch.ipynb</i><br/>Build a firing-rate map over rxe and rxi for each population.<br/>Fit a parallelogram to two firing-rate contours per population."]
        regions(["<b>Fitted region geometry — one JSON per coarse run</b><br/><i>regions_&lt;EXP_LABEL&gt;.json</i> in the run directory<br/>Per population: lower-right corner (rxe0, rxi0),<br/>width (drxe), height (drxi), and edge slope (rxi_rxe_slope)"])
        regionFolder(["<b>Fine-scan region directory — 13 JSON files</b><br/><i>exp_configs/batch_rxbkg_unconn_state1_mech1/</i><br/><i>pops_inpsur_newsec_var_drxe_rxi/regions</i><br/>Region geometry for all 43 populations"])
        tableS7(["<b>Table S7</b><br/>Search-region geometry by population"])
        coarseMap(["<b>Fig. 2B — IT5A</b><br/>Coarse map with fitted region"])
        fine["<b>3. Fine scan — 13 population groups</b><br/><i>exp_configs/<b>batch_rxbkg_unconn_state1_mech1</b>/</i><br/><b>pops_inpsur_newsec_var_drxe_rxi</b><br/><i>exp_cfg.py</i> — read `regions/regions_&lt;EXP_LABEL&gt;.json`<br/><i>batch_params.py</i> — place a 20 × 20 grid inside each region"]
        fineJobs(["<b>Fine results — one directory per run</b><br/><i>exp_results/<b>batch_rxbkg_unconn_state1_mech1</b>/</i><br/><i><b>pops_inpsur_newsec_var_drxe_rxi</b>/</i><br/><b>2d_20x20_psp_0.5_xsec_soma_soma</b><br/>`exp_&lt;EXP_LABEL&gt;_&lt;SETTINGS&gt;` — 13 run directories"])
        fineCfg(["<b>Grid indices — up to 400 JSON per run</b><br/>`cfg/cfg_&lt;JOB&gt;_drxe_&lt;M&gt;_rxi_&lt;J&gt;.json`<br/>M and J each range from 0 to 19"])
        fineRates(["<b>Firing rates over 7–12 s — up to 400 JSON per run</b><br/>`results/result_&lt;JOB&gt;_drxe_&lt;M&gt;_rxi_&lt;J&gt;.json`<br/>Computed from simulated spikes"])
        select["<b>4. Select background rates</b><br/><i>exp_configs/<b>batch_rxbkg_unconn_state1_mech1</b>/select_rx_points.ipynb</i><br/>Process 11 cortical group runs in one pass and 2 thalamic runs in another.<br/>For each population, build the rate map and select the target-contour midpoint."]
        selected(["<b>Rate-selection outputs — two folders at the same level as the 13 fine runs</b><br/><i>exp_results/batch_rxbkg_unconn_state1_mech1/</i><br/><i>pops_inpsur_newsec_var_drxe_rxi/</i><br/><b>2d_20x20_psp_0.5_xsec_soma_soma</b><br/><i><b>rxsel_ctx_sm_21</b>/rx_sel.csv</i> — 36 cortical rows<br/><i><b>rxsel_thal_sm_41</b>/rx_sel.csv</i> — 7 thalamic rows<br/>Both folders also contain <i>rx_sel_info.json</i> and `map_figs/&lt;POPULATION&gt;.png`"])

        coarse --> coarseJobs
        coarseJobs --> coarseCfg & coarseRates
        coarseJobs -.- labelExamples
        coarseCfg & coarseRates --> fit
        fit --> regions & coarseMap
        regions -->|Copy JSON by hand| regionFolder
        regionFolder --> fine & tableS7
        fine --> fineJobs
        fineJobs --> fineCfg & fineRates
        fineCfg & fineRates --> select
        select --> selected
    end

    combined(["<b>Combined background inputs</b><br/><i>exp_configs/<b>batch_rxbkg_state1_mech1</b>/<b>net_newsec_ee_fade_var_seed</b>/</i><br/><i>rx_bkg_mid_sm_ctx21_thal41.csv</i>"])
    tableS3(["<b>Table S3</b><br/>Selected background rates by population"])
    subgraph validation[" "]
        targets(["<b>Target rates</b><br/><i>target_state_1.csv</i> in the validation directory"])
        validate["<b>5. Validate all-surrogate cortex and thalamus</b><br/><i>exp_configs/<b>batch_rxbkg_state1_mech1</b>/</i><br/><b>net_newsec_ee_fade_var_seed</b><br/><i>exp_cfg.py</i> — set EXP_LABEL and active populations<br/><b>ctx_unconn</b> — 36 cortical populations<br/><b>thal_unconn</b> — 7 thalamic populations<br/><i>batch_params.py</i> — 15 seeds per run, 1000–1014"]
        trials(["<b>Firing rates over 7–10 s — 15 trials per run</b><br/><i>exp_results/<b>batch_rxbkg_state1_mech1</b>/<b>net_newsec_ee_fade_var_seed</b>/</i><br/>`exp_&lt;EXP_LABEL&gt;_nseed_15_t_7.0_10.0_wmult_0.25_ee_0.5`<br/>`results/result_&lt;JOB&gt;_seed_&lt;SEED&gt;.json`<br/>15 JSON per run — IDs 00000–00014, seeds 1000–1014"])
        compare["<b>Calculate signed errors for each population and trial</b><br/>Measured rate − target rate<br/><i>net_newsec_ee_fade_var_seed/compare_rates.ipynb</i> — cortex<br/><i>net_newsec_ctrl_var_seed/compare_ctrl_res.ipynb</i> — thalamus"]
        validationPlots(["<b>Blue boxplots</b><br/><b>Fig. 3C</b> — 32 cortical populations shown<br/><b>Fig. 5D</b> — 7 thalamic populations"])
        table(["<b>All-surr. — mean ± sample SD</b><br/><b>Table S5</b> — 36 cortical populations<br/><b>Table S6</b> — 7 thalamic populations"])

        targets --> validate
        validate --> trials --> compare --> validationPlots
        targets -->|Same target rates| compare
        compare --> table
    end

    selected -.->|Merge step untraced| combined
    combined --> validate & tableS3
    style scans fill:#19222e,stroke:#53657c,color:#edf3fc
    style validation fill:#19222e,stroke:#53657c,color:#edf3fc
    linkStyle default stroke:#b9c8dc,stroke-width:2.5px
    classDef note fill:#dbe0e7,stroke:#768294,stroke-width:1.5px,color:#182230
    classDef data fill:#e9f2fc,stroke:#496d94,stroke-width:2px,color:#182230
    classDef experiment fill:#d4ecd6,stroke:#367758,stroke-width:2px,color:#182230
    classDef processing fill:#f1ebf8,stroke:#795395,stroke-width:2px,color:#182230
    classDef manuscript fill:#fff0d4,stroke:#a47939,stroke-width:2px,color:#30261a
    class coarseJobs,coarseCfg,coarseRates,regions,regionFolder,fineJobs,fineCfg,fineRates,selected,combined,targets,trials data
    class coarseMap,tableS7,tableS3,validationPlots,table manuscript
    class coarse,fine,validate experiment
    class fit,select,compare processing
```

Both scans read surrogate input rates from `target_state_1.csv` in their experiment directories. The scan settings determine the background rates `rxe` and `rxi`. The selector reads the copied region JSONs, targets, and weights from the fine-scan directory. In validation, each analysis notebook reads `target_state_1.csv` from its own directory.

## File locations

The diagram uses the paths read by the notebooks. The run directory templates below are relative to `2d_20x20_psp_0.5_xsec_soma_soma`. `<EXP_LABEL>` identifies the population group for the run. `<SETTINGS>` is the suffix encoding that run’s scan settings. `<E>` and `<I>` are the upper rate limits in kHz for the coarse run. The saved-run lists give the exact labels and limits.

| Scan | Run directory template |
| --- | --- |
| Coarse | `exp_<EXP_LABEL>_wx_psp_0.5_sz_20_20_rxmax_<E>_<I>_rxmin_1_1_t_3.0_5.0_wmult_0.25_ee_0.5_lensec_0_xsec_soma_soma` |
| Fine | `exp_<EXP_LABEL>_sz_20_20_t_7.0_12.0_wx_psp_0.5_wmult_0.25_ee_0.5_lsec_0_xsec_soma_soma` |

| Stage | Files and directories |
| --- | --- |
| 1. Coarse scan | Experiment files in [`exp_configs/batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_rxe_rxi/`](../../exp_configs/batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_rxe_rxi/). Job JSONs in each [saved coarse run](tuning_data_flow_unconn.md#coarse-scan-run-directories). |
| 2. Region fitting | [`exp_configs/batch_rxbkg_unconn_state1_mech1/proc_batch.ipynb`](../../exp_configs/batch_rxbkg_unconn_state1_mech1/proc_batch.ipynb) writes `regions_<EXP_LABEL>.json` alongside each coarse run's `cfg/` and `results/`. Thalamic fits also use `target_state_1.csv` from the coarse config directory. |
| 3. Fine scan | Experiment files and the copied `regions/` directory in [`exp_configs/batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_drxe_rxi/`](../../exp_configs/batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_drxe_rxi/). Job JSONs in each [saved fine run](tuning_data_flow_unconn.md#fine-scan-run-directories). |
| 4. Rate selection | [`exp_configs/batch_rxbkg_unconn_state1_mech1/select_rx_points.ipynb`](../../exp_configs/batch_rxbkg_unconn_state1_mech1/select_rx_points.ipynb) also reads `target_state_1.csv` and `wx_target_psp_0.5_soma_mech1_vrest_pyr_-70.json` from the fine-scan config directory. It writes [the two selection directories](tuning_data_flow_unconn.md#tables-and-model-handoff) alongside the fine runs, with `rx_sel.csv`, `rx_sel_info.json`, and `map_figs/` in each. |
| 5. All-surrogate validation | Both runs use [`exp_configs/batch_rxbkg_state1_mech1/net_newsec_ee_fade_var_seed/`](../../exp_configs/batch_rxbkg_state1_mech1/net_newsec_ee_fade_var_seed/). In the validation run path, `<EXP_LABEL>` is `ctx_unconn` for cortex or `thal_unconn` for thalamus. The [figure data map](../paper_figure_data_oct19/figure_data_map.md#exact-experiment-folders) gives both saved run paths. |
| Validation plots | Cortex uses [`net_newsec_ee_fade_var_seed/compare_rates.ipynb`](../../exp_configs/batch_rxbkg_state1_mech1/net_newsec_ee_fade_var_seed/compare_rates.ipynb). Thalamus uses [`net_newsec_ctrl_var_seed/compare_ctrl_res.ipynb`](../../exp_configs/batch_rxbkg_state1_mech1/net_newsec_ctrl_var_seed/compare_ctrl_res.ipynb). Both paths are relative to `exp_configs/batch_rxbkg_state1_mech1`. |

The manuscript's Fig. 2C uses a different contour and marker from the archived selector output. Fig. 2E matches a separate cortical validation run with a 6–10 s rate window. [Fig. 2C comparison](tuning_data_flow_unconn.md#fig-2c--it5a-rate-map) · [Fig. 2D–E validation](tuning_data_flow_unconn.md#fig-2de--validation-with-fixed-background-rates)
