"""Verifica en una copia de trabajo el paquete íntegro 1.5 con las capturas guardadas."""
from common import ROOT, dump
import sys, subprocess, hashlib, platform, importlib.metadata
from pathlib import Path

def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

if __name__=='__main__':
    for n in ('proyectos','consultas','adler','adler_datos'):
        if not (ROOT/'study/ampliacion'/(n+'.json')).is_file():
            raise FileNotFoundError('Falta la evidencia de referencia '+n)
    commands=['verify_results','run_audit','run_contracts','verify_extensions','verify_compiled',
              'verify_returns','verify_large_reference','reanalysis','publication_audit','verify_large',
              'close_review','replica/verificar','ampliacion/proyectos','ampliacion/contrastar',
              'ampliacion/consultas','ampliacion/adler','contraste/comprobar','check_manuscript']
    target=ROOT/'study/results/review_saved.json'
    target.unlink(missing_ok=True)
    evidence=[]
    for script in commands:
        path=ROOT/'study'/(script+'.py')
        args=['--deposito','--guardar'] if script=='reanalysis' else (['.'] if script=='contraste/comprobar' else [])
        print('Revisión:',script,flush=True)
        subprocess.run([sys.executable,str(path),*args],cwd=ROOT,check=True)
        evidence.append(dict(script=script+'.py',args=args,sha256=sha(path)))
    dump(target,dict(status='passed',version='1.5',scope='Saved evidence, arithmetic objects, portable columns, sensitivity by project, queries and sampled Adler-32 returns',
        excluded=['original extraction','recompilation','Windows setup','full raw archive regeneration','external replication'],
        python=platform.python_version(),platform=platform.system(),machine=platform.machine(),
        packages={name:importlib.metadata.version(name) for name in ['capstone','unicorn','r2pipe','scipy','numpy']},
        scripts=evidence,detail_sha256=sha(ROOT/'output/DETALLE.md'),manuscript_sha256=sha(ROOT/'output/ESTUDIO_CCBHASH.md')))
