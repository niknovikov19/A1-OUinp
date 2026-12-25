"""Replay the IT5A fine-scan selection and compare it with manuscript Fig. 2C."""

import argparse
import ast
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import re
import sys
from zipfile import ZipFile

import matplotlib
import numpy as np
import pandas as pd
from PIL import Image


matplotlib.use('Agg')
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DATA = HERE / 'data'
CONFIG_GROUP = ROOT / 'exp_configs/batch_rxbkg_unconn_state1_mech1'
NOTEBOOK = CONFIG_GROUP / 'select_rx_points.ipynb'
FINE_DIR = (
    Path('batch_rxbkg_unconn_state1_mech1/pops_inpsur_newsec_var_drxe_rxi')
    / '2d_20x20_psp_0.5_xsec_soma_soma'
)
RUN_NAME = 'exp_it5_sz_20_20_t_7.0_12.0_wx_psp_0.5_wmult_0.25_ee_0.5_lsec_0_xsec_soma_soma'
MODEL_CSV = ROOT / 'exp_configs/batch_rxbkg_state1_mech1/net_newsec_var_seed/rx_bkg_mid_sm_ctx21_thal41.csv'
POP = 'IT5A'
GRID_DIMS = ('drxe_pos', 'rxi_pos')
VARS = {'rate': 'rates', 'cv': 'cvs', 'vavg': 'v_thresh_avg'}
PANEL_BOX = (876, 63, 1167, 353)
RED_DOT_BOX = (986, 212, 1002, 229)
CONTOUR_ROWS = (70, 181, 200, 211, 236, 264, 280, 304, 319, 337)
COLORBAR_BOX = (1188, 94, 1189, 322)


def read_json(path):
    """Read a UTF-8 JSON file. """
    return json.loads(path.read_text(encoding='utf-8'))


def notebook_functions():
    """Load the original notebook functions without running its batch cells. """
    sys.path.insert(0, str(ROOT))
    nb = read_json(NOTEBOOK)
    imports = [
        node for node in ast.parse(''.join(nb['cells'][0]['source'])).body
        if isinstance(node, (ast.Import, ast.ImportFrom))
    ]
    ns = {'dirpath_cfg': CONFIG_GROUP / FINE_DIR.parent.name}
    exec(compile(ast.Module(body=imports, type_ignores=[]), str(NOTEBOOK), 'exec'), ns)
    for cell in nb['cells']:
        if cell['cell_type'] != 'code':
            continue
        functions = [
            node for node in ast.parse(''.join(cell['source'])).body
            if isinstance(node, ast.FunctionDef)
        ]
        exec(compile(ast.Module(body=functions, type_ignores=[]), str(NOTEBOOK), 'exec'), ns)
    return ns


def extract_manuscript_panel(manuscript):
    """Save the plot area and a strip of its colorbar at native resolution. """
    with ZipFile(manuscript) as doc:
        figure = doc.read('word/media/image2.png')
    with Image.open(BytesIO(figure)) as image:
        if image.size != (1260, 774):
            raise ValueError('The figure dimensions changed. Check the panel pixel calibration')
        image.crop(PANEL_BOX).convert('RGB').save(DATA / 'manuscript_panel.png')
        image.crop(COLORBAR_BOX).convert('RGB').save(DATA / 'manuscript_colorbar.png')


def refresh_data(results_root, manuscript):
    """Save the IT5A summary inputs from the mounted run and manuscript. """
    sys.path.insert(0, str(ROOT.parent))
    from sim_data_analyzer.batch_xr import load_job_json

    archive = results_root.absolute() / FINE_DIR
    if os.name == 'nt':
        archive = Path('\\\\?\\' + str(archive))
    run = archive / RUN_NAME

    # Join by the exact job suffix and use indices already written into the filenames
    cfg_suffixes = {p.stem.removeprefix('cfg_') for p in (run / 'cfg').glob('cfg_*.json')}
    result_suffixes = {p.stem.removeprefix('result_') for p in (run / 'results').glob('result_*.json')}
    if not cfg_suffixes or cfg_suffixes != result_suffixes:
        raise ValueError('The fine-run cfg and result filenames do not match')

    rows = []
    for suffix in sorted(cfg_suffixes):
        match = re.fullmatch(r'(\d{5})_drxe_(\d+)_rxi_(\d+)', suffix)
        job_id, i, j = map(int, match.groups())
        if not (0 <= i < 20 and 0 <= j < 20 and job_id == 20 * j + i):
            raise ValueError(f'Unexpected grid position in {suffix}')
        if job_id in (167, 168, 187, 188, 399):
            cfg = read_json(run / 'cfg' / f'cfg_{suffix}.json')['simConfig']
            if (cfg['drxe_num'], cfg['rxi_num']) != (i, j):
                raise ValueError(f'Config indices disagree with filename {suffix}')
        result = load_job_json({'job_id': job_id}, run / 'results', f'result_{suffix}.json')
        if result['t_limits_r'] != [7, 12]:
            raise ValueError(f'Unexpected firing-rate window in {suffix}')
        rows.append([job_id, i, j, *(result[field].get(POP) for field in VARS.values())])

    # Save the compact replay inputs and the archived selection used for comparison
    selection = read_json(archive / 'rxsel_ctx_sm_21/rx_sel_info.json')[POP]
    DATA.mkdir(exist_ok=True)
    pd.DataFrame(rows, columns=['job_id', *GRID_DIMS, *VARS]).to_csv(DATA / 'it5a_grid.csv', index=False)
    (DATA / 'archived_selection.json').write_text(
        json.dumps(selection, indent=2) + '\n', encoding='utf-8',
    )
    extract_manuscript_panel(manuscript)


