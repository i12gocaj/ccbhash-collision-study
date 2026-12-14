"""Verificar el contexto de las afirmaciones cuantitativas centrales de la versión 1.5."""
from pathlib import Path
import json,re,math,csv
from fractions import Fraction
from decimal import Decimal, ROUND_HALF_UP
def comprobar(root):
    if not __debug__:raise RuntimeError('No ejecutar con -O')
    def get(f):return json.loads((root/f).read_bytes())
    def miles(x):return f'{x:,}'.replace(',','.')
    def pct(q):return str((Decimal(100*q.numerator)/q.denominator).quantize(Decimal('.01'),rounding=ROUND_HALF_UP)).replace('.',',')+' %'
    t=(root/'output/ESTUDIO_CCBHASH.md').read_text(encoding='utf8')
    pages=t.split('\n## ')
    assert len(pages)==16
    def must(index,phrase):
        assert phrase in pages[index-1],(index,phrase)
    s=get('study/results/large/summary.json')
    q=get('study/ampliacion/consultas.json')
    a=get('study/ampliacion/adler.json')
    p=get('study/ampliacion/proyectos.json')
    m=p['total']
    r=get('study/results/reanalysis.json')
    counts=s['collision_counts']['s2']
    c=r['compilacion']['evaluacion']
    for i in [2,10]:
        must(i,miles(m['iguales'])+' pares con firma idéntica y código recuperado distinto' if i==2 else miles(m['iguales'])+' pares con código recuperado distinto')
        must(i,pct(Fraction(m['bruto'],m['iguales'])))
    must(2,'p. 7')
    must(2,'p. 11')
    must(2,'p. 12')
    must(2,'página 14')
    must(4,'3(c − d) módulo 2³²')
    must(4,miles(math.comb(256,2))+' pares proceden de una sola plantilla')
    must(5,'32.767,5 pares')
    comp=c['firma']
    must(6,'De los '+miles(comp['fp']+comp['vn'])+' pares con retornos distintos en la evaluación, '+miles(comp['fp'])+' alcanzan el umbral')
    must(6,'El '+pct(Fraction(comp['fp'],comp['fp']+comp['vn']))+' mide falsos positivos')
    must(6,'En '+miles(comp['vp']-c['sin_nombre']['vp'])+' pares equivalentes')
    must(6,'sensibilidad baja al '+pct(Fraction(c['sin_nombre']['vp'],6080)))
    for k,index in [('todos',0),('otros_bytes',1),('otra_arquitectura',2)]:
        row=[s.strip() for s in re.findall(r'(?m)^\|.*$',pages[6])[index+2].strip('|').split('|')]
        assert row[1:3]==[pct(Fraction(q[k][v]['fraccion'])) for v in ['original','sin_nombre']]
    must(7,f"En {q['todos']['original']['siempre']}, todas")
    must(7,f"solo {q['otros_bytes']['original']['siempre']} de las 640")
    must(7,'de 3 a 127')
    must(7,'15 equivalentes entre 480 candidatas')
    must(9,miles(sum(v['usable_profiles'] for v in p['cobertura'].values()))+' permitieron')
    must(9,pct(Fraction(s['counts']['included'],s['counts']['input_functions']))+' del inventario')
    must(10,miles(counts['all_equal_pairs'])+' pares con firma idéntica')
    must(10,miles(counts['equal_recovered_code_pairs'])+' se repite')
    mix=r['deposito']['etapas_codigo_distinto']['compresion_con_cantidades_distintas']
    must(10,f"En {mix} de los {m['compresion']} pares")
    must(10,f"En los otros {m['compresion']-mix}, las cantidades ya eran iguales")
    must(10,miles(r['deposito']['registros_con_par_distinto'])+' registros')
    def rate(d):return f"{10**6*d['iguales']/d['posibles']:.3f}".replace('.',',')
    must(11,f"baja de {rate(m)} a {rate(p['sin']['clamav'])} por millón. Al retirar Z3, sube a {rate(p['sin']['z3'])}")
    must(11,miles(m['iguales_sin_aviso'])+' coincidencias en '+miles(m['posibles_sin_aviso']))
    must(12,miles(math.comb(a['perfiles'],2))+' parejas posibles, siete tenían firma idéntica')
    must(12,f"referencia en las {a['entradas']} entradas")
    assert len(set(sum(a['codigo_distinto'],[])))==3
    assert sum(v.get('completos',0) for v in a['por_indice'].values())==11387
    assert sum(v.get('longitud')==7 for v in a['por_indice'].values())==2
    must(13,miles(2**13)+' patrones')
    must(14,'El estudio no estima una tasa de falsos positivos en malware.')
    must(15,'Wine 11.0')
    assert re.findall(r'(?m)^\[(\d+)\] ',pages[-1])==[str(i) for i in range(1,15)]
if __name__=='__main__':comprobar(Path(__file__).resolve().parents[2])
