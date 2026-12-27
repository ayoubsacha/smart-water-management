"""Reproduce simulated Balerma telemetry, ground truth and hydraulic audits (v2: Audit + DL).

Usage:
  1) Exact v1 audit reproduction (12 DDA scenarios, byte-compatible structure):
     python run_simulation.py --mode audit

  2) Deep Learning dataset generation (PDA, 200+ scenarios, stochastic demand,
     nominal-vs-real roughness perturbation, abrupt + incipient leaks, sensor noise,
     strict junction-level Train/Val/Test split, PyTorch Geometric .npz export):
     python run_simulation.py --mode dl --n-scenarios 200 --n-leak-nodes 80 --out balerma_dl_out

Never modifies the original input file. Rejects nonfinite values, missing time steps,
inconsistent water balance, or ineffective emitter events.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import platform
import shutil
import sys
import traceback
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

from epanet_toolkit import Toolkit, JUNCTION, RESERVOIR, PIPE
from model_design import (
    sha,
    read_network,
    make_patterns,
    make_roughness_multipliers,
    write_model,
    select_sensors,
    select_events,
    build_dl_scenario_plan,
    build_event_segments,
    build_graph_arrays,
)

ROOT = Path(__file__).resolve().parent


def dump(path, data):
    path = Path(path)
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def table(path, rows, fields=None):
    path = Path(path)
    path.parent.mkdir(exist_ok=True, parents=True)
    if fields is None:
        fields = list(rows[0]) if rows else ["status"]
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def rng_minmax(a) -> list[float]:
    return [float(np.min(a)), float(np.max(a))]


def iso(start: datetime, t: int) -> str:
    return (start + timedelta(seconds=int(t))).isoformat().replace("+00:00", "Z")


def add_sensor_noise(
    clean_data: np.ndarray,
    sensor_is_p: np.ndarray,
    noise_pressure_m: float,
    noise_flow_rel: float,
    noise_flow_floor_lps: float,
    rng: np.random.Generator,
) -> np.ndarray:
    """Add realistic SCADA measurement noise after physical mass-balance validation."""
    noisy = clean_data.astype(np.float64, copy=True)
    if noise_pressure_m > 0.0:
        p_cols = np.where(sensor_is_p)[0]
        noisy[:, p_cols] += rng.normal(0.0, noise_pressure_m, size=(noisy.shape[0], len(p_cols)))
    if noise_flow_rel > 0.0 or noise_flow_floor_lps > 0.0:
        f_cols = np.where(~sensor_is_p)[0]
        scale = np.maximum(np.abs(noisy[:, f_cols]) * noise_flow_rel, noise_flow_floor_lps)
        noisy[:, f_cols] += rng.normal(0.0, scale)
    return noisy.astype(np.float32)


def expected_pda_demand(
    scheduled: np.ndarray,
    pressures: np.ndarray,
    p_min: float = 0.0,
    p_req: float = 20.0,
    p_exp: float = 0.5,
) -> np.ndarray:
    """Exact EPANET 2.2 PDA nodal demand delivery law."""
    denom = max(p_req - p_min, 1e-9)
    ratio = np.clip((pressures - p_min) / denom, 0.0, 1.0) ** p_exp
    return scheduled * ratio


def parse_args():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--original", type=Path, help="Path to original Balerma.inp")
    ap.add_argument("--epanet-lib", type=Path, help="Path to EPANET 2.2 shared library (.dll / .so)")
    ap.add_argument("--out", type=Path, required=True, help="Fresh, isolated output directory (required)")

    # Mode selection
    ap.add_argument("--mode", choices=["audit", "dl"], default="audit", help="audit (v1 exact) or dl (GNN/LSTM dataset)")
    ap.add_argument("--demand-model", choices=["auto", "dda", "pda"], default="auto", help="Hydraulic demand model (auto: dda in audit, pda in dl)")
    ap.add_argument("--pda-min-pressure", type=float, default=0.0, help="PDA minimum pressure (mH2O)")
    ap.add_argument("--pda-req-pressure", type=float, default=20.0, help="PDA required service pressure (mH2O)")
    ap.add_argument("--pda-exponent", type=float, default=0.5, help="PDA pressure exponent")

    # DL generation controls
    ap.add_argument("--n-scenarios", type=int, default=200, help="[dl] Total number of scenarios (normal + leak)")
    ap.add_argument("--n-leak-nodes", type=int, default=80, help="[dl] Number of distinct leak junctions across splits")
    ap.add_argument("--normal-ratio", type=float, default=0.20, help="[dl] Fraction of normal (no-leak) scenarios")
    ap.add_argument("--incipient-ratio", type=float, default=0.30, help="[dl] Fraction of leak scenarios using progressive ramps")
    ap.add_argument("--roughness-jitter", type=float, default=0.08, help="[dl] Relative ±roughness mismatch vs nominal twin (0 disables)")
    ap.add_argument("--noise-pressure", type=float, default=0.08, help="[dl] Gaussian noise std on pressure sensors (mH2O)")
    ap.add_argument("--noise-flow-rel", type=float, default=0.015, help="[dl] Relative Gaussian noise std on flow sensors")
    ap.add_argument("--noise-flow-floor", type=float, default=0.05, help="[dl] Minimum flow noise std (L/s)")
    ap.add_argument("--seed", type=int, default=42, help="[dl] Master random seed")

    # Disk / export controls
    ap.add_argument("--keep-segment-files", action="store_true", help="Keep per-segment .inp/.rpt files in dl mode (always kept in audit mode)")
    ap.add_argument("--write-long-csv", action="store_true", help="Also write long sensor_readings.csv in dl mode (always written in audit mode)")
    return ap.parse_args()


def main():
    args = parse_args()
    cfg = json.loads((ROOT / "simulation_config.json").read_text(encoding="utf-8-sig"))
    out = args.out.resolve()
    is_dl = args.mode == "dl"
    if out == ROOT or ROOT in out.parents and out.name in {"solver", "upstream"} or out.exists() and any(out.iterdir()):
        raise ValueError("Use a fresh output directory, never overwrite an existing run or inputs")
    if not (0 <= args.incipient_ratio <= 1 and 0 <= args.roughness_jitter < 1 and args.noise_pressure >= 0 and args.noise_flow_rel >= 0 and args.noise_flow_floor >= 0):
        raise ValueError("Invalid jitter, noise or incipient parameters")
    if is_dl and not (args.n_scenarios >= 6 and args.n_leak_nodes >= 12 and 0 < args.normal_ratio < 1):
        raise ValueError("DL requires >=6 scenarios, >=12 candidate nodes and normal ratio in (0,1)")
    if not (args.pda_min_pressure >= 0 and args.pda_req_pressure > args.pda_min_pressure and args.pda_exponent > 0):
        raise ValueError("Invalid PDA parameters")
    if not is_dl and args.demand_model == "pda":
        raise ValueError("Audit mode must use DDA to preserve its original paired comparisons")
    out.mkdir(parents=True, exist_ok=True)
    demand_model = ("pda" if is_dl else "dda") if args.demand_model == "auto" else args.demand_model
    pda_params = {
        "minimum_pressure": args.pda_min_pressure,
        "required_pressure": args.pda_req_pressure,
        "pressure_exponent": args.pda_exponent,
    }
    keep_segments = True if not is_dl else bool(args.keep_segment_files)
    write_long_csv = True if not is_dl else bool(args.write_long_csv)

    source = (
        args.original
        or (
            ROOT.parent / "water_management_data/network_models/Balerma.inp"
            if (ROOT.parent / "water_management_data/network_models/Balerma.inp").exists()
            else ROOT / "models/Balerma_original.inp"
        )
    ).resolve()
    original_hash = sha(source)
    assert original_hash == cfg["original_sha256"], f"Input hash mismatch: {original_hash}"

    original = out / "models/Balerma_original.inp"
    original.parent.mkdir(exist_ok=True, parents=True)
    if source != original.resolve():
        shutil.copyfile(source, original)
    assert sha(original) == original_hash

    lib = (args.epanet_lib or ROOT / cfg["epanet"]["bundled_windows_x64_library"]).resolve()
    if args.epanet_lib is None and sha(lib) != cfg["epanet"]["dll_sha256"]:
        raise ValueError("Bundled solver checksum mismatch")
    tk = Toolkit(lib)
    assert tk.version == cfg["epanet"]["version_code"], f"Expected EPANET 2.2 code 20200, found {tk.version}"

    net = read_network(original, cfg)
    step = int(cfg["step_seconds"])
    end = int(cfg["duration_days"] * 86400)
    times = np.arange(0, end + 1, step)
    start = datetime.fromisoformat(cfg["simulation_start_utc"])
    ver = cfg["verification"]
    assert end % step == 0 and len(times) >= 2

    # Save group metadata and reference nominal patterns
    nominal_patterns = make_patterns(net, cfg, stochastic=False)
    groups = [
        dict(
            network_element_id=n,
            network_element_type="junction",
            hypothetical_group=f'G_{net["group"][n]}',
            nearest_reservoir_id=net["group"][n],
            path_length_m=net["distance"][n],
            elevation_m=net["junctions"][n],
            base_demand_Lps=net["demands"][n],
            x_schematic=net["coordinates"][n][0],
            y_schematic=net["coordinates"][n][1],
            is_hypothetical_group="true",
        )
        for n in net["junctions"]
    ]
    table(out / "node_group_metadata.csv", groups)
    table(
        out / "demand_patterns.csv",
        [
            dict(
                hypothetical_group=f"G_{r}",
                elapsed_seconds=i * step,
                timestamp_utc=iso(start, i * step),
                demand_pattern_multiplier=f"{v:.8f}",
                original_global_multiplier=cfg["demand_multiplier_original"],
                is_simulated="true",
            )
            for r, seq in nominal_patterns.items()
            for i, v in enumerate(seq)
        ],
    )

    # 1. Validate original steady-state Balerma.inp
    steady_report = out / "reports/original_steady_state.rpt"
    print("Running original steady state", flush=True)
    with tk.project(source, steady_report) as project:
        node_ids = project.nodes
        link_ids = project.links
        ni = {n: i for i, n in enumerate(node_ids)}
        li = {p: i for i, p in enumerate(link_ids)}
        j_list = list(net["junctions"].keys())
        jpos_map = {n: idx for idx, n in enumerate(j_list)}
        jidx = np.array([ni[n] for n in j_list], dtype=int)
        ridx = np.array([ni[n] for n in net["reservoirs"]], dtype=int)

        assert set(node_ids) == set(net["junctions"]) | set(net["reservoirs"]) and set(link_ids) == set(net["pipes"])
        assert all(project.ntypes[ni[n]] == JUNCTION for n in net["junctions"])
        assert all(project.ntypes[ni[n]] == RESERVOIR for n in net["reservoirs"])
        assert all(t == PIPE for t in project.ltypes)
        for p, (a, b) in zip(link_ids, project.endpoints):
            assert (a, b) == (net["pipes"][p]["start"], net["pipes"][p]["end"])
        assert project.demand_model()[0] == 0, "Expected original demand-driven analysis (DDA)"

        base = np.array([net["demands"][n] * cfg["demand_multiplier_original"] for n in j_list])
        de_actual = []
        for n in j_list:
            count = project.integer("EN_getnumdemands", ni[n] + 1)
            assert count == 1
            de_actual.append(project.val("EN_getbasedemand", ni[n] + 1, 1))
        assert np.allclose(de_actual, list(net["demands"].values()), rtol=0, atol=1e-8)
        orig = list(project.steps())
        assert len(orig) == 1 and orig[0][0] == 0

    _, p0, d0, q0, it0, err0 = orig[0]
    assert all(np.isfinite(a).all() for a in (p0, d0, q0))

    ndstart = np.array([ni[net["pipes"][p]["start"]] for p in link_ids])
    ndend = np.array([ni[net["pipes"][p]["end"]] for p in link_ids])
    area = np.array([math.pi * (net["pipes"][p]["diameter_mm"] / 1000.0) ** 2 / 4.0 for p in link_ids])

    def balance(q):
        arr = np.zeros(len(node_ids))
        np.add.at(arr, ndstart, -q)
        np.add.at(arr, ndend, q)
        return arr

    b0 = balance(q0)
    original_stats = dict(
        status="PASS",
        solver_version=tk.version,
        original_file_sha256=original_hash,
        junctions=len(jidx),
        reservoirs=len(ridx),
        pipes=len(link_ids),
        pumps=0,
        tanks=0,
        valves=0,
        original_duration="0:00:00",
        original_hydraulic_timestep="1:00:00",
        original_report_timestep="1:00:00",
        original_global_demand_multiplier=cfg["demand_multiplier_original"],
        headloss="Darcy-Weisbach",
        demand_model="DDA",
        original_unbalanced="CONTINUE 10",
        original_trials=40,
        original_relative_accuracy=0.001,
        junction_pressure_mH2O=rng_minmax(p0[jidx]),
        pipe_signed_flow_Lps=rng_minmax(q0),
        max_abs_velocity_m_s=float(np.max(np.abs(q0) / 1000.0 / area)),
        base_demand_sum_Lps=float(np.sum(base) / cfg["demand_multiplier_original"]),
        delivered_demand_Lps=float(np.sum(d0[jidx])),
        net_reservoir_supply_Lps=float(-sum(b0[ridx])),
        max_junction_continuity_residual_Lps=float(np.max(np.abs(b0[jidx] - d0[jidx]))),
        relative_solver_error=err0,
        iterations=it0,
        junction_negative_pressure_count=int(np.sum(p0[jidx] < 0)),
        pipe_length_m=rng_minmax([p["length_m"] for p in net["pipes"].values()]),
        total_pipe_length_m=sum(p["length_m"] for p in net["pipes"].values()),
        pipe_diameter_mm=rng_minmax([p["diameter_mm"] for p in net["pipes"].values()]),
        roughness_mm=rng_minmax([p["roughness_mm"] for p in net["pipes"].values()]),
        junction_elevation_m=rng_minmax(list(net["junctions"].values())),
        reservoir_fixed_heads_m=net["reservoirs"],
        coordinates="schematic, not georeferenced",
    )
    assert (
        original_stats["relative_solver_error"] <= 0.001
        and original_stats["junction_negative_pressure_count"] == 0
        and original_stats["max_junction_continuity_residual_Lps"] < ver["junction_continuity_tolerance_Lps"]
        and np.allclose(d0[jidx], base, rtol=0, atol=0.01)
    ), original_stats
    dump(out / "original_steady_state.json", original_stats)
    print("Original PASS", original_stats["junction_pressure_mH2O"], original_stats["pipe_signed_flow_Lps"], flush=True)

    original_pressure = {n: float(p0[ni[n]]) for n in j_list}
    original_flow = {p: float(q0[li[p]]) for p in link_ids}

    # 2. Sensor layout and scenario plan
    sensors = select_sensors(net, original_pressure, original_flow, cfg)
    sids = [s["sensor_id"] for s in sensors]
    assert len(sids) == len(set(sids))
    table(out / "sensor_metadata.csv", sensors)

    group_arr = np.array([net["res_order"].index(net["group"][n]) for n in j_list], dtype=int)
    sensor_is_p = np.array([s["measurement_type"] == "pressure_head" for s in sensors])
    sensor_idx = np.array(
        [ni[s["network_element_id"]] if isp else li[s["network_element_id"]] for s, isp in zip(sensors, sensor_is_p)]
    )
    res_to_gidx = {f"G_{r}": idx for idx, r in enumerate(net["res_order"])}

    if not is_dl:
        events = select_events(net, sensors, cfg, original_pressure)
        for ev in events:
            ev.update(
                start_timestamp_utc=iso(start, ev["start_elapsed_s"]),
                end_timestamp_utc=iso(start, ev["end_elapsed_s"]),
            )
        scenario_plan = [dict(scenario_id="S000", split="audit", has_leak=False, event=None, seed=0)] + [
            dict(scenario_id=ev["scenario_id"], split="audit", has_leak=True, event=ev, seed=0) for ev in events
        ]
        dump(
            out / "scenario_design.json",
            dict(
                mode="audit",
                demand_model=demand_model,
                normal_scenario_id="S000",
                events=events,
                labels_are_not_features=True,
                demand_is_same_across_scenarios=True,
            ),
        )
    else:
        scenario_plan = build_dl_scenario_plan(
            net,
            sensors,
            cfg,
            original_pressure,
            n_scenarios=args.n_scenarios,
            n_leak_nodes=args.n_leak_nodes,
            normal_ratio=args.normal_ratio,
            incipient_ratio=args.incipient_ratio,
            seed=args.seed,
        )
        dl_events = []
        for sc in scenario_plan:
            if sc["event"] is not None:
                sc["event"].update(
                    start_timestamp_utc=iso(start, sc["event"]["start_elapsed_s"]),
                    end_timestamp_utc=iso(start, sc["event"]["end_elapsed_s"]),
                )
                dl_events.append(sc["event"])
        dump(
            out / "scenario_design.json",
            dict(
                mode="dl",
                demand_model=demand_model,
                pda_params=pda_params,
                seed=args.seed,
                n_planned_scenarios=len(scenario_plan),
                roughness_jitter=args.roughness_jitter,
                noise_pressure_mH2O=args.noise_pressure,
                noise_flow_rel=args.noise_flow_rel,
                noise_flow_floor_Lps=args.noise_flow_floor,
                events=dl_events,
                scenario_plan=scenario_plan,
                labels_are_not_features=True,
                demand_is_same_across_scenarios=False,
            ),
        )

    expected_dm_code = 1 if demand_model == "pda" else 0
    master_rng = np.random.default_rng(args.seed + 999)
    # One shared "real world" roughness perturbation for the entire DL dataset (Real vs Nominal twin)
    real_roughness = (
        make_roughness_multipliers(net, args.roughness_jitter, master_rng) if is_dl and args.roughness_jitter > 0 else None
    )

    # Exact input metadata for both accepted and rejected scenarios; no change to the hydraulic design.
    planned_ids, planned_seeds, planned_splits, planned_patterns = [], [], [], []

    def run_scenario(sid: str, ev: dict | None, sc_patterns: dict[str, np.ndarray], roughness_mult: dict[str, float] | None):
        plan = build_event_segments(ev, end, step)
        pattern_arr = np.vstack([sc_patterns[r] for r in net["res_order"]])
        data, tr, metrics, seg = [], [], [], []

        for phase, lo, hi, stage_ev in plan:
            sm = out / "models" / ("Balerma_eps.inp" if (not is_dl and sid == "S000") else f"scenarios/{sid}_{phase}.inp")
            rm = out / "reports" / f"{sid}_{phase}.rpt"
            write_model(
                original,
                sm,
                net,
                cfg,
                sc_patterns,
                lo,
                hi - lo,
                stage_ev,
                demand_model=demand_model,
                pda_params=pda_params,
                roughness_multipliers=roughness_mult,
            )
            seg_rec = dict(
                scenario_id=sid,
                phase=phase,
                global_start_seconds=lo,
                global_end_inclusive_seconds=hi,
                pattern_start_seconds=lo,
                model_path=sm.relative_to(out).as_posix(),
                model_sha256=sha(sm),
                report_path=rm.relative_to(out).as_posix(),
            )
            seg.append(seg_rec)
            records = 0

            try:
                with tk.project(sm, rm) as p:
                    if p.nodes != node_ids or p.links != link_ids or p.demand_model()[0] != expected_dm_code:
                        raise ValueError(
                            f"Variant solver mismatch: expected demand_model={expected_dm_code}, got {p.demand_model()[0]}"
                        )
                    for local_t, press, dem, flow, iterations, error in p.steps():
                        t = lo + local_t
                        k = t // step
                        expected_time = lo + records * step
                        if t != expected_time or t > hi:
                            raise ValueError(f"{sid} {phase}: unexpected time {t}, expected {expected_time}")
                        if not all(np.isfinite(a).all() for a in (press, dem, flow)) or not math.isfinite(error):
                            raise ValueError("Nonfinite hydraulic result")

                        scheduled = base * pattern_arr[group_arr, k % pattern_arr.shape[1]]
                        p_j = press[jidx]
                        if demand_model == "pda":
                            expected_dem = expected_pda_demand(
                                scheduled,
                                p_j,
                                p_min=pda_params["minimum_pressure"],
                                p_req=pda_params["required_pressure"],
                                p_exp=pda_params["pressure_exponent"],
                            )
                        else:
                            expected_dem = scheduled

                        delta = dem[jidx] - expected_dem
                        netin = balance(flow)
                        supply = float(-np.sum(netin[ridx]))
                        continuity = float(np.max(np.abs(netin[jidx] - dem[jidx])))
                        total_residual = float(supply - np.sum(dem[jidx]))
                        forecast_leak = 0.0
                        actual_leak = 0.0

                        if stage_ev is not None:
                            leak_index = ni[stage_ev["junction_id"]]
                            jpos = jpos_map[stage_ev["junction_id"]]
                            actual_leak = float(delta[jpos])
                            forecast_leak = stage_ev["coefficient_Lps_per_sqrt_m"] * math.sqrt(max(float(press[leak_index]), 0.0))
                            delta[jpos] = 0.0
                            if actual_leak <= 0 or abs(actual_leak - forecast_leak) > ver["emitter_formula_tolerance_Lps"]:
                                raise ValueError(f"Emitter mismatch actual {actual_leak} formula {forecast_leak}")

                        max_scheduled_error = float(np.max(np.abs(delta)))
                        water_balance_error = float(supply - np.sum(expected_dem) - actual_leak)

                        if (
                            error > cfg["variant_solver"]["relative_accuracy"] * 1.001
                            or continuity > ver["junction_continuity_tolerance_Lps"]
                            or abs(total_residual) > ver["total_balance_tolerance_Lps"]
                            or abs(water_balance_error) > ver["total_balance_tolerance_Lps"]
                            or max_scheduled_error > ver["junction_continuity_tolerance_Lps"]
                            or float(np.min(p_j)) < ver["minimum_pressure_head_m"]
                        ):
                            raise ValueError(
                                f"Hydraulic verification failed {sid} t={t}, err={error}, "
                                f"continuity={continuity}, total={total_residual}, balance={water_balance_error}, "
                                f"scheduled={max_scheduled_error}, pressure={float(np.min(p_j))}"
                            )

                        vel = np.abs(flow) / 1000.0 / area
                        vals = np.empty(len(sensors), dtype=float)
                        vals[sensor_is_p] = press[sensor_idx[sensor_is_p]]
                        vals[~sensor_is_p] = flow[sensor_idx[~sensor_is_p]]
                        data.append(vals)

                        tr.append(
                            dict(
                                scenario_id=sid,
                                elapsed_seconds=t,
                                timestamp_utc=iso(start, t),
                                is_leak_active="true" if stage_ev else "false",
                                leaking_junction_id=stage_ev["junction_id"] if stage_ev else "",
                                actual_leak_flow_Lps=round(actual_leak, 8),
                                orifice_formula_Lps=round(forecast_leak, 8),
                                is_simulated="true",
                            )
                        )
                        metrics.append(
                            dict(
                                scenario_id=sid,
                                elapsed_seconds=t,
                                timestamp_utc=iso(start, t),
                                iterations=int(iterations),
                                relative_solver_error=error,
                                min_pressure_mH2O=float(np.min(p_j)),
                                max_pressure_mH2O=float(np.max(p_j)),
                                min_signed_pipe_flow_Lps=float(np.min(flow)),
                                max_signed_pipe_flow_Lps=float(np.max(flow)),
                                maximum_abs_velocity_m_s=float(np.max(vel)),
                                count_pressure_below_10m=int(np.sum(p_j < ver["screen_low_pressure_head_m"])),
                                count_velocity_above_3m_s=int(np.sum(vel > ver["screen_high_velocity_m_s"])),
                                net_reservoir_supply_Lps=supply,
                                scheduled_irrigation_demand_Lps=float(np.sum(scheduled)),
                                delivered_irrigation_demand_Lps=float(np.sum(dem[jidx]) - actual_leak),
                                unmet_irrigation_demand_Lps=float(np.sum(scheduled) - np.sum(expected_dem)),
                                max_junction_continuity_residual_Lps=continuity,
                                total_mass_residual_Lps=total_residual,
                                water_balance_residual_Lps=water_balance_error,
                                max_scheduled_demand_error_Lps=max_scheduled_error,
                                is_simulated="true",
                            )
                        )
                        records += 1
                assert records == (hi - lo) // step + 1, f"Incomplete EPS segment {sid} {phase}"
            finally:
                if not keep_segments:
                    sm.unlink(missing_ok=True)
                    rm.unlink(missing_ok=True)

        values = np.array(data, dtype=np.float64)
        assert values.shape == (len(times), len(sensors)) and [x["elapsed_seconds"] for x in tr] == times.tolist()
        return values, tr, metrics, seg

    statuses, truth_events, truth_series, quality, comparisons, sensor_block, segments = [], [], [], [], [], [], []
    dl_X_clean, dl_X_noisy, dl_y_active, dl_y_flow = [], [], [], []
    dl_y_has_leak, dl_y_node_idx, dl_y_group_idx, dl_y_incipient, dl_splits, dl_sids = [], [], [], [], [], []

    normal = None
    normal_quality = None
    all_success = True

    print(
        f"Starting {args.mode.upper()} run: {len(scenario_plan)} scenarios | demand_model={demand_model.upper()} | "
        f"roughness_jitter={args.roughness_jitter if is_dl else 0.0}",
        flush=True,
    )

    for sc in scenario_plan:
        sid = sc["scenario_id"]
        ev = sc["event"]
        sp = sc["split"]
        sc_rng = np.random.default_rng(sc["seed"])
        sc_patterns = make_patterns(net, cfg, rng=sc_rng, stochastic=is_dl) if is_dl else nominal_patterns
        planned_ids.append(sid)
        planned_seeds.append(sc["seed"])
        planned_splits.append(sp)
        planned_patterns.append(np.vstack([sc_patterns[r] for r in net["res_order"]]))

        try:
            dat, tr, met, seg = run_scenario(sid, ev, sc_patterns, real_roughness)
            active = np.array([x["is_leak_active"] == "true" for x in tr], dtype=bool)
            leak = np.array([x["actual_leak_flow_Lps"] for x in tr], dtype=np.float64)

            summary = dict(
                scenario_id=sid,
                split=sp,
                has_leak="true" if ev is not None else "false",
                status="PASS",
                time_points=len(times),
                sensor_count=len(sensors),
                sensor_rows=dat.size,
                pressure_min_mH2O=min(x["min_pressure_mH2O"] for x in met),
                pressure_max_mH2O=max(x["max_pressure_mH2O"] for x in met),
                signed_flow_min_Lps=min(x["min_signed_pipe_flow_Lps"] for x in met),
                signed_flow_max_Lps=max(x["max_signed_pipe_flow_Lps"] for x in met),
                max_abs_velocity_m_s=max(x["maximum_abs_velocity_m_s"] for x in met),
                max_relative_error=max(x["relative_solver_error"] for x in met),
                max_continuity_residual_Lps=max(x["max_junction_continuity_residual_Lps"] for x in met),
                max_abs_water_balance_residual_Lps=max(abs(x["water_balance_residual_Lps"]) for x in met),
                time_points_pressure_below_10m=sum(x["count_pressure_below_10m"] > 0 for x in met),
                time_points_velocity_above_3m_s=sum(x["count_velocity_above_3m_s"] > 0 for x in met),
                error="",
            )

            if not is_dl:
                if ev is None:
                    normal = dat.copy()
                    normal_quality = met
                else:
                    if normal is None or normal_quality is None:
                        raise ValueError("Missing successful baseline")
                    diff = dat - normal
                    outside = float(np.max(np.abs(diff[~active])))
                    active_diff = diff[active]
                    if (
                        not np.any(active)
                        or outside > ver["outside_event_match_tolerance_m_or_Lps"]
                        or float(np.max(np.abs(active_diff))) < 1e-4
                    ):
                        raise ValueError(
                            f"Leak effect/control validation failed: outside-event {outside}, "
                            f"active max difference {float(np.max(np.abs(active_diff)))}"
                        )
                    delta_supply = np.array(
                        [x["net_reservoir_supply_Lps"] - b["net_reservoir_supply_Lps"] for x, b in zip(met, normal_quality)]
                    )
                    supply_diff_error = float(np.max(np.abs(delta_supply - leak)))
                    if supply_diff_error > ver["total_balance_tolerance_Lps"] * 2:
                        raise ValueError(f"Leak supply increment mismatch: {supply_diff_error}")

                    event_out = dict(
                        ev,
                        status="PASS",
                        active_samples=int(np.sum(active)),
                        min_simulated_leak_flow_Lps=float(np.min(leak[active])),
                        max_simulated_leak_flow_Lps=float(np.max(leak[active])),
                        mean_simulated_leak_flow_Lps=float(np.mean(leak[active])),
                        simulated_volume_m3=float(np.sum(leak[active]) * step / 1000.0),
                        max_orifice_formula_error_Lps=max(
                            abs(x["actual_leak_flow_Lps"] - x["orifice_formula_Lps"]) for x in tr
                        ),
                        max_supply_increment_error_Lps=supply_diff_error,
                        max_outside_event_sensor_difference=outside,
                        largest_active_pressure_drop_mH2O=float(-np.min(active_diff[:, sensor_is_p])),
                        largest_active_absolute_flow_change_Lps=float(np.max(np.abs(active_diff[:, ~sensor_is_p]))),
                    )
                    truth_events.append(event_out)
                    for j, s in enumerate(sensors):
                        comparisons.append(
                            dict(
                                scenario_id=sid,
                                sensor_id=s["sensor_id"],
                                measurement_type=s["measurement_type"],
                                unit=s["unit"],
                                active_mean_signed_difference=float(np.mean(active_diff[:, j])),
                                active_min_signed_difference=float(np.min(active_diff[:, j])),
                                active_max_signed_difference=float(np.max(active_diff[:, j])),
                                active_max_absolute_difference=float(np.max(np.abs(active_diff[:, j]))),
                                inactive_max_absolute_difference=float(np.max(np.abs(diff[~active, j]))),
                            )
                        )
            else:
                if ev is not None:
                    event_out = dict(
                        ev,
                        status="PASS",
                        active_samples=int(np.sum(active)),
                        min_simulated_leak_flow_Lps=float(np.min(leak[active])),
                        max_simulated_leak_flow_Lps=float(np.max(leak[active])),
                        mean_simulated_leak_flow_Lps=float(np.mean(leak[active])),
                        simulated_volume_m3=float(np.sum(leak[active]) * step / 1000.0),
                        max_orifice_formula_error_Lps=max(
                            abs(x["actual_leak_flow_Lps"] - x["orifice_formula_Lps"]) for x in tr
                        ),
                    )
                    truth_events.append(event_out)

                noisy = add_sensor_noise(
                    dat,
                    sensor_is_p,
                    noise_pressure_m=args.noise_pressure,
                    noise_flow_rel=args.noise_flow_rel,
                    noise_flow_floor_lps=args.noise_flow_floor,
                    rng=sc_rng,
                )
                dl_X_clean.append(dat.astype(np.float32))
                dl_X_noisy.append(noisy)
                dl_y_active.append(active.astype(np.uint8))
                dl_y_flow.append(leak.astype(np.float32))
                dl_y_has_leak.append(1 if ev is not None else 0)
                dl_y_node_idx.append(jpos_map[ev["junction_id"]] if ev is not None else -1)
                dl_y_group_idx.append(res_to_gidx[ev["group"]] if ev is not None else -1)
                dl_y_incipient.append(1 if (ev is not None and ev.get("leak_type") == "incipient_ramp") else 0)
                dl_splits.append(sp)
                dl_sids.append(sid)

            if write_long_csv:
                sensor_block.append((sid, dat))
            truth_series.extend(tr)
            quality.extend(met)
            segments.extend(seg)
            statuses.append(summary)

            tag = "normal" if ev is None else f'{ev["leak_type"]} @ {ev["junction_id"]} ({float(np.min(leak[active])):.2f}..{float(np.max(leak[active])):.2f} L/s)'
            print(
                f"{sid} [{sp}] PASS | P {summary['pressure_min_mH2O']:.2f}..{summary['pressure_max_mH2O']:.2f} m | {tag}",
                flush=True,
            )
        except Exception as e:
            all_success = False
            statuses.append(dict(scenario_id=sid, split=sp, has_leak="true" if ev else "false", status="FAIL", error=f"{type(e).__name__}: {e}"))
            print(f"{sid} [{sp}] FAIL: {e}", flush=True)
            if ev:
                truth_events.append(dict(ev, status="FAIL", failure_reason=str(e)))
            (out / "reports" / f"{sid}_failure.txt").write_text(traceback.format_exc(), encoding="utf-8")
            if not is_dl and sid == "S000":
                break

    # Preserve actual randomized profiles and roughness multipliers even if a scenario failed.
    if planned_patterns:
        np.savez_compressed(out / "scenario_inputs.npz", scenario_ids=np.array(planned_ids),
            seeds=np.array(planned_seeds, dtype=np.int64), splits=np.array(planned_splits),
            reservoir_ids=np.array(net["res_order"]), pattern_elapsed_seconds=np.arange(len(nominal_patterns[net["res_order"][0]]), dtype=np.int64)*step,
            demand_pattern_multipliers=np.stack(planned_patterns), pipe_ids=np.array(list(net["pipes"])),
            roughness_multipliers=np.array([real_roughness[p] if real_roughness is not None else 1.0 for p in net["pipes"]]))

    # 3. Write audit/metadata CSVs
    fields = list(dict.fromkeys(k for r in statuses for k in r))
    table(out / "scenario_quality.csv", statuses, fields)
    if truth_events:
        table(out / "leak_ground_truth.csv", truth_events, list(dict.fromkeys(k for r in truth_events for k in r)))
    if truth_series:
        table(out / "ground_truth/leak_flow_timeseries.csv", truth_series)
    if quality:
        table(out / "reports/hydraulic_quality_timeseries.csv", quality)
    if comparisons:
        table(out / "reports/sensor_comparison.csv", comparisons)
    if segments:
        table(out / "reports/segment_manifest.csv", segments)

    reading_fields = [
        "timestamp_utc",
        "elapsed_seconds",
        "network_id",
        "scenario_id",
        "sensor_id",
        "network_element_id",
        "measurement_type",
        "value",
        "unit",
        "is_simulated",
    ]
    sensor_readings_sha = None
    if write_long_csv and sensor_block:
        def readings():
            for sid, dat in sensor_block:
                for k, t in enumerate(times):
                    ts = iso(start, t)
                    for j, s in enumerate(sensors):
                        yield dict(
                            timestamp_utc=ts,
                            elapsed_seconds=int(t),
                            network_id=cfg["network_id"],
                            scenario_id=sid,
                            sensor_id=s["sensor_id"],
                            network_element_id=s["network_element_id"],
                            measurement_type=s["measurement_type"],
                            value=f"{dat[k, j]:.8f}",
                            unit=s["unit"],
                            is_simulated="true",
                        )

        table(out / "sensor_readings.csv", readings(), reading_fields)
        sensor_readings_sha = sha(out / "sensor_readings.csv")

    # Keep the clean CSV distinct from optional noisy observations. Labels remain in separate tables / named arrays.
    if is_dl and write_long_csv and dl_X_noisy:
        def noisy_readings():
            for sid, dat in zip(dl_sids, dl_X_noisy):
                for k, t in enumerate(times):
                    for j, s in enumerate(sensors):
                        yield dict(timestamp_utc=iso(start, t), elapsed_seconds=int(t), network_id=cfg["network_id"],
                            scenario_id=sid, sensor_id=s["sensor_id"], network_element_id=s["network_element_id"],
                            measurement_type=s["measurement_type"], value=f"{float(dat[k, j]):.8f}", unit=s["unit"], is_simulated="true")
        table(out / "sensor_readings_noisy.csv", noisy_readings(), reading_fields)

    # 4. Export compressed DL tensor bundle (.npz) ready for PyTorch / PyTorch Geometric
    dl_bundle_sha = None
    if is_dl and dl_X_clean:
        graph_arrays = build_graph_arrays(net, sensors)
        npz_path = out / "balerma_dl_dataset.npz"
        np.savez_compressed(
            npz_path,
            X_clean=np.stack(dl_X_clean, axis=0),
            X_noisy=np.stack(dl_X_noisy, axis=0),
            y_active=np.stack(dl_y_active, axis=0),
            y_leak_flow=np.stack(dl_y_flow, axis=0),
            y_has_leak=np.array(dl_y_has_leak, dtype=np.uint8),
            y_node_idx=np.array(dl_y_node_idx, dtype=np.int32),
            y_group_idx=np.array(dl_y_group_idx, dtype=np.int32),
            y_is_incipient=np.array(dl_y_incipient, dtype=np.uint8),
            splits=np.array(dl_splits),
            scenario_ids=np.array(dl_sids),
            times=times.astype(np.int32),
            sensor_ids=np.array([s["sensor_id"] for s in sensors]),
            sensor_types=np.array([s["measurement_type"] for s in sensors]),
            sensor_element_ids=np.array([s["network_element_id"] for s in sensors]),
            **graph_arrays,
        )
        dl_bundle_sha = sha(npz_path)
        print(
            f"Saved DL dataset bundle: {npz_path} | X_noisy={np.stack(dl_X_noisy, axis=0).shape} | "
            f"splits={ {k: dl_splits.count(k) for k in ('train', 'val', 'test')} }",
            flush=True,
        )

    assert sha(source) == original_hash and sha(original) == original_hash

    successful_count = len(dl_sids) if is_dl else len(sensor_block)
    totals = dict(
        mode=args.mode,
        demand_model=demand_model,
        status="PASS" if all_success and len(statuses) == len(scenario_plan) else "INCOMPLETE",
        planned_scenarios=len(scenario_plan),
        successful_scenarios=successful_count,
        failed_scenarios=[s for s in statuses if s["status"] != "PASS"],
        number_pressure_sensors=int(np.sum(sensor_is_p)),
        number_flow_sensors=int(np.sum(~sensor_is_p)),
        total_sensors=len(sensors),
        time_points_per_scenario=len(times),
        rows=successful_count * len(times) * len(sensors),
        rows_are_tensor_observations=True,
        clean_csv_written=bool(write_long_csv and sensor_block),
        noisy_csv_written=bool(is_dl and write_long_csv and dl_X_noisy),
        accepted_split_counts={k: dl_splits.count(k) for k in ("train", "val", "test")} if is_dl else {},
        sensor_readings_sha256=sensor_readings_sha,
        dl_dataset_npz_sha256=dl_bundle_sha,
        source_sha256_before_and_after=original_hash,
        solver_version_code=tk.version,
        solver_file_sha256=sha(lib),
        numpy_version=np.__version__,
        python_version=platform.python_version(),
        simulation_start_is_historical=False,
        original_inspection=original_stats,
        pattern_groups={
            r: {
                "n_junctions": sum(g == r for g in net["group"].values()),
                "pattern_min": float(min(nominal_patterns[r])),
                "pattern_max": float(max(nominal_patterns[r])),
            }
            for r in net["res_order"]
        },
    )
    dump(out / "run_summary.json", totals)
    print(json.dumps({k: v for k, v in totals.items() if k not in ("original_inspection", "pattern_groups")}, indent=2), flush=True)
    if not all_success:
        sys.exit(2)


if __name__ == "__main__":
    main()
