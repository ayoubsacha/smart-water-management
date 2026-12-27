"""Check extracted CSVs for exact repeated records using bounded disk buckets.

Preserves the first record if the publisher included any exact duplicate; the original ZIP
is unchanged. Separately inspect the first-party 2017 TIFF without GDAL/Pillow limitations.
"""
import csv, hashlib, json, math, pathlib, struct, tempfile
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parents[1]
AUDIT = ROOT / 'sources' / 'local_audit.json'

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for x in iter(lambda:f.read(1024*1024),b''):h.update(x)
    return h.hexdigest()

def exact_duplicates(path, expected):
    # CSVs here have no embedded record newlines: verify before treating each line as a record.
    with tempfile.TemporaryDirectory() as temp:
        paths=[pathlib.Path(temp)/str(i) for i in range(64)]
        files=[p.open('wb') for p in paths]
        n=0
        try:
            with path.open('rb') as src:
                head=src.readline()
                for n,line in enumerate(src,1):
                    raw=line.rstrip(b'\r\n')
                    if not raw: raise ValueError(f'Blank line in {path}')
                    bucket=hashlib.blake2b(raw,digest_size=1).digest()[0]%64
                    files[bucket].write(str(n).encode()+b'\t'+line)
        finally:
            for f in files:f.close()
        if n!=expected: raise ValueError(f'CSV records != physical lines for {path}')
        duplicates=set()
        for bucket in paths:
            seen=set()
            with bucket.open('rb') as f:
                for line in f:
                    idx,raw=line.rstrip(b'\r\n').split(b'\t',1)
                    if raw in seen:duplicates.add(int(idx))
                    else:seen.add(raw)
        if duplicates:
            tmp=path.with_suffix('.tmp')
            with path.open('rb') as src,tmp.open('wb') as dst:
                dst.write(src.readline())
                for i,line in enumerate(src,1):
                    if i not in duplicates:dst.write(line)
            tmp.replace(path)
        return len(duplicates)

def tiff_metadata(path):
    # Read classic TIFF IFD and PackBits-compressed Float64 tile data directly.
    import numpy as np
    typ={1:('B',1),2:('c',1),3:('H',2),4:('I',4),11:('f',4),12:('d',8)}
    with path.open('rb') as f:
        header=f.read(8); order='<' if header[:2]==b'II' else '>'
        assert struct.unpack(order+'H',header[2:4])[0]==42
        f.seek(struct.unpack(order+'I',header[4:8])[0]); n=struct.unpack(order+'H',f.read(2))[0]; tags={}
        for i in range(n):
            tag,t,c=struct.unpack(order+'HHI',f.read(8)); b=f.read(4); back=f.tell()
            if t not in typ:continue
            fmt,s=typ[t]; size=c*s
            if size>4:f.seek(struct.unpack(order+'I',b)[0]); data=f.read(size); f.seek(back)
            else:data=b[:size]
            tags[tag]=data.decode('utf-8','replace').rstrip('\x00') if t==2 else struct.unpack(order+str(c)+fmt,data)
        next_ifd=struct.unpack(order+'I',f.read(4))[0]
        assert next_ifd==0 and tags[258]==(64,) and tags[339]==(3,) and tags[259]==(32773,)
        width,height,tw,th=(tags[k][0] for k in [256,257,322,323]); tiles_across=math.ceil(width/tw)
        def unpackbits(buf):
            out=bytearray(); i=0
            while i<len(buf):
                a=buf[i];i+=1
                if a<=127:out.extend(buf[i:i+a+1]);i+=a+1
                elif a>=129:out.extend(bytes([buf[i]])*(257-a));i+=1
            return out
        values=Counter(); vmin=math.inf; vmax=-math.inf
        for tile,(offset,count) in enumerate(zip(tags[324],tags[325])):
            f.seek(offset); raw=unpackbits(f.read(count)); arr=np.frombuffer(raw,dtype=order+'f8').reshape(th,tw)
            x=(tile%tiles_across)*tw; y=(tile//tiles_across)*th
            arr=arr[:min(th,height-y),:min(tw,width-x)]
            finite=np.isfinite(arr)
            values['finite']+=int(finite.sum());values['nan']+=int(np.isnan(arr).sum());values['infinite']+=int(np.isinf(arr).sum());values['zero']+=int((arr==0).sum())
            if finite.any():vmin=min(vmin,float(arr[finite].min()));vmax=max(vmax,float(arr[finite].max()))
    md5=hashlib.md5(path.read_bytes()).hexdigest(); assert md5=='b05541cc539ee0381a2f2a7482361ff9'
    return {'path':path.relative_to(ROOT).as_posix(),'bytes':path.stat().st_size,'md5':md5,'sha256':sha(path),'publisher_md5_match':True,
            'width':width,'height':height,'bands':tags[277][0],'pixel_count':width*height,'dtype':'float64','tile_size':[tw,th],
            'compression':'PackBits','pixel_scale_m':tags[33550][:2],'tiepoint':tags[33922],'geokeys':tags[34735],
            'crs':'EPSG:32629','no_data_tag':tags.get(42113),'value_counts':dict(values),'finite_min':vmin,'finite_max':vmax,
            'units_and_temporal_aggregation':'Not specified in GeoTIFF tags; source describes daily model, file is a single-band annual-named raster. Do not treat as daily observations.'}

def main():
    a=json.loads(AUDIT.read_text(encoding='utf-8'))
    for f in a['files']:
        if 'delivered_path' not in f:continue
        p=ROOT/f['delivered_path']; d=exact_duplicates(p,f['delivered_rows']); f['exact_duplicate_rows_removed']=d
        f['delivered_rows']-=d; assert f['delivered_rows']>=2000
        with p.open('r',encoding='utf-8-sig',newline='') as stream:
            r=csv.reader(stream); header=next(r); count=sum(1 for row in r if row)
        assert count==f['delivered_rows'] and header==f['fields']
        f['delivered_bytes']=p.stat().st_size;f['sha256']=sha(p)
        if d:f['status']='exact repeated source rows removed; original retained in ZIP'
        print(p.name, f['delivered_rows'], 'exact duplicates removed',d,flush=True)
    a['doukkala_raster']=tiff_metadata(ROOT/'irrigation_demand'/'doukkala'/'festfao_irr_2017.tif')
    AUDIT.write_text(json.dumps(a,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps(a['doukkala_raster'],indent=2),flush=True)

if __name__=='__main__':main()
