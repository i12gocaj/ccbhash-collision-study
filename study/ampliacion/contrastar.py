"""Segundo recuento por tamaños de clase, sin enumerar pares ni usar los rangos de perfiles."""
import csv,gzip,json
from pathlib import Path
import numpy as np
if not __debug__: raise RuntimeError('No ejecutar con -O')
root=Path(__file__).resolve().parent
data=root.parent/'results/large'
def read(p):return json.loads(p.read_bytes())
def matrix(p,keys):
    # Dos proyectos distintos aportan n_i*n_j. En la diagonal se escogen dos.
    if not keys:
        freq=np.bincount(p,minlength=7).reshape(1,-1)
    else:
        order=np.argsort(keys[0],kind='stable')
        if len(keys)==2:
            order=order[np.argsort(keys[1][order],kind='stable')]
        cuts=np.zeros(len(order)-1,dtype=bool)
        for key in keys:
            v=key[order]
            cuts|=v[:-1]!=v[1:]
        start=np.r_[0,np.flatnonzero(cuts)+1]
        sizes=np.diff(np.r_[start,len(order)])
        # Descartar clases de un solo registro.
        sizes_keep=sizes[sizes>1]
        keep=np.repeat(sizes>1,sizes)
        labels=np.repeat(np.arange(len(sizes_keep)),sizes_keep)*7+p[order[keep]]
        freq=np.bincount(labels,minlength=len(sizes_keep)*7).reshape(-1,7)
    m=freq.T@freq
    r=np.diag_indices(7)
    m[r]=(m[r]-freq.sum(axis=0))//2
    return np.triu(m)
def run():
    expected=read(root/'proyectos.json')
    names=sorted(expected['cobertura'])
    numbers={k:i for i,k in enumerate(names)}
    with gzip.open(data/'record_ids.csv.gz','rt',encoding='utf8',newline='') as f:
        rows=csv.reader(f)
        next(rows)
        project=np.fromiter((numbers[r[1].partition('/')[0]] for r in rows),dtype=np.int32)
    assert len(project)==7224074
    with np.load(data/'signature_columns.npz',allow_pickle=False) as arrays:
        code=arrays['code']
        mask=arrays['diagnostics']==0
        def count(keys):
            return matrix(project,keys)-matrix(project,[code]+keys)
        allpairs=count([])
        raw=count([arrays['raw']])
        pre=count([arrays['pre_digest']])
        s=arrays['s2']
        full=count([s])
        project=project[mask]
        code=code[mask]
        valid=count([])
        matched=count([s[mask]])
    for i,x in enumerate(names):
        for j,y in enumerate(names[i:],i):
            values=expected['matriz'][x+' / '+y]
            assert values==dict(posibles=allpairs[i,j],bruto=raw[i,j],agrupacion=(pre-raw)[i,j],
                compresion=(full-pre)[i,j],iguales=full[i,j],posibles_sin_aviso=valid[i,j],iguales_sin_aviso=matched[i,j])
    for key,m in zip(['posibles','bruto','agrupacion','compresion','iguales','posibles_sin_aviso','iguales_sin_aviso'],
                     [allpairs,raw,pre-raw,full-pre,full,valid,matched],strict=True):
        assert m.sum()==expected['total'][key]
        for j,name in enumerate(names):
            assert np.delete(np.delete(m,j,axis=0),j,axis=1).sum()==expected['sin'][name][key]
    print('Coinciden las 28 celdas, los totales y las siete exclusiones para las siete magnitudes.')
if __name__=='__main__':run()
