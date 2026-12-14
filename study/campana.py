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
        # No precargar los datos experimentales ni sus resultados. El bloque
        # de gran escala usa solo el depósito portátil y el inventario histórico.
        if (name.startswith(('references/','ccbhash-src/','output/figures/','study/replica/'))
            or name in ('output/ESTUDIO_CCBHASH.md','study/results/large_deposit.json')
            or (name.startswith('study/') and name.count('/')==1 and name.endswith(('.py','.json','.c')))
            or (name.startswith('study/results/large/') and not name.startswith('study/results/large/validation_samples/')
                and name!='study/results/large/verification.json')):
            assert not Path(name).is_absolute() and '..' not in Path(name).parts
            z.extract(name,run)
assert not (run/'study/data').exists()
assert {p.name for p in res.iterdir()}=={'large_deposit.json','large'}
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
import time
py={'arm':Path(sys.executable),'x64':ROOT/'x64/python.exe','py39':ROOT/'py39/python.exe'}
for label in ('x64','py39'):
    assert machine(py[label])==0x8664
    info[label]=sha(py[label])
assert machine(next((run/'.tools/radare/5.8.8').rglob('radare2.exe')))==0x8664
assert machine(next((run/'.tools/radare/6.0.4').rglob('radare2.exe')))==0x8664
loader=ROOT/'libs64/wasmtime/_ffi.py'
assert sha(loader)=='40c83ceef08c4d729a019eca3d13dfe82116b28a2c29993e28cafd64f88e8d7e'
assert machine(loader.parent/'win32-x86_64/_wasmtime.dll')==0x8664
loader.write_bytes(loader.read_bytes().replace(b'machine = platform.machine()',b"machine = 'x86_64'"))
assert sha(loader)=='e31daf38f0923194a39438bbde719c0e077adc5aeadc923227c5aae9bd06756e'
info['loader_x64']=sha(loader)
info['steps']=[]
info['origin']='Experimentos regenerados. Se reutilizan el inventario, las columnas, los perfiles y las muestras del depósito de 1.4.1, además del texto y figuras para su cotejo.'
def step(name,*args,cpu='arm'):
    p=run/'study'/(name+'.py')
    print(name,cpu,args,flush=True)
    t=time.monotonic()
    subprocess.run([str(py[cpu]),'-X','utf8',str(p),*args],cwd=run,check=True)
    info['scripts'][name]=sha(p)
    info['steps'].append([name,cpu,args,round(time.monotonic()-t,3)])
    save()
def keep(name):
    file=res/(name+'.json')
    shutil.copyfile(file,dst/(name.replace('/','_')+'.json'))
def compile_wasi(cpu):
    # La caché compilada es específica de la arquitectura del intérprete.
    for p in (run/'.tools/radare/6.0.4-wasi').rglob('*.cwasm'):p.unlink()
    step('wasi_launcher','--compile',cpu=cpu)
step('provenance','--check-inputs')
step('prepare_wasi')
compile_wasi('arm')
step('fixtures',cpu='x64')
with zipfile.ZipFile(path) as z:
    fixtures=sorted((run/'study/data/controlled').glob('*.exe'))
    assert len(fixtures)==256
    assert all(f.read_bytes()==z.read(f.relative_to(run).as_posix()) for f in fixtures)
info['PE_identical']=len(fixtures)
step('run_core')
step('run_controlled','--force',cpu='x64')
keep('controlled/summary')
step('run_corpus')
step('run_fresh_corpus')
step('run_fresh_corpus','--version','6.0.4-wasi')
step('run_integration')
keep('integration/summary')
for item in ('run_strata','run_robustness','run_contracts'):step(item)
step('run_interpreter_check',cpu='py39')
keep('interpreter_check')
step('verify_results')
step('run_audit')
compile_wasi('x64')
step('run_adversarial',cpu='x64')
step('verify_extensions')
step('run_compiled',cpu='x64')
keep('compiled/summary')
step('verify_compiled')
keep('compiled/verification')
step('verify_returns',cpu='x64')
keep('returns_review')
compile_wasi('arm')
src=run/'study/prepare_native.py'
s=src.read_text(encoding='utf8')
assert s.count('x86_64')==3
src.with_name('build_target.py').write_text(s.replace('x86_64',target),encoding='utf8')
step('build_target')
check_pe(run/'.tools/native/native_callgraph.dll')
step('verify_large_model')
step('verify_large_reference')
step('replica/verificar')
# Leer 10,8 GB de muestras desde el ZIP, una por una, sin duplicarlas en disco.
src=run/'study/verify_large.py'
old="for file in sorted((OUT/'validation_samples').glob('*.json')):"
new="""import zipfile
    archive_zip=zipfile.ZipFile(ROOT.parent/'datos.zip')
    for file in sorted(zipfile.Path(archive_zip,'study/results/large/validation_samples/').iterdir(),key=lambda x:x.name):"""
s=src.read_text(encoding='utf8')
assert s.count(old)==1
adapter=src.with_name('verify_stream.py')
adapter.write_text(s.replace(old,new),encoding='utf8')
shutil.copyfile(adapter,dst/'verificador.txt')
step('verify_stream')
keep('large/verification')
step('publication_audit',cpu='x64')
keep('publication_audit')
step('reanalysis','--deposito','--guardar')
keep('reanalysis')
step('close_review')
keep('protocol_completion')
step('check_manuscript')
keep('manuscript_checks')
with zipfile.ZipFile(path) as z:
    names=['compiled/pairs.csv','compiled/records.json','controlled/emulation.json','adversarial/emulation.json','integration/summary.json','large/verification.json','reanalysis.json']
    for folder in ('corpus','fresh_corpus','fresh_corpus_6.0.4-wasi'):
        names.extend([folder+'/pairs.csv',folder+'/records.json'])
    for name in names:
        a=(res/name).read_bytes()
        b=z.read('study/results/'+name)
        def norm(v):
            if name.endswith('.json'):return json.dumps(json.loads(v),sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()
            return v.replace(b'\r\n',b'\n')
        info['results'][name]=[hashlib.sha256(norm(data)).hexdigest() for data in (a,b)]
        save()
    assert all(a==b for a,b in info['results'].values()),[n for n,(a,b) in info['results'].items() if a!=b]
info['status']='passed'
save()