def panel_coords(px, py):
    """Convert native Fig. 2 pixel coordinates to map coordinates in Hz. """
    return (px - 1165.5) * 6000 / (1165.5 - 880.5), (352.3 - py) * 4000 / (352.3 - 119.7)


def locate_manuscript_dot(panel):
    """Locate the center of the red marker inside its pixel window. """
    x0, y0, x1, y1 = RED_DOT_BOX
    px0, py0 = PANEL_BOX[:2]
    roi = panel[y0 - py0:y1 - py0, x0 - px0:x1 - px0]
    red = (roi[:, :, 0] > 200) & (roi[:, :, 1] < 50) & (roi[:, :, 2] < 50)
    y, x = np.nonzero(red)
    if not x.size:
        raise ValueError('Red marker not found in the manuscript crop')
    return panel_coords(x0 + x.mean(), y0 + y.mean())


def sample_manuscript_contour(panel):
    """Digitize clean rows of the black curve and estimate their heatmap values. """
    with Image.open(DATA / 'manuscript_colorbar.png') as image:
        colors = np.asarray(image, dtype=float)[:, 0, :]
    px0, py0 = PANEL_BOX[:2]
    rows = np.asarray(CONTOUR_ROWS) - py0
    x_start, x_end = 970 - px0, 1050 - px0
    centers, rates = [], []
    for row in rows:
        dark = np.flatnonzero(panel[row, x_start:x_end].max(axis=1) < 50)
        center = x_start + dark.mean()
        flank = panel[row, [round(center) - 6, round(center) + 6], :]
        bar_rows = np.linalg.norm(flank[:, None, :] - colors, axis=2).argmin(axis=1)
        bar_y = COLORBAR_BOX[1] + bar_rows.mean()
        centers.append(center)
        rates.append(12.5 - (bar_y - 102) * 10 / (277 - 102))
    xy = panel_coords(px0 + np.array(centers), np.asarray(CONTOUR_ROWS))
    return np.column_stack(xy), rates


def replay_box_candidate(nb, maps_in, n_grid):
    """Try the notebook's alternate box filter with a 2 Hz contour. """
    gauss = nb['upsample_and_smooth_gauss']
    box = nb['upsample_and_smooth']
    sm_win = 71

    def smooth_box(da, coords, sigma):
        """Use the original box filter on the same coordinates. """
        return box(da, coords, {axis: sm_win for axis in coords})

    # Swap the filter in the isolated notebook namespace
    nb['upsample_and_smooth_gauss'] = smooth_box
    try:
        return nb['prepare_maps'](maps_in, POP, 2, VARS, n_grid=n_grid, sm_win=sm_win)
    finally:
        nb['upsample_and_smooth_gauss'] = gauss


