"""Verify original Mendeley v2 ZIP, audit CSVs with bounded streaming, extract selected tables.

This does not create observations or inflate row counts. Source-only views and small CSVs
stay in the unchanged ZIP. All extracted CSVs preserve publisher bytes; no rows are added.
"""
import collections
import csv
import hashlib
import io
import json
import pathlib
import shutil
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / 'sources' / 'arnesano_mendeley_v2.zip'

def sha256(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()

def scan(z, item):
    """CSV records, not physical lines; inspect each record with no whole-file read."""
    with z.open(item) as buf, io.TextIOWrapper(buf, encoding='utf-8-sig', newline='') as stream:
        reader = csv.reader(stream)
        fields = next(reader)
        missing = [0] * len(fields)
        date_idx = [i for i, field in enumerate(fields) if field in {'time', 'ts', 'measurement_date', 'start', 'end'}]
        date_bounds = {fields[i]: [None, None] for i in date_idx}
        raw_idx = fields.index('is_raw') if 'is_raw' in fields else None
        device_idx = fields.index('fk_iot_node') if 'fk_iot_node' in fields else None
        ids = collections.Counter()
        observed = collections.Counter()
        malformed = blank = count = 0
        for row in reader:
            if not row or all(not x.strip() for x in row):
                blank += 1
                continue
            count += 1
            if len(row) != len(fields):
                malformed += 1
                continue
            for i, value in enumerate(row):
                if not value.strip(): missing[i] += 1
            for i in date_idx:
                value = row[i]
                if value:
                    bounds = date_bounds[fields[i]]
                    if bounds[0] is None or value < bounds[0]: bounds[0] = value
                    if bounds[1] is None or value > bounds[1]: bounds[1] = value
            if raw_idx is not None: observed[row[raw_idx]] += 1
            if device_idx is not None: ids[row[device_idx]] += 1
        return {'archive_member': item.filename, 'source_bytes': item.file_size,
                'source_rows': count, 'blank_records': blank, 'malformed_records': malformed,
                'fields': fields, 'missing_empty_cells': dict(zip(fields, missing)),
                'date_bounds_local': date_bounds, 'is_raw_values': dict(observed),
                'device_counts': dict(ids)}

def destination(name):
    p = pathlib.PurePosixPath(name)
    if p.name == 'MEASUREMENT_all.csv' or p.name == 'raw_actuators.csv':
        return ROOT / 'sensor_data' / 'arnesano' / p.name
    if '/merged/' in name:
        return ROOT / 'irrigation_demand' / 'arnesano' / p.name
    if '/preprocessed/' in name:
        return ROOT / 'irrigation_demand' / 'arnesano' / 'preprocessed' / p.name
    return None

def verify_extracted(p, expected):
    with p.open('r', encoding='utf-8-sig', newline='') as f:
        r = csv.reader(f); fields = next(r)
        rows = sum(1 for row in r if row and any(x.strip() for x in row))
    if rows != expected['source_rows'] or fields != expected['fields']:
        raise ValueError(f'Extraction mismatch: {p}')
    if p.stat().st_size != expected['source_bytes']:
        raise ValueError(f'Byte count mismatch: {p}')
    return rows

def audit_network():
    p = ROOT / 'network_models' / 'Balerma.inp'
    sections = collections.defaultdict(list)
    key = None
    for line in p.read_text(encoding='latin1').splitlines():
        line = line.split(';', 1)[0].strip()
        if not line: continue
        if line.startswith('['): key = line[1:-1]
        elif key: sections[key].append(line.split())
    junc = sections['JUNCTIONS']; reservoirs = sections['RESERVOIRS']; pipes = sections['PIPES']; demands = sections['DEMANDS']
    node_ids = {x[0] for x in junc + reservoirs}
    coord_ids = {x[0] for x in sections['COORDINATES']}
    demand_ids = {x[0] for x in demands}
    def span(rows, i):
        values = [float(x[i]) for x in rows]
        return [min(values), max(values)]
    return {'path': str(p.relative_to(ROOT)), 'bytes': p.stat().st_size, 'sha256': sha256(p),
            'sections': {k: len(v) for k,v in sections.items()},
            'assets': {'junctions':len(junc),'reservoirs':len(reservoirs),'pipes':len(pipes),
                       'pumps':len(sections['PUMPS']),'valves':len(sections['VALVES']),'tanks':len(sections['TANKS'])},
            'missing_pipe_endpoints': sorted({x for row in pipes for x in row[1:3]}-node_ids),
            'missing_coordinates': sorted(node_ids-coord_ids), 'unmatched_demand_nodes': sorted(demand_ids-node_ids),
            'junction_elevation_m': span(junc,1), 'reservoir_head_m': span(reservoirs,1),
            'length_m': span(pipes,3),'total_pipe_length_m': sum(float(x[3]) for x in pipes),
            'diameter_mm': span(pipes,4),'darcy_weisbach_roughness_mm':span(pipes,5),
            'base_demand_Lps':span(demands,1),'total_base_demand_Lps':sum(float(x[1]) for x in demands),
            'times': sections['TIMES'], 'options':sections['OPTIONS']}

def main():
    report = {'archive': str(ARCHIVE.relative_to(ROOT)), 'archive_bytes': ARCHIVE.stat().st_size,
              'archive_sha256': sha256(ARCHIVE), 'files': [], 'network': audit_network()}
    with zipfile.ZipFile(ARCHIVE) as z:
        for item in z.infolist():
            if not item.filename.lower().endswith('.csv'): continue
            entry = scan(z,item)
            name = pathlib.PurePosixPath(item.filename).name
            target = destination(item.filename)
            if entry['source_rows'] < 2000:
                entry['status'] = 'small-file exception; original archive only'
            elif target is None:
                entry['status'] = 'source-only overlapping/alternate view; preserved in original archive'
            elif entry['malformed_records']:
                entry['status'] = 'withheld: inconsistent column count'
            else:
                target.parent.mkdir(parents=True,exist_ok=True)
                with z.open(item) as src, target.open('wb') as dst:
                    shutil.copyfileobj(src,dst,1024*1024)
                entry['delivered_rows'] = verify_extracted(target,entry)
                entry['delivered_bytes'] = target.stat().st_size
                entry['delivered_path'] = target.relative_to(ROOT).as_posix()
                entry['sha256'] = sha256(target)
                entry['status'] = 'extracted unchanged, verified row count and bytes'
            report['files'].append(entry)
            print(f"{name}: {entry['source_rows']:,} - {entry['status']}", flush=True)
        for item in z.infolist():
            p = pathlib.PurePosixPath(item.filename)
            if p.name in {'README.md','DATA_DICTIONARY.md'} and len(p.parts)==2:
                target = ROOT/'sources'/'arnesano_documentation'/p.name
                target.parent.mkdir(parents=True,exist_ok=True)
                with z.open(item) as src,target.open('wb') as dst: shutil.copyfileobj(src,dst)
    (ROOT/'sources'/'local_audit.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')

if __name__ == '__main__': main()
