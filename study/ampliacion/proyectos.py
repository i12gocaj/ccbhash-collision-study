"""Descomposición de pares sin orden. Ejecutar con Python 3.12 y NumPy."""
import csv, gzip, hashlib, json
from pathlib import Path
from collections import Counter
import numpy as np

HERE=Path(__file__).resolve().parent
BASE=HERE.parent/'results/large'
def load(p): return json.loads(p.read_bytes())
def comb(n): return n*(n-1)//2
if not __debug__: raise RuntimeError('No ejecutar con -O')

def inputs():
    summary=load(BASE/'summary.json')
    names=sorted(summary['projects'])
    files=load(BASE/'portable_data.json')['files']
    for n in ('signature_columns.npz','record_ids.csv.gz'):
        with (BASE/n).open('rb') as f: assert hashlib.file_digest(f,'sha256').hexdigest()==files[n]['sha256']
    index=load(HERE.parent/'replica/perfiles.json')
    n=summary['counts']['included']
    pr=np.full(n,255,dtype=np.uint8)
    cov={k:Counter() for k in names}
    seen=set()
    bounds={}
    for path in sorted((BASE/'binary_summaries').glob('*.json')):
        r=load(path)
        key=r['identity']
        assert key not in seen and r['status']=='passed'
        seen.add(key)
        c=Counter(r['counts'])
        a,b,_=index[key]
        assert 0<=a<=b<=n and b-a==c['included']
        assert c['input_functions']==sum(c[k] for k in ['original_filter','missing_cfg','missing_variables','included'])
        project=key.split('/')[0]
        cov[project].update(c)
        cov[project].update(profiles=1,usable_profiles=int(b>a))
        if a<b:
            assert a not in bounds and np.all(pr[a:b]==255)
            bounds[a]=(key,b)
            pr[a:b]=names.index(project)
    assert seen==set(index) and len(seen)==5489 and (pr<len(names)).all()
    assert all(cov[k]['included']==summary['projects'][k] for k in names)
    assert all(sum(x[k] for x in cov.values())==v for k,v in summary['counts'].items())
    with gzip.open(BASE/'record_ids.csv.gz','rt',encoding='utf8',newline='') as f:
        rows=csv.reader(f)
        assert next(rows)==['record_index','binary','name','address']
        limit=0
        for i,(idx,key,_,_) in enumerate(rows):
            if i==limit: expected,limit=bounds[i]
            assert int(idx)==i and key==expected
        assert i+1==limit==n
    with np.load(BASE/'signature_columns.npz',allow_pickle=False) as data:
        s,code,raw,pre,w=[data[k] for k in ['s2','code','raw','pre_digest','diagnostics']]
    assert all(len(x)==n for x in [s,code,raw,pre,w])
    assert np.count_nonzero(w)==summary['counts']['functions_with_diagnostics']
    return names,cov,pr,s,code,raw,pre,w

def pairs(key):
    order=np.argsort(key,kind='stable')
    ordered=key[order]
    # En cada grupo emitir una vez las parejas a distancia 1, 2, ...
    a=np.flatnonzero(ordered[:-1]==ordered[1:])
    d=1
    while len(a):
        yield order[a],order[a+d]
        d+=1
        a=a[a+d<len(key)]
        a=a[ordered[a]==ordered[a+d]]

def calculate():
    names,cov,p,s,c,r,q,w=inputs()
    k=len(names)
    counts=np.bincount(p)
    masks=np.zeros((6,k*k),dtype=np.int64)
    def bins(i,j):
        return np.minimum(p[i],p[j])*k+np.maximum(p[i],p[j])
    def add(row,x): masks[row]+=np.bincount(x,minlength=k*k)
    for a,b in pairs(c):
        add(0,bins(a,b))
        add(1,bins(a[(w[a]|w[b])==0],b[(w[a]|w[b])==0]))
    for a,b in pairs(s):
        different=c[a]!=c[b]
        a,b=a[different],b[different]
        key=bins(a,b)
        bruto=r[a]==r[b]
        digest=q[a]!=q[b]
        assert not (bruto & digest).any()
        for row,condition in enumerate((bruto,~(bruto|digest),digest,(w[a]|w[b])==0),2):
            add(row,key[condition])
    cells={}
    for i,first in enumerate(names):
        for j in range(i,k):
            second=names[j]
            same,clean,raw,quant,digest,no_warn=map(int,masks[:,i*k+j])
            def total(x,y):return comb(x) if i==j else x*y
            a,b=int(counts[i]),int(counts[j])
            allpairs=total(a,b)
            cleanpairs=total(a-cov[first]['functions_with_diagnostics'],b-cov[second]['functions_with_diagnostics'])
            assert 0<=no_warn<=raw+quant+digest<=allpairs-same and no_warn<=cleanpairs-clean
            cells[first+' / '+second]=dict(posibles=allpairs-same,bruto=raw,agrupacion=quant,compresion=digest,
                iguales=raw+quant+digest,posibles_sin_aviso=cleanpairs-clean,iguales_sin_aviso=no_warn)
    def subset(drop=None):
        rows=[v for key,v in cells.items() if drop not in key.split(' / ')]
        return {key:sum(row[key] for row in rows) for key in rows[0]}
    total=subset()
    assert [total[x] for x in ('posibles','bruto','agrupacion','compresion','iguales')]==[26093606574499,24860645,590985,522,25452152]
    assert total['iguales']-total['iguales_sin_aviso']==373693
    return dict(cobertura=cov,matriz=cells,total=total,sin={k:subset(k) for k in names})

if __name__=='__main__':
    data=calculate()
    path=HERE/'proyectos.json'
    if path.exists():assert data==load(path)
    else:path.write_text(json.dumps(data,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf8')
    print('Cobertura, pares y exclusiones comprobados',data['total'])
