"""Inspection, topological partition, and EPANET-native INP variant generation (v2: Audit + DL).

Supports two modes:
  - audit : exact deterministic reproduction of the original 12-scenario Balerma DDA study.
  - dl    : PDD/PDA hydraulic simulation, stochastic demand patterns, nominal-vs-real pipe
            roughness mismatch, abrupt & incipient (ramp) leaks, and strict junction-level
            Train/Val/Test split for GNN/LSTM training without data leakage.
"""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path
import hashlib
import heapq
import math
import numpy as np


def sha(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def sections(path) -> dict[str, list[list[str]]]:
    parsed: dict[str, list[list[str]]] = {}
    name = None
    for line in Path(path).read_text(encoding="latin-1").splitlines():
        row = line.split(";", 1)[0].strip()
        if row.startswith("[") and row.endswith("]"):
            name = row[1:-1].upper()
            parsed[name] = []
        elif row and name is not None:
            parsed[name].append(row.split())
    return parsed


def read_network(path, config: dict) -> dict:
    s = sections(path)
    for k in ("PUMPS", "TANKS", "VALVES", "CONTROLS", "RULES", "PATTERNS", "EMITTERS", "STATUS"):
        if s.get(k):
            raise ValueError(f"Unexpected nonempty [{k}]; segment independence assumption is invalid")
    opts = {" ".join(a[:-1]).upper(): a[-1] for a in s["OPTIONS"] if a[0].upper() != "UNBALANCED"}
    if (
        opts["UNITS"].upper() != "LPS"
        or opts["PRESSURE"].upper() != "METERS"
        or opts["HEADLOSS"].upper() != "D-W"
        or float(opts["DEMAND MULTIPLIER"]) != config["demand_multiplier_original"]
        or float(opts["EMITTER EXPONENT"]) != 0.5
    ):
        raise ValueError("Unexpected model hydraulic configuration")

    junctions = {a[0]: float(a[1]) for a in s["JUNCTIONS"]}
    reservoirs = {a[0]: float(a[1]) for a in s["RESERVOIRS"]}
    demands = {a[0]: float(a[1]) for a in s["DEMANDS"]}
    coordinates = {a[0]: (float(a[1]), float(a[2])) for a in s["COORDINATES"]}

    # Only this exact static model is supported; reject duplicate, unsupported/modified rows.
    if (
        (len(junctions), len(reservoirs), len(s["PIPES"])) != (443, 4, 454)
        or len(s["DEMANDS"]) != len(junctions)
        or any(len(a) != 2 for a in s["DEMANDS"] + s["JUNCTIONS"] + s["RESERVOIRS"])
    ):
        raise ValueError("Unexpected network topology or pattern fields")
    if set(demands) != set(junctions) or set(coordinates) != set(junctions) | set(reservoirs):
        raise ValueError("Demand/coordinate reference mismatch")

    pipes = {
        a[0]: {
            "start": a[1],
            "end": a[2],
            "length_m": float(a[3]),
            "diameter_mm": float(a[4]),
            "roughness_mm": float(a[5]),
            "minor_loss": float(a[6]),
        }
        for a in s["PIPES"]
    }
    if len(pipes) != 454 or any(
        len(a) != 7
        or a[1] not in coordinates
        or a[2] not in coordinates
        or float(a[3]) <= 0
        or float(a[4]) <= 0
        for a in s["PIPES"]
    ):
        raise ValueError("Unexpected pipe attributes")

    graph = defaultdict(list)
    incident = defaultdict(list)
    for pid, p in pipes.items():
        a, b, w = p["start"], p["end"], p["length_m"]
        graph[a].append((b, w))
        graph[b].append((a, w))
        incident[a].append(pid)
        incident[b].append(pid)

    def dist(start: str) -> dict[str, float]:
        dd = {start: 0.0}
        q = [(0.0, start)]
        while q:
            d, u = heapq.heappop(q)
            if d != dd[u]:
                continue
            for v, w in graph[u]:
                nd = d + w
                if nd < dd.get(v, math.inf):
                    dd[v] = nd
                    heapq.heappush(q, (nd, v))
        return dd

    res = sorted(reservoirs)
    distances = {r: dist(r) for r in res}
    group = {n: min(res, key=lambda r: (distances[r].get(n, math.inf), r)) for n in junctions}
    distance = {n: distances[group[n]].get(n, math.inf) for n in junctions}
    if any(not math.isfinite(d) for d in distance.values()):
        raise ValueError("Disconnected junction")

    return dict(
        sections=s,
        junctions=junctions,
        reservoirs=reservoirs,
        demands=demands,
        coordinates=coordinates,
        pipes=pipes,
        incident=incident,
        group=group,
        distance=distance,
        dist=dist,
        res_order=res,
        opts=opts,
    )


def make_patterns(
    net: dict,
    cfg: dict,
    rng: np.random.Generator | None = None,
    stochastic: bool = False,
) -> dict[str, np.ndarray]:
    """Build hourly/15-min agricultural demand multiplier patterns per reservoir group.

    When stochastic=False (audit mode), returns the exact deterministic curves from v1.
    When stochastic=True (dl mode), introduces scenario-specific irrigation variability:
      - random schedule phase shift (±1.0 h),
      - global weather/seasonality scaling (±15%) + daily perturbations (±10%),
      - smooth AR(1) temporal fluctuations (phi=0.92) representing realistic field usage.
    """
    d = cfg["demand_pattern"]
    step = cfg["step_seconds"]
    n_days = int(cfg["duration_days"])
    times = np.arange(0, n_days * 86400, step)
    hours = (times % 86400) / 3600.0
    days = times // 86400
    day_factors_base = np.array(d["day_factors"], dtype=float)
    if len(day_factors_base) < n_days:
        day_factors_base = np.resize(day_factors_base, n_days)

    def pulse(center: float, width: float) -> np.ndarray:
        delta = (hours - center + 12.0) % 24.0 - 12.0
        return np.exp(-0.5 * (delta / width) ** 2)

    if not stochastic:
        out = {}
        for i, r in enumerate(net["res_order"]):
            shift = d["group_shift_hours"][i]
            f = (
                d["night_multiplier"]
                + d["morning_amp"] * pulse(d["morning_center_hour"] + shift, d["morning_width_hours"])
                + d["evening_amp"] * pulse(d["evening_center_hour"] + shift, d["evening_width_hours"])
                + d["midday_amp"] * pulse(13.0 + shift, d["midday_width_hours"])
            )
            f = np.minimum(d["max_multiplier"], f * day_factors_base[days])
            out[r] = np.round(f, 8)
        return out

    if rng is None:
        rng = np.random.default_rng()

    # Global weather/ET0 regime shared across the irrigation perimeter for this scenario
    weather_scale = float(rng.uniform(0.85, 1.15))
    daily_weather = rng.uniform(0.90, 1.10, size=n_days)
    out = {}
    for i, r in enumerate(net["res_order"]):
        shift = float(d["group_shift_hours"][i]) + float(rng.uniform(-1.0, 1.0))
        morning_scale = float(rng.uniform(0.82, 1.18))
        evening_scale = float(rng.uniform(0.82, 1.18))
        midday_scale = float(rng.uniform(0.75, 1.25))
        night_scale = float(rng.uniform(0.85, 1.15))

        f = (
            d["night_multiplier"] * night_scale
            + d["morning_amp"] * morning_scale * pulse(d["morning_center_hour"] + shift, d["morning_width_hours"] * float(rng.uniform(0.85, 1.15)))
            + d["evening_amp"] * evening_scale * pulse(d["evening_center_hour"] + shift, d["evening_width_hours"] * float(rng.uniform(0.85, 1.15)))
            + d["midday_amp"] * midday_scale * pulse(13.0 + shift, d["midday_width_hours"] * float(rng.uniform(0.85, 1.15)))
        )

        # Smooth AR(1) correlated variation so demand changes naturally over time
        ar = np.zeros(len(times), dtype=float)
        phi = 0.92
        eps = rng.normal(0.0, 0.035, size=len(times))
        for t_idx in range(1, len(times)):
            ar[t_idx] = phi * ar[t_idx - 1] + eps[t_idx]

        group_days = day_factors_base[:n_days] * daily_weather * rng.uniform(0.94, 1.06, size=n_days)
        f = f * group_days[days] * weather_scale * (1.0 + ar)
        f = np.clip(f, 0.22, float(d["max_multiplier"]) * 1.10)
        out[r] = np.round(f, 8)
    return out


def make_roughness_multipliers(
    net: dict,
    jitter: float,
    rng: np.random.Generator,
) -> dict[str, float] | None:
    """Create per-pipe Darcy-Weisbach roughness multipliers to simulate Real vs Nominal twin mismatch."""
    if jitter <= 0.0:
        return None
    return {
        pid: float(rng.uniform(1.0 - jitter, 1.0 + jitter))
        for pid in net["pipes"]
    }


def hms(seconds: int | float) -> str:
    h, r = divmod(int(seconds), 3600)
    m, s = divmod(r, 60)
    return f"{h}:{m:02d}:{s:02d}"


def write_model(
    original,
    dest,
    net: dict,
    cfg: dict,
    patterns: dict[str, np.ndarray],
    offset: int,
    duration: int,
    event: dict | None = None,
    demand_model: str = "dda",
    pda_params: dict | None = None,
    roughness_multipliers: dict[str, float] | None = None,
) -> Path:
    """Write a separate EPANET 2.2 INP file.

    - In audit mode (demand_model='dda', roughness_multipliers=None), keeps original geometry
      and roughness strictly untouched and verifies exact equality.
    - In DL mode (demand_model='pda', optional roughness_multipliers), enables EPANET 2.2 PDA
      pressure-driven demands and optionally perturbs pipe roughness to avoid an unrealistically
      perfect digital twin.
    """
    dm = demand_model.lower()
    if dm not in ("dda", "pda"):
        raise ValueError(f"Unsupported demand_model: {demand_model}")

    pda = pda_params or {"minimum_pressure": 0.0, "required_pressure": 20.0, "pressure_exponent": 0.5}
    lines = Path(original).read_text(encoding="latin-1").splitlines()
    out: list[str] = []
    sec: str | None = None
    emitters_written = False
    options_pda_written = False

    emitter_lines = (
        []
        if event is None
        else [f'{event["junction_id"]} {event["coefficient_Lps_per_sqrt_m"]:.12f}']
    )
    new = {
        "DEMANDS": [f'{n} {net["demands"][n]:.6f} G_{net["group"][n]}' for n in net["junctions"]],
        "PATTERNS": [
            f"G_{r} " + " ".join(f"{x:.8f}" for x in seq[j : j + 8])
            for r, seq in patterns.items()
            for j in range(0, len(seq), 8)
        ],
        "EMITTERS": emitter_lines,
        "TIMES": [
            f"DURATION {hms(duration)}",
            f'HYDRAULIC TIMESTEP {hms(cfg["step_seconds"])}',
            "QUALITY TIMESTEP 0:05:00",
            f'REPORT TIMESTEP {hms(cfg["step_seconds"])}',
            "REPORT START 0:00:00",
            f'PATTERN TIMESTEP {hms(cfg["step_seconds"])}',
            f"PATTERN START {hms(offset)}",
            "RULE TIMESTEP 0:05:00",
            "START CLOCKTIME 0:00:00",
            "STATISTIC NONE",
        ],
    }

    def flush_pda_options():
        nonlocal options_pda_written
        if dm == "pda" and not options_pda_written:
            out.append("DEMAND MODEL PDA")
            out.append(f'MINIMUM PRESSURE {float(pda["minimum_pressure"]):.4f}')
            out.append(f'REQUIRED PRESSURE {float(pda["required_pressure"]):.4f}')
            out.append(f'PRESSURE EXPONENT {float(pda["pressure_exponent"]):.4f}')
            options_pda_written = True

    for line in lines:
        st = line.strip()
        if st.startswith("[") and st.endswith("]"):
            if sec == "OPTIONS":
                flush_pda_options()
            next_sec = st[1:-1].upper()
            if next_sec == "END" and not emitters_written and emitter_lines:
                out.append("[EMITTERS]")
                out.extend(emitter_lines)
                out.append("")
                emitters_written = True
            sec = next_sec
            out.append(line)
            if sec in new:
                out.extend(new[sec])
                out.append("")
                if sec == "EMITTERS":
                    emitters_written = True
        elif sec in new:
            continue
        elif sec == "PIPES" and roughness_multipliers is not None and st and not st.startswith(";"):
            parts = line.split(";", 1)[0].split()
            if len(parts) == 7 and parts[0] in roughness_multipliers:
                pid = parts[0]
                new_rough = net["pipes"][pid]["roughness_mm"] * roughness_multipliers[pid]
                parts[5] = f"{new_rough:.8f}"
                out.append(" ".join(parts))
            else:
                out.append(line)
        elif sec == "OPTIONS" and st and not st.startswith(";"):
            parts = st.split()
            key = parts[0].upper()
            two = " ".join(parts[:2]).upper() if len(parts) >= 2 else ""
            if key == "TRIALS":
                out.append(f'TRIALS {cfg["variant_solver"]["trials"]}')
            elif key == "ACCURACY":
                out.append(f'ACCURACY {cfg["variant_solver"]["relative_accuracy"]:.8f}')
            elif key == "UNBALANCED":
                out.append("UNBALANCED STOP")
            elif dm == "pda" and two in ("DEMAND MODEL", "MINIMUM PRESSURE", "REQUIRED PRESSURE", "PRESSURE EXPONENT"):
                continue
            else:
                out.append(line)
        else:
            out.append(line)

    if sec == "OPTIONS":
        flush_pda_options()

    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    header_note = (
        "; SIMULATED Balerma irrigation prototype; "
        f"mode={dm.upper()}, roughness_perturbed={roughness_multipliers is not None}."
    )
    dest.write_text(header_note + "\n" + "\n".join(out) + "\n", encoding="latin-1")

    # Structural verification
    parsed = sections(dest)
    for k in ("JUNCTIONS", "RESERVOIRS", "PUMPS", "TANKS", "VALVES", "COORDINATES"):
        assert parsed.get(k, []) == net["sections"].get(k, []), k
    if roughness_multipliers is None:
        assert parsed["PIPES"] == net["sections"]["PIPES"], "PIPES"
    else:
        assert len(parsed["PIPES"]) == len(net["sections"]["PIPES"]), "PIPES count"
        for new_row, old_row in zip(parsed["PIPES"], net["sections"]["PIPES"]):
            assert new_row[:5] == old_row[:5] and new_row[6:] == old_row[6:], f"Pipe topology changed: {new_row[0]}"
    assert len(parsed["DEMANDS"]) == len(net["junctions"])
    return dest


def select_sensors(net: dict, original_pressure: dict, original_flow: dict, cfg: dict) -> list[dict]:
    sensors: list[dict] = []
    pressure_nodes: list[str] = []
    pipe_ids: list[str] = []

    def addp(node: str, reason: str):
        if node not in pressure_nodes:
            pressure_nodes.append(node)
            sensors.append(
                dict(
                    sensor_id=f"P{len(pressure_nodes):03}",
                    measurement_type="pressure_head",
                    network_element_type="junction",
                    network_element_id=node,
                    unit="mH2O",
                    group=f'G_{net["group"][node]}',
                    x_schematic=net["coordinates"][node][0],
                    y_schematic=net["coordinates"][node][1],
                    start_node="",
                    end_node="",
                    placement_reason=reason,
                    is_virtual="true",
                )
            )

    for r in net["res_order"]:
        cand = [n for n in net["junctions"] if net["group"][n] == r]
        chosen: list[str] = []
        for n, reason in [
            (min(cand, key=lambda n: (net["distance"][n], n)), "closest to assigned reservoir"),
            (max(cand, key=lambda n: (net["distance"][n], n)), "distal junction"),
            (max(cand, key=lambda n: (net["junctions"][n], n)), "high elevation"),
            (min(cand, key=lambda n: (original_pressure[n], n)), "low original pressure head"),
        ]:
            if n not in chosen and len(chosen) < cfg["sensors"]["pressure_per_reservoir_group"]:
                chosen.append(n)
                addp(n, reason)
        while len(chosen) < min(len(cand), cfg["sensors"]["pressure_per_reservoir_group"]):
            distmap = [net["dist"](n) for n in chosen]
            n = max((n for n in cand if n not in chosen), key=lambda n: (min(d[n] for d in distmap), n))
            chosen.append(n)
            addp(n, "greedy graph-distance coverage")

    def addf(pid: str, reason: str):
        if pid in pipe_ids:
            return
        p = net["pipes"][pid]
        a, b = p["start"], p["end"]
        xa, ya = net["coordinates"][a]
        xb, yb = net["coordinates"][b]
        g = net["group"].get(a, a)
        g2 = net["group"].get(b, b)
        pipe_ids.append(pid)
        sensors.append(
            dict(
                sensor_id=f"F{len(pipe_ids):03}",
                measurement_type="signed_flow",
                network_element_type="pipe",
                network_element_id=pid,
                unit="L/s",
                group=f"G_{g}" if g == g2 else f"G_{g}|G_{g2}",
                x_schematic=(xa + xb) / 2.0,
                y_schematic=(ya + yb) / 2.0,
                start_node=a,
                end_node=b,
                placement_reason=reason,
                is_virtual="true",
            )
        )

    for r in net["res_order"]:
        for pid in sorted(net["incident"][r]):
            addf(pid, "reservoir boundary inflow/outflow")
    for r in net["res_order"]:
        cand = [
            p
            for p, d in net["pipes"].items()
            if net["group"].get(d["start"]) == r and net["group"].get(d["end"]) == r and p not in pipe_ids
        ]
        if cand:
            addf(max(cand, key=lambda p: (abs(original_flow[p]), p)), "highest original absolute flow within group")
        cand = [p for p in cand if p not in pipe_ids]
        if cand:
            addf(
                max(
                    cand,
                    key=lambda p: (
                        min(net["distance"][net["pipes"][p]["start"]], net["distance"][net["pipes"][p]["end"]]),
                        p,
                    ),
                ),
                "distal group pipe",
            )
    for pid in sorted(net["pipes"], key=lambda p: (-abs(original_flow[p]), p)):
        if len(pipe_ids) >= cfg["sensors"]["flow_target"]:
            break
        addf(pid, "additional high-flow backbone")

    assert len(pipe_ids) == cfg["sensors"]["flow_target"] and len(pressure_nodes) == 4 * cfg["sensors"]["pressure_per_reservoir_group"]
    return sensors


def select_events(net: dict, sensors: list[dict], cfg: dict, original_pressure: dict) -> list[dict]:
    """Original deterministic 12-event audit suite (4 junctions x 3 severities)."""
    d = cfg["leaks"]
    excluded = {s["network_element_id"] for s in sensors if s["measurement_type"] == "pressure_head"}
    events = []
    for i, r in enumerate(net["res_order"]):
        candidates = [
            n
            for n in net["junctions"]
            if net["group"][n] == r and n not in excluded and net["demands"][n] > 0 and original_pressure[n] > 25
        ]
        if not candidates:
            raise ValueError("No valid non-sensor leak site")
        ordered = sorted(candidates, key=lambda n: (net["distance"][n], n))
        frac = [0.25, 0.55, 0.8, 0.65][i]
        n = ordered[int(frac * (len(ordered) - 1))]
        for j, diam in enumerate(d["orifice_diameters_mm"]):
            start = int(d["start_hours"][i][j] * 3600)
            end = start + int(d["duration_hours"][j] * 3600)
            area = math.pi * (diam / 1000.0) ** 2 / 4.0
            coefficient = d["discharge_coefficient"] * area * math.sqrt(2.0 * d["gravity_m_s2"]) * 1000.0
            assert start % cfg["step_seconds"] == end % cfg["step_seconds"] == 0 and 0 < start < end < cfg["duration_days"] * 86400
            events.append(
                dict(
                    scenario_id=f"S{len(events)+1:03}",
                    event_id=f"E{len(events)+1:03}",
                    junction_id=n,
                    network_element_type="junction",
                    group=f"G_{r}",
                    x_schematic=net["coordinates"][n][0],
                    y_schematic=net["coordinates"][n][1],
                    start_elapsed_s=start,
                    end_elapsed_s=end,
                    duration_s=end - start,
                    orifice_diameter_mm=diam,
                    orifice_area_m2=area,
                    discharge_coefficient=d["discharge_coefficient"],
                    coefficient_Lps_per_sqrt_m=coefficient,
                    emitter_exponent=0.5,
                    leak_type="abrupt",
                    ramp_stages=1,
                    split="audit",
                    representation="simulated junction emitter",
                    is_simulated="true",
                )
            )
    return events


def build_dl_scenario_plan(
    net: dict,
    sensors: list[dict],
    cfg: dict,
    original_pressure: dict,
    n_scenarios: int = 200,
    n_leak_nodes: int = 80,
    normal_ratio: float = 0.20,
    incipient_ratio: float = 0.30,
    diam_range_mm: tuple[float, float] = (8.0, 42.0),
    duration_range_h: tuple[int, int] = (3, 24),
    seed: int = 42,
) -> list[dict]:
    """Generate a large, diverse, anti-leakage scenario plan for Deep Learning (GNN / LSTM).

    Guarantees:
      1. Leak nodes are stratified across all 4 reservoir groups and exclude pressure sensor nodes.
      2. Train (70%) / Val (15%) / Test (15%) split is strictly enforced AT THE JUNCTION LEVEL
         so a junction appearing in Test is NEVER seen during Training.
      3. Includes ~20% pure normal scenarios (no leak) across splits to benchmark False Positive Rate.
      4. Includes both abrupt bursts and incipient (4-stage progressive ramp) leaks.
    """
    rng = np.random.default_rng(seed)
    step = int(cfg["step_seconds"])
    total_s = int(cfg["duration_days"] * 86400)
    d_cfg = cfg["leaks"]
    cd = float(d_cfg["discharge_coefficient"])
    g = float(d_cfg["gravity_m_s2"])

    excluded = {s["network_element_id"] for s in sensors if s["measurement_type"] == "pressure_head"}

    # 1. Stratified selection of candidate leak junctions and strict junction-level Train/Val/Test split
    split_nodes: dict[str, list[str]] = {"train": [], "val": [], "test": []}
    all_candidates_by_res: dict[str, list[str]] = {}
    for r in net["res_order"]:
        cands = sorted(
            n
            for n in net["junctions"]
            if net["group"][n] == r and n not in excluded and net["demands"][n] > 0 and original_pressure[n] > 20.5
        )
        all_candidates_by_res[r] = cands

    if any(len(v) < 3 for v in all_candidates_by_res.values()):
        raise ValueError("Each reservoir group needs at least three eligible junctions")
    total_avail = sum(len(v) for v in all_candidates_by_res.values())
    target_nodes = min(max(12, n_leak_nodes), total_avail)

    for r in net["res_order"]:
        cands = list(all_candidates_by_res[r])
        rng.shuffle(cands)
        k = max(3, int(round(target_nodes * len(cands) / total_avail)))
        k = min(k, len(cands))
        chosen = cands[:k]
        n_val = max(1, int(round(0.15 * k)))
        n_test = max(1, int(round(0.15 * k)))
        n_train = max(1, k - n_val - n_test)
        split_nodes["train"].extend(chosen[:n_train])
        split_nodes["val"].extend(chosen[n_train : n_train + n_val])
        split_nodes["test"].extend(chosen[n_train + n_val : n_train + n_val + n_test])

    assert set(split_nodes["train"]).isdisjoint(split_nodes["val"])
    assert set(split_nodes["train"]).isdisjoint(split_nodes["test"])
    assert set(split_nodes["val"]).isdisjoint(split_nodes["test"])

    n_normal = max(3, int(round(n_scenarios * normal_ratio)))
    n_leaks = max(3, n_scenarios - n_normal)

    def split_counts(total: int) -> dict[str, int]:
        n_v = max(1, int(round(0.15 * total)))
        n_te = max(1, int(round(0.15 * total)))
        n_tr = max(1, total - n_v - n_te)
        return {"train": n_tr, "val": n_v, "test": n_te}

    normal_counts = split_counts(n_normal)
    leak_counts = split_counts(n_leaks)

    scenarios: list[dict] = []
    sc_counter = 0

    for sp in ("train", "val", "test"):
        for _ in range(normal_counts[sp]):
            sid = f"S{sc_counter:04}"
            scenarios.append(
                dict(
                    scenario_id=sid,
                    split=sp,
                    has_leak=False,
                    event=None,
                    seed=int(rng.integers(0, 2**31 - 1)),
                )
            )
            sc_counter += 1

    ev_counter = 1
    for sp in ("train", "val", "test"):
        pool = split_nodes[sp]
        for idx in range(leak_counts[sp]):
            sid = f"S{sc_counter:04}"
            node = pool[idx] if idx < len(pool) else str(rng.choice(pool))
            r = net["group"][node]

            diam = round(float(rng.uniform(diam_range_mm[0], diam_range_mm[1])), 2)
            area = math.pi * (diam / 1000.0) ** 2 / 4.0
            coeff = cd * area * math.sqrt(2.0 * g) * 1000.0

            is_incipient = bool(rng.random() < incipient_ratio)
            min_dur_h = max(4, duration_range_h[0]) if is_incipient else duration_range_h[0]
            dur_h = int(rng.integers(min_dur_h, duration_range_h[1] + 1))
            dur_s = dur_h * 3600

            margin_s = 6 * 3600
            max_start_step = max(margin_s // step + 1, (total_s - margin_s - dur_s) // step)
            start_step = int(rng.integers(margin_s // step, max_start_step))
            start_s = start_step * step
            end_s = start_s + dur_s

            ramp_stages = 4 if is_incipient else 1
            ev = dict(
                scenario_id=sid,
                event_id=f"E{ev_counter:04}",
                junction_id=node,
                network_element_type="junction",
                group=f"G_{r}",
                x_schematic=net["coordinates"][node][0],
                y_schematic=net["coordinates"][node][1],
                start_elapsed_s=start_s,
                end_elapsed_s=end_s,
                duration_s=dur_s,
                orifice_diameter_mm=diam,
                orifice_area_m2=area,
                discharge_coefficient=cd,
                coefficient_Lps_per_sqrt_m=coeff,
                emitter_exponent=0.5,
                leak_type="incipient_ramp" if is_incipient else "abrupt",
                ramp_stages=ramp_stages,
                split=sp,
                representation="simulated junction emitter (PDA)",
                is_simulated="true",
            )
            scenarios.append(
                dict(
                    scenario_id=sid,
                    split=sp,
                    has_leak=True,
                    event=ev,
                    seed=int(rng.integers(0, 2**31 - 1)),
                )
            )
            sc_counter += 1
            ev_counter += 1

    if len(scenarios) != n_scenarios or len({sc["seed"] for sc in scenarios}) != len(scenarios):
        raise ValueError("Invalid scenario count or duplicate scenario seed; choose a different seed/configuration")
    return scenarios


def build_event_segments(
    ev: dict | None,
    end: int,
    step: int,
) -> list[tuple[str, int, int, dict | None]]:
    """Convert an event into non-overlapping EPANET EPS segments.

    For abrupt leaks: before / active / after.
    For incipient leaks (ramp_stages > 1): splits active window into progressive emitter steps
    (e.g. 25%, 50%, 75%, 100% of final orifice area). Mathematically exact on Balerma because
    there are no tanks, pumps, or state-dependent controls.
    """
    if ev is None:
        return [("full", 0, end, None)]

    lo_ev = int(ev["start_elapsed_s"])
    hi_ev = int(ev["end_elapsed_s"])
    stages = int(ev.get("ramp_stages", 1))

    plan: list[tuple[str, int, int, dict | None]] = [("before", 0, lo_ev - step, None)]

    if stages <= 1:
        plan.append(("active", lo_ev, hi_ev - step, ev))
    else:
        total_steps = (hi_ev - lo_ev) // step
        edges = np.linspace(0, total_steps, stages + 1, dtype=int)
        for s_idx in range(stages):
            s_lo = lo_ev + int(edges[s_idx]) * step
            s_hi = lo_ev + int(edges[s_idx + 1]) * step - step
            if s_hi < s_lo:
                continue
            frac = (s_idx + 1) / stages
            stage_ev = dict(
                ev,
                orifice_area_m2=ev["orifice_area_m2"] * frac,
                coefficient_Lps_per_sqrt_m=ev["coefficient_Lps_per_sqrt_m"] * frac,
                ramp_fraction=frac,
            )
            plan.append((f"active_r{s_idx + 1}", s_lo, s_hi, stage_ev))

    plan.append(("after", hi_ev, end, None))
    return plan


def build_graph_arrays(net: dict, sensors: list[dict]) -> dict[str, np.ndarray]:
    """Export nominal Balerma graph structure for PyTorch Geometric (GNN / ST-GNN).

    Uses ONLY nominal Balerma attributes (never perturbed real roughness) to guarantee zero leakage.
    """
    junction_ids = list(net["junctions"].keys())
    reservoir_ids = list(net["reservoirs"].keys())
    node_ids = junction_ids + reservoir_ids
    node_to_idx = {n: i for i, n in enumerate(node_ids)}

    node_features = np.zeros((len(node_ids), 5), dtype=np.float32)
    for i, n in enumerate(junction_ids):
        x, y = net["coordinates"][n]
        node_features[i] = [net["junctions"][n], net["demands"][n], x, y, 0.0]
    for offset_i, r in enumerate(reservoir_ids):
        i = len(junction_ids) + offset_i
        x, y = net["coordinates"][r]
        node_features[i] = [net["reservoirs"][r], 0.0, x, y, 1.0]

    src_list, dst_list, attr_list = [], [], []
    for p in net["pipes"].values():
        u = node_to_idx[p["start"]]
        v = node_to_idx[p["end"]]
        feat = [p["length_m"], p["diameter_mm"], p["roughness_mm"]]
        src_list.extend([u, v])
        dst_list.extend([v, u])
        attr_list.extend([feat, feat])

    sensor_node_idx = np.array(
        [
            node_to_idx[s["network_element_id"]] if s["measurement_type"] == "pressure_head" else -1
            for s in sensors
        ],
        dtype=np.int32,
    )

    # Stable pipe-to-edge mapping for flow sensors; each pipe has forward and reverse edges.
    pipe_ids = list(net["pipes"].keys())
    pipe_to_index = {pid: i for i, pid in enumerate(pipe_ids)}
    sensor_edge_idx = np.array([2 * pipe_to_index[s["network_element_id"]] if s["measurement_type"] == "signed_flow" else -1 for s in sensors], dtype=np.int64)
    return {
        "pipe_ids": np.array(pipe_ids),
        "edge_pipe_ids": np.repeat(np.array(pipe_ids), 2),
        "edge_direction": np.tile(np.array([1, -1], dtype=np.int8), len(pipe_ids)),
        "sensor_edge_idx": sensor_edge_idx,
        "node_ids": np.array(node_ids),
        "junction_ids": np.array(junction_ids),
        "res_order": np.array(net["res_order"]),
        "node_features": node_features,
        "node_feature_names": np.array(["elevation_or_head_m", "base_demand_Lps", "x", "y", "is_reservoir"]),
        "edge_index": np.array([src_list, dst_list], dtype=np.int64),
        "edge_attr": np.array(attr_list, dtype=np.float32),
        "edge_attr_names": np.array(["length_m", "diameter_mm", "roughness_mm"]),
        "sensor_node_idx": sensor_node_idx,
    }
