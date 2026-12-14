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

def summary(data):
    rows=[]
    for r in data['records']:
        v=[r.get(k) for k in ('name','status','features','signature','signature_4bytes','signature_8bytes')]
        if r['status']=='ok':
            assert all(i is not None for i in v)
            code=r['raw_code'][0]['blocks']
            v.append([[b.get('offset',b.get('addr')),[op.get('bytes') for op in b['ops']]] for b in code])
        rows.append(digest(v))
    return sorted(rows)

def compare(file,prior):
    assert file.name==prior['file'] and sha(file)==prior['file_sha256']
    actual=worker(file,version)
    a=summary(actual)
    b=summary(prior)
    return dict(file=file.name,sha256=sha(file),filas=len(a),esperadas=len(b),iguales=a==b,
                digest=digest(a),referencia=digest(b),incluidas=sum(x['status']=='ok' for x in actual['records']))

def controls():
    files=[]
    location=res/('fresh_corpus_6.0.4-wasi' if mode=='arm64' else 'fresh_corpus')/'raw'
    folder=ROOT/'fixtures'
    folder.mkdir(exist_ok=True)
    for name in sorted(location.glob('*.json')):
        prior=read(name)
        file=folder/prior['file']
        assert file.parent==folder
        url='https://raw.githubusercontent.com/valbucci/binrankbench/6cfda141e0d8ce76d58f1c5e8fc9969b4ba8d8a3/tests/test_data/binaries/'+file.name
        subprocess.run(['curl.exe','--retry','4','-fsSL',url,'-o',str(file)],check=True)
        files.append((file,prior))
    assert len(files)==4
    adv=read(res/'adversarial'/(ref+'_raw.json'))
    for stem,prior in sorted(adv.items()):
        files.append((ROOT/'study/data/adversarial'/(stem+'.exe'),prior))
    assert len(files)==11
    if mode=='arm64':
        for name in sorted((res/'compiled').glob('*.raw.json')):
            prior=read(name)
            files.append((ROOT/'study/data/compiled'/prior['file'],prior))
        assert len(files)==31
    global version
    results=[]
    for f,prior in files:
        r=compare(f,prior)
        results.append(r)
        if not r['iguales']:
            sample=worker(f,version)
            assert digest(summary(sample))==r['digest']
            dump(dst/(f.name+'.captura.json'),sample)
    dump(dst/'nativo.json',results)
    runtime=next((ROOT/'deps/wasmtime').rglob('_wasmtime.dll'),None) or next((ROOT/'deps/wasmtime').rglob('*.dll'))
    assert machine(runtime)==0xaa64
    evidence['wasmtime_sha256']=sha(runtime)
    for args in (['study/prepare_wasi.py'],['study/wasi_launcher.py','--compile']):
        subprocess.run([sys.executable,*args],check=True)
    evidence['wasm']=read(res/'runtime_resolution.json')
    assert evidence['wasm']['host_export_wasm_sha256']=='7548791b153b8c36cb752941a93af4ee0e35f79cef3b650c0bce3b9197738f9b'
    version='6.0.4-wasi'
    repeated=[]
    for f,prior in files:
        r=compare(f,prior)
        print(r,flush=True)
        repeated.append(r)
        dump(dst/'wasi.json',repeated)
        if not r['iguales']:
            dump(dst/(f.name+'.wasi.json'),worker(f,version))
    assert all(r['iguales'] for r in repeated)
    evidence.update(archivos=len(repeated),filas=sum(r['filas'] for r in repeated),incluidas=sum(r['incluidas'] for r in repeated))
    dump(dst/'referencia.json',evidence)
    tests=sorted((ROOT/'study/data/controlled').glob('*.exe'))
    assert len(tests)==256
    for i,f in enumerate(tests):
        old=read(res/'integration'/ref/(f.stem+'.json'))
        assert compare(f,old['raw_extraction'])['iguales']
        assert compatible_api(f,version)==old['api_signatures']
        assert compatible_api(f,version,True)[0]==old['api_with_graphs_signatures']
        if i%16==15:print('Verificados',i+1,flush=True)
    evidence.update(PE=len(tests),API=len(tests)*2)
phase='controles'
version,ref=('6.0.4-arm','6.0.4-wasi') if mode=='arm64' else ('5.8.8','5.8.8')
r2=configure_radare(version)
proc=ctypes.c_ushort()
native=ctypes.c_ushort()
assert ctypes.windll.kernel32.IsWow64Process2(ctypes.c_void_p(-1),ctypes.byref(proc),ctypes.byref(native))
expected=0xaa64 if mode=='arm64' else 0x8664
print('IsWow64Process2',hex(proc.value),hex(native.value),'PE',hex(machine(Path(sys.executable))),hex(machine(r2)),flush=True)
osinfo=read(dst/'windows.json')
assert osinfo['arch'].lower()=='arm64' and osinfo['runner'].lower()=='arm64'
if mode=='arm64':assert native.value==0xaa64 and proc.value==0
else:assert proc.value in (0,0x8664) and native.value in (0xaa64,0x8664)
assert machine(Path(sys.executable))==machine(r2)==expected
evidence=dict(windows=read(dst/'windows.json'),python=sys.version,process_machine=proc.value,native_machine=native.value,
              python_PE=machine(Path(sys.executable)),radare_PE=machine(r2),radare_sha256=sha(r2),fuente=sha(SOURCE),verificadores={})
print(evidence,flush=True)
dump(dst/('registro-'+phase+'.json'),evidence)
controls()
evidence['estado']='verificado'
dump(dst/('registro-'+phase+'.json'),evidence)
print(evidence,flush=True)
