"""Primera posición entre 640 variantes aritméticas. Etiquetas desde los retornos simbólicos."""
import csv, json, statistics
from fractions import Fraction
from pathlib import Path
import numpy as np
if not __debug__:raise RuntimeError('Usar sin -O')
root=Path(__file__).resolve().parent
res=root.parent/'results'
def read(p):return json.loads(p.read_bytes())
def pct(x):return round(float(100*x),8)

def run():
    rows=read(res/'compiled/records.json')
    proofs=read(res/'returns_review.json')['proofs']
    expr={r['id']:(r['a'],r['b'],r['code_sha256']) for r in proofs}
    assert len(rows)==len(proofs)==len(expr)==1280
    idx={i:j for j,i in enumerate(i for i,r in enumerate(rows) if r['constant']>=32)}
    data=[rows[i] for i in idx]
    n=len(data)
    assert n==640 and len({r['id'] for r in data})==640
    for r in data:
        assert expr[r['id']]==(3,3*r['constant']-1,r['code_sha256'])
    def match(values):
        a=np.array(values)
        return a[:,None]==a
    positive=match([expr[r['id']][1] for r in data])
    samebytes=match([r['code_sha256'] for r in data])
    samearch=match([r['architecture'] for r in data])
    assert np.all(positive.sum(1)==20) and np.all(samearch.sum(1)==160)
    assert not (samebytes&~positive).any()
    weights=dict(opcodes=25,cfg=16,cc=15,outdegree=9,ninstrs=7,callgraph=6,
                 args=4,locals=4,nvars=4,nblocks=4,indegree=3,stackframe=2,name=1)
    assert all(set(r['signature'])==set(weights) for r in data)
    marks={key:match([r['signature'][key] for r in data]) for key in weights}
    allscores=sum(weights[k]*marks[k] for k in marks)
    assert np.all(np.diag(allscores)==100)
    # Contrastar todos los pares con las puntuaciones de la campaña, sin confiar en el orden.
    csvpoints=np.full((n,n),-1)
    with (res/'compiled/pairs.csv').open(encoding='utf8',newline='') as f:
        for i,j,label,same,score,split in list_rows(f):
            if split!='test': continue
            a,b=idx[int(i)],idx[int(j)]
            assert a!=b and csvpoints[a,b]==-1
            assert str(bool(positive[a,b]))==label and str(bool(samebytes[a,b]))==same
            csvpoints[a,b]=csvpoints[b,a]=int(score)
    nonself=~np.eye(n,dtype=bool)
    assert np.array_equal(csvpoints[nonself],allscores[nonself])
    result={}
    for title,mask in [('todos',nonself),('otros_bytes',~samebytes),('otra_arquitectura',~samearch)]:
        assert mask.any(1).all() and (mask&positive).any(1).all()
        baseline=sum(Fraction(int(m),int(k)) for m,k in zip((mask&positive).sum(1),mask.sum(1)))/n
        record=dict(azar=pct(baseline),minimo=int(mask.sum(1).min()),maximo=int(mask.sum(1).max()))
        for mode,score in [('original',allscores),('sin_nombre',allscores-marks['name'])]:
            top=np.where(mask,score,-1).max(1)
            winners=(score==top[:,None])&mask
            ties=winners.sum(1)
            good=(winners&positive).sum(1)
            expected=sum(Fraction(int(g),int(t)) for g,t in zip(good,ties))/n
            # Segunda vía desde el CSV. Formar las listas de máximos consulta por consulta.
            sums=Fraction()
            for a in range(n):
                bypoint={}
                for b in np.flatnonzero(mask[a]):
                    points=int(csvpoints[a,b])
                    if mode=='sin_nombre':
                        points-=int(data[a]['signature']['name']==data[b]['signature']['name'])
                    bypoint.setdefault(points,[]).append(data[b]['constant']==data[a]['constant'])
                candidates=bypoint[max(bypoint)]
                assert len(candidates)==ties[a] and sum(candidates)==good[a]
                sums+=Fraction(sum(candidates),len(candidates))
            assert sums/n==expected
            record[mode]=dict(siempre=int((good==ties).sum()),a_veces=int(((good>0)&(good<ties)).sum()),
                nunca=int((good==0).sum()),empates=int((ties>1).sum()),mediana=statistics.median(ties.tolist()),
                fraccion=str(expected),porcentaje=pct(expected))
        result[title]=record
    return result

def list_rows(f):
    r=csv.reader(f)
    assert next(r)==['index_a','index_b','positive_same_formula','same_bytes','score_integer','split']
    yield from r

if __name__=='__main__':
    data=run()
    path=root/'consultas.json'
    if path.exists():assert data==read(path)
    else:path.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n',encoding='utf8')
    print('Primer puesto verificado para las tres poblaciones y ambas reglas de puntuación.')
