# A1 tuning pipeline cleanup

## Goal

Isolate and clean up the tuning pipeline used in `doc/paper/Bkg_paper_Nov13_1.docx` for the eLife submission. The A1 model itself has already been cleaned up in a separate repository.

## Initial scope

- Identify the main tuning steps and algorithms described in the manuscript and trace them to the code used for the paper.
- Pull those steps into a clean pipeline with documentation and small runnable examples for individual tuning steps. Include the minimal precomputed data needed to run the examples.
- Focus this first pass on the main steps and algorithms. Keep open questions, findings, and decisions in this file as the work progresses.
- Include only the code that implements the tuning procedure described in the paper. Simulation management and results organization are outside scope.
- Full simulations require HPC. Reviewers should be able to explore individual tuning steps locally using precomputed data.
- Isolate and document paper-specific simulation components, including the surrogate network builder, fader, and rate controller. Runnable examples for those components can come later.

## Plan

Trace the pipeline first. Review the trace and settle the open decisions before extracting code.

1. Map the tuning steps in the manuscript to the code, experiment configurations, and data used in the paper. Use `dev_scratch/paper_figure_data_oct19/` to trace results to experiment configurations.
2. Extract and document the core tuning algorithms and paper-specific simulation components. Define the inputs and outputs for each tuning step and identify its dependencies on the separate A1 model.
3. Prepare small examples reviewers can run locally using precomputed data. Document how to run them and interpret the outputs.
4. Verify the examples and check that the documented procedure matches the manuscript and the experiments used for the paper.

## Pipeline trace

- See the [working pipeline trace](pipeline_trace.md) for the sequence, data flow, and evidence to verify on the HPC mount.
- Document the sequence of tuning steps and the data passed between them. Include a Mermaid flowchart that shows the main paths and branches.
- For each experiment, record the scripts and configurations that define the run, the inputs and outputs, where the results are stored, and their file formats.
- Identify the scripts that collect or aggregate the results and show how the resulting data feeds later tuning steps, analyses, or paper figures.
- Trace simulation management and results handling where needed to explain the data flow. Keep those tools outside the code extraction scope.
- Use the read-only mount at `exp_results_hpc/` to verify output paths and formats where local results are missing. Follow known experiment paths and read only the files needed for each check. Avoid recursive listings, broad searches, and bulk reads on the mount.

## Findings

- `dev_scratch/paper_figure_data_oct19/` links results reported in the paper to their experiment configurations. Use it to trace paper results back to the runs that produced them.

### Fig. 2C cross-check

| Source | IT5A `rxe`, `rxi` (Hz) |
| --- | --- |
| `rxsel_ctx_sm_21/rx_sel_info.json` | 8705.23, 2081.26 before rounding |
| `rxsel_ctx_sm_21/rx_sel.csv`, local and HPC | 8705, 2081 |
| Table S3 and all 18 experiment copies of `rx_bkg_mid_sm_ctx21_thal41.csv` | 8705, 2081 |
| Four older `rx_bkg_mid_sm_21.csv` files containing IT5A | 8705, 2081 |
| [Saved configs](../paper_figure_data_oct19/data/snapshots/) for `ctx_surr`, `ctx_full`, `ctx_ee_surr`, `ctx_ee_fade`, `a1_errors`, and `a1_example` | 8705, 2081 in `simConfig.bkg_spike_inputs.IT5A` |

- **Population check** The manuscript panel spans about −6.1 to 0 kHz in horizontal offset and 0 to 5.0 kHz in inhibitory rate. Measured horizontal positions of the four missing-data steps are approximately −5.28, −3.99, −3.05, and −1.77 kHz. The IT5A geometry and 20 × 20 grid predict −5.30, −4.01, −3.05, and −1.77 kHz. IT5B has a 6.73 kHz width, and IT6 and SOM4 have different mask boundaries.
- **Notebook replay** The original selector reproduces the archived 5 Hz contour midpoint at `(δe, rxi) = (−2.572, 2.081)` kHz. The manuscript dot is at about `(−3.620, 2.279)` kHz, where the smoothed selection map gives 1.74 Hz.
- **Figure reconstruction** The manuscript colorbar gives about 2 Hz along the plotted line. The same IT5A grid with the notebook's box filter, `sm_win = 71`, and a 2 Hz contour reproduces the raster contour and marker to about one pixel. See the [replay and comparison](fig2c_replay/README.md). ***The original Fig. 2C export has yet to be traced.***

## Analysis dependency

- `sim_data_analyzer` is available in the sibling repository `../sim_data_analyzer`. The Fig. 2C replay uses it to collect the saved fine-run metrics.