def replay(dirpath_out):
    """Run the notebook selection on the saved grid and write comparison outputs. """
    nb = notebook_functions()
    plt = nb['plt']
    saved = read_json(DATA / 'archived_selection.json')
    par = saved['par']
    region = nb['load_regions']('it5')[POP]
    r0 = nb['load_target_rates']()[POP]

    # Restore the input grid and use the notebook's allocation and selection functions
    frame = pd.read_csv(DATA / 'it5a_grid.csv', float_precision='round_trip')
    grid = frame.set_index(list(GRID_DIMS)).to_xarray()
    jobs = grid['job_id']
    if jobs.shape != (20, 20):
        raise ValueError(f'Expected the 20 × 20 fine scan, got {jobs.shape}')
    maps_in = nb['alloc_datasets']([POP], VARS, jobs, {POP: region})
    for var in VARS:
        maps_in[POP][var].values[:] = grid[var].values
    maps_in[POP] = maps_in[POP].swap_dims(dict(zip(GRID_DIMS, ('drxe', 'rxi'))))

    maps = nb['prepare_maps'](
        maps_in, POP, r0, VARS, n_grid=par['n_grid'], sm_win=par['sm_win'],
    )
    x, y = maps['x_sel'], maps['y_sel']
    rxe = nb['calc_rxe'](region, y, x)
    model = pd.read_csv(MODEL_CSV).set_index('pop').loc[POP]
    with Image.open(DATA / 'manuscript_panel.png') as image:
        panel = np.asarray(image)
    paper_pt = np.array(locate_manuscript_dot(panel))
    paper_trace, trace_color_rates = sample_manuscript_contour(panel)
    box_maps = replay_box_candidate(nb, maps_in, par['n_grid'])
    box_pt = np.array([box_maps['x_sel'], box_maps['y_sel']])

    # Compare both the raw and smoothed firing rates at the paper marker
    rates = {}
    for label, da in [('raw', maps_in[POP]['rate']), ('smoothed', maps['X_up']['rate'])]:
        rates[label] = float(nb['interp_on_points'](da, paper_pt[None, :], 'drxe', 'rxi')[0])
    xy_contour = maps['contour']['xy']
    distances = np.linalg.norm(xy_contour - paper_pt, axis=1)
    box_contour = box_maps['contour']['xy']
    trace_deltas = paper_trace[:, None, :] - box_contour[None, :, :]
    trace_distances = np.linalg.norm(trace_deltas, axis=2).min(axis=1)
    report = {
        'notebook_sha256': hashlib.sha256(NOTEBOOK.read_bytes()).hexdigest(),
        'scan_jobs': len(frame),
        'finite_IT5A_rates': int(grid['rate'].count()),
        'target_Hz': r0,
        'n_grid': par['n_grid'],
        'sm_win': par['sm_win'],
        'contour_vertices': len(xy_contour),
        'selection': {
            'id_sel': maps['id_sel'],
            'offset_and_rxi_Hz': [float(x), float(y)],
            'rxe_and_rxi_Hz': [float(rxe), float(y)],
            'rounded_rxe_and_rxi_Hz': [round(float(rxe)), round(float(y))],
            'matches_archived_selection': bool(np.allclose(
                [x, y, rxe], [saved['x_sel'], saved['y_sel'], saved['rxe_sel']], rtol=0, atol=1e-6,
            ) and maps['id_sel'] == saved['id_sel']),
            'matches_model_csv': [round(float(rxe)), round(float(y))] == [model['rxe'], model['rxi']],
        },
        'manuscript_marker': {
            'estimated_offset_and_rxi_Hz': paper_pt.tolist(),
            'rate_on_replayed_map_Hz': rates,
            'nearest_replayed_contour_vertex_offset_and_rxi_Hz': xy_contour[distances.argmin()].tolist(),
        },
        'manuscript_contour_median_heatmap_rate_from_colorbar_Hz': float(np.median(trace_color_rates)),
        'manuscript_reconstruction_candidate': {
            'filter': 'box',
            'sm_win': box_maps['par']['sm_win'],
            'target_Hz': box_maps['par']['r0'],
            'offset_and_rxi_Hz': box_pt.tolist(),
            'marker_distance_in_map_coordinates_Hz': float(np.linalg.norm(box_pt - paper_pt)),
            'contour_vertex_rms_distance_in_map_coordinates_Hz': float(
                np.sqrt(np.mean(trace_distances**2)),
            ),
        },
    }

    # Compare in the manuscript's axis order, keeping the notebook's contour and dot
    fig, (ax_paper, ax_replay, ax_box) = plt.subplots(1, 3, figsize=(13, 4), layout='constrained')
    px0, py0, px1, py1 = PANEL_BOX
    x0, y1 = panel_coords(px0, py0)
    x1, y0 = panel_coords(px1, py1)
    ax_paper.imshow(panel, extent=(x0, x1, y0, y1), origin='upper', aspect='auto')
    ax_paper.set_title('Manuscript Fig. 2C')
    for ax, result, title in [
        (ax_replay, maps, '5 Hz · Gaussian window 21'),
        (ax_box, box_maps, '2 Hz · box window 71'),
    ]:
        nb['plot_2d_map'](fig, ax, result, 'rate', transpose=False, legend=False, title=False)
        ax.set_title(title)
        ax.plot(*paper_pt, marker='x', color='white', markersize=9, mew=2, linestyle='none',
                label='Manuscript marker')
    ax_replay.legend(loc='upper left', fontsize=8)
    for ax in (ax_paper, ax_replay, ax_box):
        ax.set_xlim(-region['drxe'], 0)
        ax.set_ylim(region['rxi0'], region['rxi0'] + region['drxi'])
        ax.set_xlabel('Excitatory offset (kHz)')
        ax.set_ylabel('Inhibitory input rate (kHz)')
        ax.xaxis.set_major_formatter(lambda v, _: f'{v / 1000:g}')
        ax.yaxis.set_major_formatter(lambda v, _: f'{v / 1000:g}')

    dirpath_out.mkdir(parents=True, exist_ok=True)
    fig.savefig(dirpath_out / 'comparison.png', dpi=180)
    plt.close(fig)
    report_text = json.dumps(report, indent=2)
    (dirpath_out / 'comparison.json').write_text(report_text + '\n', encoding='utf-8')
    print(report_text)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--refresh', action='store_true', help='Read the mounted HPC run and manuscript')
    parser.add_argument('--results-root', type=Path, default=ROOT / 'exp_results_hpc')
    parser.add_argument('--manuscript', type=Path, default=ROOT / 'doc/paper/Bkg_paper_Nov13_1.docx')
    parser.add_argument('--out', type=Path, default=HERE / 'output')
    args = parser.parse_args()
    if args.refresh:
        refresh_data(args.results_root, args.manuscript)
    replay(args.out)
