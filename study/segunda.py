"""Repetición desde el paquete público. Solo exporta metadatos de verificación."""
import os, sys, json, shutil, hashlib, subprocess, zipfile, struct, ctypes
from pathlib import Path
assert __debug__ and sys.version_info[:3] == (3,12,10)
ROOT=Path.cwd()
dst=ROOT/'evidence'
run=ROOT/'campaign'
res=run/'study/results'
arm=os.environ['MODE']=='arm64'
target='aarch64' if arm else 'x86_64'
expected=0xaa64 if arm else 0x8664
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def machine(p):
    with p.open('rb') as f:
        f.seek(60)
        f.seek(struct.unpack('<I',f.read(4))[0])
        assert f.read(4)==b'PE\0\0'
        return struct.unpack('<H',f.read(2))[0]
def read(p):return json.loads(p.read_bytes())
def save():
    (dst/'registro.json').write_text(json.dumps(info,indent=2,ensure_ascii=False),encoding='utf8')
def step(name,*args):
    p=run/'study'/(name+'.py')
    print(name,flush=True)
    subprocess.run([sys.executable,'-X','utf8',str(p),*args],cwd=run,check=True)
    info['scripts'][name]=sha(p)
    save()
def check_pe(p):
    assert machine(p)==expected,p.name
    info['PE'][p.name]=[expected,sha(p)]
base='https://github.com/i12gocaj/ccbhash-collision-study/releases/download/v1.4.1/CCBHash-1.4.1-completo.zip.'
path=ROOT/'datos.zip'
with path.open('wb') as out:
    for i,h in enumerate(('aee42a00728b70e55a24f41c0583c79792ba1ef90978c5bbcfc34fb9a1487651','2ff5335f0ec8421481047fee7f7b4625d08907376d2b1399264f482f2ce8dd69'),1):
        tmp=ROOT/'parte'
        subprocess.run(['curl.exe','--retry','4','-fsSL',base+str(i).zfill(3),'-o',str(tmp)],check=True)
        assert sha(tmp)==h
        with tmp.open('rb') as src:shutil.copyfileobj(src,out)
        tmp.unlink()
assert sha(path)=='614426ca2c23c07664d422e099e31727c9d805b169520d4cd941cb0da804609b'
assert not res.exists()
with zipfile.ZipFile(path) as z:
    for name in z.namelist():
        if name=='study/results/fresh_corpus/records.json' or name.startswith(('references/','ccbhash-src/','study/results/fresh_corpus/raw/','study/results/fresh_corpus_6.0.4-wasi/raw/')) or (name.startswith('study/') and name.count('/')==1 and name.endswith(('.py','.json','.c'))):
            assert not Path(name).is_absolute() and '..' not in Path(name).parts
            z.extract(name,run)
for folder in ('fresh_corpus','fresh_corpus_6.0.4-wasi'):
    assert len(list((res/folder/'raw').glob('*.json')))==4
assert len(list((run/'references/binrankbench/tests/test_data/binaries').iterdir()))==4
proc=ctypes.c_ushort()
native=ctypes.c_ushort()
assert ctypes.windll.kernel32.IsWow64Process2(ctypes.c_void_p(-1),ctypes.byref(proc),ctypes.byref(native))
win=read(dst/'windows.json')
assert win['arch'].lower()==win['runner'].lower()=='arm64'
if arm:assert proc.value==0 and native.value==0xaa64
import numpy, scipy, scipy.special._ufuncs
info=dict(zip_sha256=sha(path),python=sys.version,process_machine=proc.value,native_machine=native.value,
          mode=os.environ['MODE'],numpy=numpy.__version__,scipy=scipy.__version__,PE={},scripts={},results={})
for p in (Path(sys.executable),Path(numpy._core._multiarray_umath.__file__),Path(scipy.special._ufuncs.__file__),
          next((ROOT/'deps/wasmtime').rglob('_wasmtime.dll'),None) or next((ROOT/'deps/wasmtime').rglob('*.dll')),next((run/'.tools/zig').rglob('zig.exe'))):
    check_pe(p)
step('provenance','--check-inputs')
info['input_files']=len(read(run/'study/INPUT_SHA256.json'))
for script in ('run_core','run_strata','run_contracts','run_robustness'):
    step(script)
with zipfile.ZipFile(path) as z:
    names=sorted(n for n in z.namelist() if n.startswith(('study/results/strata/','study/results/core/')) or n in ('study/results/contracts.json','study/results/robustness.json'))
    assert len(names)==26
    for name in names:
        new=run/name
        info['results'][name]=[sha(new),hashlib.sha256(z.read(name)).hexdigest()]
        if name.endswith('summary.json') or info['results'][name][0]!=info['results'][name][1]:
            shutil.copyfile(new,dst/name.replace('/','_'))
    save()
# Bajo emulación x64, platform.machine() identifica el sistema ARM64.
# Elegir la biblioteca de la arquitectura comprobada del proceso Python.
if not arm:
    loader=ROOT/'deps/wasmtime/_ffi.py'
    lib=loader.parent/'win32-x86_64/_wasmtime.dll'
    assert machine(lib)==machine(Path(sys.executable))==0x8664
    old_ffi=loader.read_bytes()
    assert old_ffi.count(b'machine = platform.machine()')==1
    loader.write_bytes(old_ffi.replace(b'machine = platform.machine()',b"machine = 'x86_64'"))
    info['loader']=[hashlib.sha256(old_ffi).hexdigest(),sha(loader)]
step('prepare_wasi')
assert read(res/'runtime_resolution.json')['host_export_wasm_sha256']=='7548791b153b8c36cb752941a93af4ee0e35f79cef3b650c0bce3b9197738f9b'
step('wasi_launcher','--compile')
src=run/'study/prepare_native.py'
s=src.read_text(encoding='utf8')
assert s.count('x86_64')==3
src.with_name('build_target.py').write_text(s.replace('x86_64',target),encoding='utf8')
step('build_target')
check_pe(run/'.tools/native/native_callgraph.dll')
step('verify_large_model')
shutil.copyfile(res/'large_model_verification.json',dst/'grafo.json')
graph=read(dst/'grafo.json')
with zipfile.ZipFile(path) as z:
    old=json.loads(z.read('study/results/large_model_verification.json'))
assert graph['native_backend']['target']==target+'-windows-gnu'
assert graph.pop('native_backend')['source_sha256']==old.pop('native_backend')['source_sha256']
assert old==graph
with zipfile.ZipFile(path) as z:
    for name,(a,b) in info['results'].items():
        if name=='study/results/core/summary.json':continue
        if name=='study/results/contracts.json':
            assert (run/name).read_bytes().replace(b'\r\n',b'\n')==z.read(name)
        else:assert a==b,name
def compare(a,b,key):
    assert type(a)==type(b),key
    if isinstance(a,dict):
        assert a.keys()==b.keys()
        for k in a:compare(a[k],b[k],k)
    elif isinstance(a,list):
        assert len(a)==len(b)
        for x,y in zip(a,b):compare(x,y,key)
    elif key in ('p','holm_p') and isinstance(a,float):
        assert abs(a-b)<=1e-12,(key,a,b)
    else:assert a==b,(key,a,b)
with zipfile.ZipFile(path) as z:
    a=read(res/'core/summary.json')
    b=json.loads(z.read('study/results/core/summary.json'))
    for data in (a,b):del data['elapsed_seconds']
    compare(a,b,'')
info['status']='passed'
save()
