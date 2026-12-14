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
def step(n):
    path=ROOT/'study'/(n+'.py')
    subprocess.run([sys.executable,'-X','utf8',str(path)],check=True)
    evidence['verificadores'][n]=sha(path)
    dump(dst/('registro-'+phase+'.json'),evidence)

def fresh(f):
    r=worker(f,version)
    ok=[v for v in r['records'] if v['status']=='ok']
    reference=read(res/'integration'/ref/(f.stem+'.json'))
    assert len(ok)==len(r['records'])==1 and reference['file_sha256']==sha(f)
    prior=reference['raw_extraction']['records'][0]
    for k in ('name','features','signature','signature_4bytes','signature_8bytes'):
        assert prior[k]==ok[0][k],(f.name,k)
    return [f.name,sha(f),digest(ok[0]['features']),digest(ok[0]['signature'])]

def core():
    for n in ('verify_results','run_contracts'):step(n)
    files=sorted((ROOT/'study/data/controlled').glob('*.exe'))
    assert len(files)==256
    with ThreadPoolExecutor(4) as threads:
        rows=list(threads.map(fresh,files))
    dump(dst/'extraccion.json',rows)
    # compatible_api intercambia temporalmente el transporte y se ejecuta en serie.
    for f in files:
        expected=read(res/'integration'/ref/(f.stem+'.json'))['api_signatures']
        assert compatible_api(f,version)==expected
        assert compatible_api(f,version,True)[0]==expected
    evidence.update(PE=len(rows),API=2*len(rows),referencia=ref)
    for n in ('verification','contracts'):shutil.copyfile(res/(n+'.json'),dst/(n+'.json'))

def columns():
    import numpy as np
    evidence['numpy']=np.__version__
    assert machine(Path(np._core._multiarray_umath.__file__))==expected
    evidence['numpy_PE']=expected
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
    with zipfile.ZipFile(path) as z:
        # Git for Windows puede convertir LF en CRLF. Usar los bytes publicados
        # y exigir que ambas copias coincidan al normalizar los saltos de línea.
        rel='study/replica/perfiles.json'
        checkout=(ROOT/rel).read_bytes()
        original=z.read(rel)
        assert checkout.replace(b'\r\n',b'\n')==original
        evidence['perfiles_checkout']=hashlib.sha256(checkout).hexdigest()
        evidence['perfiles_zip']=hashlib.sha256(original).hexdigest()
        (ROOT/rel).write_bytes(original)
        for name in z.namelist():
            if name.startswith(('study/results/large/binary_summaries/', 'references/binrankbench/tests/test_data/binaries/')) or name in ('study/results/compiled/pairs.csv','study/results/large/signature_columns.npz','study/results/large/record_ids.csv.gz'):
                assert not Path(name).is_absolute() and '..' not in Path(name).parts
                z.extract(name,ROOT)
    step('verify_large_reference')
    step('replica/verificar')
    # Leer 10,8 GB de muestras desde el ZIP, una por una, sin duplicarlas en disco.
    src=ROOT/'study/verify_large.py'
    old="for file in sorted((OUT/'validation_samples').glob('*.json')):"
    new="""import zipfile
    archive_zip=zipfile.ZipFile(ROOT/'datos.zip')
    for file in sorted(zipfile.Path(archive_zip,'study/results/large/validation_samples/').iterdir(),key=lambda x:x.name):"""
    s=src.read_text(encoding='utf8')
    assert s.count(old)==1
    adapter=src.with_name('verify_stream.py')
    adapter.write_text(s.replace(old,new),encoding='utf8')
    shutil.copyfile(adapter,dst/'verificador.txt')
    step('verify_stream')
    shutil.copyfile(res/'large/verification.json',dst/'large-verification.json')
    if mode=='arm64':
        step('verify_extensions')
        return
    for n in ('run_audit','verify_extensions','verify_compiled','verify_returns'):step(n)
    for p in (res/'compiled/verification.json',res/'returns_review.json'):
        shutil.copyfile(p,dst/(p.parent.name+'-'+p.name))

phase='deposito' if len(sys.argv)>1 else 'nucleo'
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
if phase=='nucleo':core()
else:columns()
evidence['estado']='verificado'
dump(dst/('registro-'+phase+'.json'),evidence)
print(evidence,flush=True)
