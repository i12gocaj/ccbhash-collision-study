"""Contraste de la evidencia pública 1.4.1 sobre Windows 11 ARM."""
from common import *
import struct, subprocess, shutil, zipfile, platform, ctypes
from concurrent.futures import ThreadPoolExecutor
from run_controlled import worker
from compat import compatible_api

mode=os.environ['MODE']
dst=ROOT/'evidence'
res=ROOT/'study/results'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def machine(p):
    with p.open('rb') as f:
        f.seek(60)
        f.seek(struct.unpack('<I',f.read(4))[0])
        assert f.read(4)==b'PE\0\0'
        return struct.unpack('<H',f.read(2))[0]
def read(p):return json.loads(p.read_bytes())

import collections
version={'arm64':'6.0.4-arm','x64':'6.0.4','anterior':'5.8.8'}[mode]
ref='5.8.8' if mode=='anterior' else '6.0.4-wasi'
expected=0xaa64 if mode=='arm64' else 0x8664
radare=configure_radare(version)
assert machine(Path(sys.executable))==machine(radare)==expected
assert Path(shutil.which('radare2.exe')).samefile(radare)
def trial(file):
    reference=read(res/'integration'/ref/(file.stem+'.json'))
    assert sha(file)==reference['file_sha256']
    h=reference['api_signatures']
    assert list(h)==['entry0'] and len(h['entry0'])==13
    assert compatible_api(file,version)==compatible_api(file,version,True)[0]==h
    # Registrar las excepciones incluso cuando la API las gestiona internamente.
    events=[]
    def trace(frame,event,args):
        if frame.f_globals is not ccb.__dict__:return None
        if event=='exception':
            typ,ex,tb=args
            row=dict(func=frame.f_code.co_name,line=frame.f_lineno,kind=typ.__name__)
            if typ is KeyError:
                row['key']=str(ex.args[0])
                if row['key']=='offset':
                    fn=frame.f_locals['function']
                    row['has_addr']='addr' in fn
                    row['has_offset']='offset' in fn
                if row['key']=='regpvars':
                    fn=frame.f_locals['finf'][0]
                    row['has_regvars']='regvars' in fn
                    row['has_regpvars']='regpvars' in fn
            events.append(row)
        return trace
    sys.settrace(trace)
    try:
        try:
            direct=worker(file,version,native=True)
            out='empty' if direct['signatures']=={} else 'nonempty'
        except KeyError as e:
            out='KeyError:'+str(e.args[0])
    finally:sys.settrace(None)
    return dict(name=file.name,sha=sha(file),adapted=digest(h),direct=out,events=events)
def launch(file):
    result=subprocess.run([sys.executable,'-X','utf8',__file__,file.name],capture_output=True,timeout=60)
    if result.returncode:
        print(result.stderr.decode('utf8',errors='replace')[-1200:],flush=True)
        raise RuntimeError(file.name)
    return read(ROOT/'check'/(file.stem+'.json'))
if __name__=='__main__':
    data=ROOT/'study/data/controlled'
    if len(sys.argv)==2:
        file=data/sys.argv[1]
        dump(ROOT/'check'/(file.stem+'.json'),trial(file))
    else:
        files=sorted(data.glob('*.exe'))
        assert len(files)==256
        with ThreadPoolExecutor(max_workers=4) as executor:
            rows=list(executor.map(launch,files))
        counts=collections.Counter(r['direct'] for r in rows)
        report=dict(mode=mode,version=version,radare=sha(radare),source=sha(SOURCE),arch=expected,
                    python=sys.version,interpreter=sha(Path(sys.executable)),adapted_calls=2*len(rows),
                    unadapted=dict(counts),rows=rows)
        dump(dst/'formato.json',report)
        print(counts,rows[0],flush=True)
        assert all(r['events'] for r in rows if r['direct']!='nonempty')
