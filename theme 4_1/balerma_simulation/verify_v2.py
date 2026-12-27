"""Independent structural verification of a completed V2 run (no training)."""
from __future__ import annotations
import argparse, csv, hashlib, json, math
from pathlib import Path
from collections import Counter
from datetime import datetime, timedelta
import numpy as np

def sha(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for x in iter(lambda:f.read(1024*1024), b""):
            h.update(x)
    return h.hexdigest()

def csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def run_verify(out: Path):
    out=out.resolve()
    summary=json.loads((out/"run_summary.json").read_text(encoding="utf-8-sig"))
    design=json.loads((out/"scenario_design.json").read_text(encoding="utf-8-sig"))
    status=csv_rows(out/"scenario_quality.csv")
    checks={}
    def check(k,v):
        checks[k]=bool(v)
    check("run_is_dl_simulated",summary.get("mode")=="dl" and summary.get("simulation_start_is_historical") is False)
    planned=design["scenario_plan"]
    check("plan_matches_status",len(planned)==summary["planned_scenarios"]==len(status) and
          set(s["scenario_id"] for s in planned)==set(s["scenario_id"] for s in status) and
          len({s["scenario_id"] for s in status})==len(status))
    good={s["scenario_id"] for s in status if s["status"]=="PASS"}
    failed=[s for s in status if s["status"]!="PASS"]
    plan_by_id={s["scenario_id"]:s for s in planned}
    meta=csv_rows(out/"sensor_metadata.csv")
    check("sensor_metadata_unique",len(meta)==40 and len({s["sensor_id"] for s in meta})==40)
    check("original_model_checksum",sha(out/"models/Balerma_original.inp")==summary["source_sha256_before_and_after"])
    with np.load(out/"balerma_dl_dataset.npz",allow_pickle=False) as z:
        x=z["X_clean"]; noisy=z["X_noisy"]; act=z["y_active"]; flow=z["y_leak_flow"]; has=z["y_has_leak"]
        node=z["y_node_idx"]; group=z["y_group_idx"]; inc=z["y_is_incipient"]
        ids=z["scenario_ids"].astype(str); splits=z["splits"].astype(str); times=z["times"]
        sids=z["sensor_ids"].astype(str); types=z["sensor_types"].astype(str); elements=z["sensor_element_ids"].astype(str)
        junction_ids=z["junction_ids"].astype(str); pipe_ids=z["pipe_ids"].astype(str)
        n,t,k=x.shape
        check("accepted_ids",set(ids)==good and len(set(ids))==n==summary["successful_scenarios"]==len(good))
        check("tensor_shapes",x.shape==noisy.shape==(n,t,40) and act.shape==flow.shape==(n,t) and
              all(a.shape==(n,) for a in (has,node,group,inc,splits,ids)))
        check("finite_values",all(np.isfinite(a).all() for a in (x,noisy,flow)))
        step=900
        check("report_grid_7days_15min",np.array_equal(times,np.arange(0,7*86400+1,step)))
        check("sensor_mapping",list(sids)==[s["sensor_id"] for s in meta] and
              list(types)==[s["measurement_type"] for s in meta] and list(elements)==[s["network_element_id"] for s in meta])
        pm=types=="pressure_head"; fm=types=="signed_flow"
        check("24_pressure_16_flow",pm.sum()==24 and fm.sum()==16 and all(s["unit"]==("mH2O" if pm[i] else "L/s") for i,s in enumerate(meta)))
        check("active_binary_and_flow",np.isin(act,[0,1]).all() and np.isin(has,[0,1]).all() and
              (flow>=0).all() and np.array_equal(act.astype(bool),flow>0))
        check("has_leak_consistent",np.array_equal(has.astype(bool),act.any(axis=1)))
        check("labels_normal",np.all(node[has==0]==-1) and np.all(group[has==0]==-1) and np.all(inc[has==0]==0))
        check("labels_locations",np.all((node[has==1]>=0)&(node[has==1]<len(junction_ids))) and np.all((group[has==1]>=0)&(group[has==1]<4)))
        check("plan_matches_tensors",all(plan_by_id[sid]["split"]==sp and bool(plan_by_id[sid]["has_leak"])==bool(h)
             and (not h or plan_by_id[sid]["event"]["junction_id"]==junction_ids[ni])
             for sid,sp,h,ni in zip(ids,splits,has,node)))
        valid_windows=True
        for i,sid in enumerate(ids):
            ev=plan_by_id[sid]["event"]
            expected=((times>=ev["start_elapsed_s"])&(times<ev["end_elapsed_s"])) if ev else np.zeros(t,dtype=bool)
            valid_windows &= np.array_equal(act[i].astype(bool),expected)
        check("active_windows_match_plan",valid_windows)
        split_names=("train","val","test")
        split_nodes={s:set(node[(splits==s)&(has==1)].tolist()) for s in split_names}
        check("junction_holdout",all(split_nodes[a].isdisjoint(split_nodes[b]) for i,a in enumerate(split_names) for b in split_names[i+1:]))
        split_counts={s:{"scenarios":int(np.sum(splits==s)),"normal":int(np.sum((splits==s)&(has==0))),
                         "leak":int(np.sum((splits==s)&(has==1))),"distinct_leak_junctions":len(split_nodes[s]),
                         "positive_timesteps":int(act[splits==s].sum()),"timesteps":int(np.sum(splits==s))*t}
                       for s in split_names}
        check("each_split_contains_both_classes",all(r["normal"]>0 and r["leak"]>0 for r in split_counts.values()))
        ei=z["edge_index"]; se=z["sensor_edge_idx"]; sn=z["sensor_node_idx"]; nd=z["node_ids"].astype(str)
        edir=z["edge_direction"]; ep=z["edge_pipe_ids"].astype(str)
        check("graph_structure",len(nd)==447 and len(pipe_ids)==454 and ei.shape==(2,908) and
              np.all((ei>=0)&(ei<len(nd))) and z["edge_attr"].shape==(908,3) and z["node_features"].shape==(447,5))
        check("sensor_graph_mapping",np.all(sn[fm]==-1) and np.all(se[pm]==-1) and
              np.all((sn[pm]>=0)&(sn[pm]<447)) and np.all((se[fm]>=0)&(se[fm]<908)) and
              np.array_equal(nd[sn[pm]],elements[pm]) and np.array_equal(ep[se[fm]],elements[fm]) and np.all(edir[se[fm]]==1))
        check("summary_tensor_count",summary["rows"]==n*t*k)
        check("npz_hash",sha(out/"balerma_dl_dataset.npz")==summary["dl_dataset_npz_sha256"])
        with np.load(out/"scenario_inputs.npz",allow_pickle=False) as inp:
            ipids=inp["scenario_ids"].astype(str)
            multip=inp["demand_pattern_multipliers"]
            check("input_patterns_reproducibility",len(ipids)==len(planned) and set(ipids)==set(plan_by_id) and
                  multip.shape==(len(planned),4,t-1) and np.isfinite(multip).all() and (multip>0).all() and
                  np.array_equal(inp["pattern_elapsed_seconds"],times[:-1]) and
                  np.array_equal(inp["pipe_ids"].astype(str),pipe_ids) and
                  all(int(seed)==plan_by_id[sid]["seed"] for sid,seed in zip(ipids,inp["seeds"])))
        # Read full CSV sequentially, verify the complete key grid and value correspondence.
        csv_counts={}
        for filename,arr in [("sensor_readings.csv",x),("sensor_readings_noisy.csv",noisy)]:
            path=out/filename
            if not path.exists():
                csv_counts[filename]="not exported"
                continue
            start=datetime.fromisoformat(csv_rows(out/"demand_patterns.csv")[0]["timestamp_utc"].replace("Z","+00:00"))
            ts=[(start+timedelta(seconds=int(v))).isoformat().replace("+00:00","Z") for v in times]
            expected_n=n*t*k; ct=0; valid=True
            with path.open(encoding="utf-8-sig",newline="") as f:
                reader=csv.DictReader(f)
                for row in reader:
                    if ct>=expected_n:
                        valid=False; ct+=1; continue
                    i,rem=divmod(ct,t*k); j,h=divmod(rem,k)
                    ok=(row["scenario_id"]==ids[i] and row["sensor_id"]==sids[h] and
                        row["timestamp_utc"]==ts[j] and int(row["elapsed_seconds"])==times[j] and
                        row["network_element_id"]==elements[h] and row["measurement_type"]==types[h] and
                        row["unit"]==meta[h]["unit"] and row["is_simulated"].lower()=="true" and
                        math.isclose(float(row["value"]),float(arr[i,j,h]),rel_tol=8e-8,abs_tol=1e-6))
                    valid &= ok
                    ct+=1
            check(filename+"_full_grid_and_values",valid and ct==expected_n)
            csv_counts[filename]=ct
        # Audit complete time-series keys without assuming row ordering.
        for rel in ("ground_truth/leak_flow_timeseries.csv","reports/hydraulic_quality_timeseries.csv"):
            path=out/rel
            seen=set(); ok=True; ids_idx={sid:i for i,sid in enumerate(ids)}
            with path.open(encoding="utf-8-sig",newline="") as f:
                for row in csv.DictReader(f):
                    key=(row["scenario_id"],int(row["elapsed_seconds"]))
                    if key in seen or key[0] not in good or key[1]%step or not 0<=key[1]<=times[-1]:
                        ok=False
                    seen.add(key)
                    if rel.startswith("ground_truth") and key[0] in ids_idx and key[1]%step==0 and 0<=key[1]<=times[-1]:
                        i=ids_idx[key[0]]; j=key[1]//step
                        ok &= ((row["is_leak_active"].lower()=="true")==bool(act[i,j]) and
                               math.isclose(float(row["actual_leak_flow_Lps"]),float(flow[i,j]),rel_tol=8e-8,abs_tol=1e-6))
            check(rel+"_complete",ok and len(seen)==n*t)
        ranges={"pressure_clean_mH2O":[float(x[:,:,pm].min()),float(x[:,:,pm].max())],
                "flow_clean_Lps":[float(x[:,:,fm].min()),float(x[:,:,fm].max())],
                "pressure_noisy_mH2O":[float(noisy[:,:,pm].min()),float(noisy[:,:,pm].max())],
                "flow_noisy_Lps":[float(noisy[:,:,fm].min()),float(noisy[:,:,fm].max())],
                "negative_signed_flow_rows_clean":int((x[:,:,fm]<0).sum()),
                "active_positive_timesteps":int(act.sum())}
        outcome="FAIL" if not all(checks.values()) else ("PASS_SUCCESSFUL_SCENARIOS_ONLY" if failed else "PASS")
        result={"status":outcome,"all_checks_pass":all(checks.values()),"checks":checks,
                "planned_scenarios":len(planned),"successful_scenarios":n,"failed_scenarios":len(failed),
                "failure_details":failed,"tensor_shape":[n,t,k],"actual_sensor_observations":n*t*k,
                "csv_actual_rows":csv_counts,"split_counts":split_counts,"ranges":ranges,"is_simulated":True,
                "no_real_detection_validation":True,"tensor_sha256":sha(out/"balerma_dl_dataset.npz")}
    (out/"verification_v2.json").write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    lines=["# Rapport de vérification — simulation Balerma V2","",
           f"Statut : **{result['status']}** (contrôles structurels et hydrauliques enregistrés par EPANET, pas validation terrain).",
           "",f"- Scénarios prévus : {result['planned_scenarios']}",
           f"- Scénarios réussis : {n}",f"- Scénarios échoués : {len(failed)}",
           f"- Tensor : {n} × {t} × {k}",f"- Observations de capteurs simulées : {n*t*k:,}",
           f"- Lignes CSV vérifiées : {csv_counts}","",
           "## Découpage", "| Split | Cas | Normaux | Fuites | Jonctions de fuite | Instants actifs |","|---|---:|---:|---:|---:|---:|"]
    for sp,v in split_counts.items():
        lines.append(f"| {sp} | {v['scenarios']} | {v['normal']} | {v['leak']} | {v['distinct_leak_junctions']} | {v['positive_timesteps']} |")
    lines.extend(["","## Plages numériques", *[f"- {k}: {v}" for k,v in ranges.items()],
                  "","## Contrôles", *[f"- {k}: {'PASS' if v else 'FAIL'}" for k,v in checks.items()],
                  "","## Scénarios échoués (non livrés comme mesures valides)", *[f"- {v['scenario_id']}: {v.get('error','')}" for v in failed],
                  "","Aucun algorithme de détection ou système temps réel n’a été entraîné ou validé. Toutes les mesures et fuites sont SIMULÉES."])
    (out/"REPORT_V2.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    args=p.parse_args()
    result=run_verify(args.out)
    raise SystemExit(0 if result["all_checks_pass"] else 1)
