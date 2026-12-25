# Connected circuit validation data flow

The diagram follows the [connected circuit validation trace](tuning_data_flow_conn.md). Blue capsules show **data**, green rectangles show **experiments**, lavender rectangles show **processing**, and amber capsules show **manuscript figures and tables**.

```mermaid
%%{init: {"theme": "dark", "layout": "elk", "elk": {"nodePlacementStrategy": "LINEAR_SEGMENTS"}, "flowchart": {"padding": 12, "nodeSpacing": 30, "rankSpacing": 35, "wrappingWidth": 620}, "themeVariables": {"fontSize": "15px", "lineColor": "#b9c8dc", "textColor": "#e7effb", "edgeLabelBackground": "#222936"}}}%%
flowchart TD
    inputs(["<b>Fixed background inputs and target rates</b><br/><i>exp_configs/<b>batch_rxbkg_state1_mech1</b>/&lt;BATCH&gt;/</i><br/>&lt;BATCH&gt; is the experiment directory:<br/><b>net_newsec_ee_fade_var_seed</b> or <b>net_newsec_ctrl_var_seed</b><br/><i>rx_bkg_mid_sm_ctx21_thal41.csv</i> — selected input rates, weights, sections<br/><i>target_state_1.csv</i> — surrogate source rates and error reference"])

    ctx["<b>Connected cortical subcircuit</b><br/><b>net_newsec_ee_fade_var_seed</b><br/><i>exp_cfg.py</i> — <b>ctx_ee_1</b><br/>36 active populations<br/>Recurrent cortex, surrogate thalamic inputs"]
    thalMain["<b>Connected thalamus — 220 s validation</b><br/><b>net_newsec_ctrl_var_seed</b><br/><i>exp_cfg.py</i> — <b>thal</b><br/>7 active populations, surrogate cortical inputs<br/>Main comparison with all-surrogate thalamus"]
    thalShort["<b>Connected thalamus — 10 s baseline</b><br/><b>net_newsec_ee_fade_var_seed</b><br/><i>exp_cfg.py</i> — <b>thal_ee_1</b><br/>Same circuit as the 220 s run<br/>Baseline for the supplementary comparison"]
    a1["<b>Full thalamocortical model</b><br/><b>net_newsec_ctrl_var_seed</b><br/><i>exp_cfg.py</i> — <b>a1_ee_full_ictrl_0</b><br/>43 active populations<br/>All pathways recurrent from the start"]

    ctxRates(["<b>Cortical firing rates — 7–10 s</b><br/>15 seeds · one result JSON per seed<br/>36 population rates in each file"])
    thalMainRates(["<b>Thalamic firing rates — 200–220 s</b><br/>15 seeds · one result JSON per seed<br/>7 population rates in each file"])
    thalShortRates(["<b>Thalamic firing rates — 7–10 s</b><br/>15 seeds · one result JSON per seed<br/>7 population rates in each file"])
    a1Rates(["<b>Full A1 firing rates — 10–15 s</b><br/>15 seeds · one result JSON per seed<br/>43 population rates in each file"])

    ctxPlot["<b>Compare cortical rates to targets</b><br/><i>net_newsec_ee_fade_var_seed/</i><br/><i><b>compare_rates.ipynb</b></i><br/><b>full</b> · grouped plot_rates()"]
    thalMainPlot["<b>Compare thalamic rates to targets</b><br/><i>net_newsec_ctrl_var_seed/</i><br/><i><b>compare_ctrl_res.ipynb</b></i><br/><b>orig</b> · grouped plot_rates()"]
    thalCSV(["<b>Short thalamic baseline — rates and targets</b><br/><i>thalamus_fading_rates_per_seed.csv</i><br/>Shared CSV for the Fig. S1 comparison<br/>Use <b>Fully recurrent</b> rows (no fading)"])
    a1CSV(["<b>Per-seed rates and signed errors</b><br/><i>supplementary_a1_control_rates.csv</i><br/><b>a1_no_fade_no_corr</b> rows · 43 populations"])

    ctxPaper(["<b>Fig. 3C</b> · orange boxes for 32 populations<br/><b>Table S5</b> · Original, all 36 populations"])
    thalMainPaper(["<b>Fig. 5D</b> · orange boxes for 7 populations<br/><b>Table S6</b> · Original, all 7 populations"])
    thalShortPaper(["<b>Fig. S1</b> · red boxes<br/>Fully recurrent thalamus"])
    a1Paper(["<b>Fig. S2A–D</b> · blue boxes<br/>No E–E fading, no correction"])

    inputs --> ctx & thalMain & thalShort & a1
    ctx --> ctxRates --> ctxPlot --> ctxPaper
    thalMain --> thalMainRates --> thalMainPlot --> thalMainPaper
    thalShort --> thalShortRates -.-> thalCSV -.-> thalShortPaper
    a1 --> a1Rates -.-> a1CSV -.-> a1Paper

    linkStyle default stroke:#b9c8dc,stroke-width:2.5px
    classDef data fill:#e9f2fc,stroke:#496d94,stroke-width:2px,color:#182230
    classDef experiment fill:#d4ecd6,stroke:#367758,stroke-width:2px,color:#182230
    classDef processing fill:#f1ebf8,stroke:#795395,stroke-width:2px,color:#182230
    classDef manuscript fill:#fff0d4,stroke:#a47939,stroke-width:2px,color:#30261a
    class inputs,ctxRates,thalMainRates,thalShortRates,a1Rates,thalCSV,a1CSV data
    class ctx,thalMain,thalShort,a1 experiment
    class ctxPlot,thalMainPlot processing
    class ctxPaper,thalMainPaper,thalShortPaper,a1Paper manuscript
```

## Paths and file names

- **Experiment and notebook paths** start at `exp_configs/batch_rxbkg_state1_mech1/`. In the diagram, `<BATCH>` is `net_newsec_ee_fade_var_seed` or `net_newsec_ctrl_var_seed`. Each batch’s `batch_params.py` defines the 15 seeds.
- **Saved runs** start at `exp_results_hpc/batch_rxbkg_state1_mech1/<BATCH>/`. Each folder follows `exp_<EXP_LABEL>_nseed_15_t_<START>_<END>_wmult_0.25_ee_0.5`, with the rate window in seconds. Read [the exact run directories](tuning_data_flow_conn.md#2-locate-the-saved-runs).
- **Trial files** are `results/result_<JOB>_seed_<SEED>.json` for measured firing rates and `cfg/cfg_<JOB>_seed_<SEED>.json` for saved settings. Job IDs span `00000`–`00014`, and seeds span `1000`–`1014`.
- **Local CSVs** are in [`dev_scratch/paper_figure_data_oct19/data/tables/`](../paper_figure_data_oct19/data/tables/). They provide replay data for the supplementary series. Dashed arrows show the equivalent data and figure series. ***The original Fig. S1 and S2 plotting calls and exports have yet to be traced.***

The boxplots use one signed error per population and seed, calculated as measured firing rate minus target rate. Tables S5 and S6 give the mean and sample standard deviation of those errors.
