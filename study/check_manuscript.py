"""Cross-check the manuscript's result tables against the evaluated evidence."""
from common import *
import re
from decimal import Decimal,ROUND_HALF_UP

def read(name):
    return json.loads((ROOT/'study/results'/name).read_text(encoding='utf-8'))
def integer(value):
    return int(value.replace('.',''))

if __name__=='__main__':
    text=(ROOT/'output/ESTUDIO_CCBHASH.md').read_text(encoding='utf-8')
    assert '\ufffd' not in text
    tables=[]
    for block in re.findall(r'(?m)(?:^\|[^\n]+\n)+',text):
        rows=[[c.strip() for c in line.strip().strip('|').split('|')] for line in block.splitlines()]
        tables.append(rows)
    def table(header):
        matches=[t for t in tables if t[0][0]==header]
        assert len(matches)==1,(header,len(matches))
        return matches[0]
    core=read('core/summary.json')
    rows=table('Componente')[2:]
    assert len(rows)==13
    for row,field in zip(rows,ccb.weights):
        assert float(row[2].replace(',','.'))==ccb.weights[field],(row,field)
    family=dict((row[0],integer(row[1])) for row in table('Resultado de la familia')[2:])
    controlled=read('controlled/summary.json')
    assert family['Pares de colisión completa']==controlled['hashes']['2']['collision_pairs']
    assert family['Comprobaciones de retorno mediante emulación']==controlled['emulation']['checks']
    assert family['Funciones y ficheros distintos']==controlled['successful_functions']
    for row,field in zip(table('Texto de característica')[2:],('name','opcodes','args','cfg','callgraph')):
        assert integer(row[1])==core['text'][field]['2']['n']
        for i,w in enumerate((2,4,8),2):
            assert integer(row[i])==core['text'][field][str(w)]['collision_pairs']
    for row,field in zip(table('Cantidad')[2:],('ninstrs','indegree','outdegree','nvars','cc','nblocks','stackframe')):
        assert integer(row[1])==core['numeric'][field]['unique']
        assert integer(row[2])==core['numeric'][field]['saturation_from']
    corpora=[read(folder+'/summary.json') for folder in ('fresh_corpus','fresh_corpus_6.0.4-wasi')]
    for row,binary in zip(table('Binario')[2:-1],('git_2-47-1.exe','libpng16.so.16.43.0','vlc_3-0-20','zlib1_1-2-3.dll')):
        for column,data in enumerate(corpora,1):assert integer(row[column])==data['binary_counts'][binary]
    assert table("Binario")[-1][0]=="Total"
    assert list(map(integer,table("Binario")[-1][1:]))==[c["included_records"] for c in corpora]
    for row,key in zip(table('Medida')[2:],('pairs','score_ge_0.5','score_ge_0.75','score_ge_0.9','full_collisions','compression_inflated_pairs')):
        for column,data in enumerate(corpora,1):assert integer(row[column])==data['pair_metrics']['all'][key]
    compiled=read('compiled/summary.json')
    for row,key in zip(table('Medida con umbral 0,58')[2:],('tp','fn','fp','tn','tpr','fpr')):
        for column,split in enumerate(('calibration','test'),1):
            expected=compiled['results'][split]['metrics_at_selected_threshold'][key]
            if key in ('tpr','fpr'):
                assert Decimal(row[column].rstrip('%').replace(',','.'))==Decimal(str(expected*100)).quantize(Decimal('.01'),rounding=ROUND_HALF_UP)
            else:assert integer(row[column])==expected
    large=read('large/summary.json')
    rows=table('Registros del depósito')[2:]
    assert len(rows)==5
    for row,key in zip(rows,('input_functions','original_filter','missing_cfg','missing_variables','included')):
        assert integer(row[1])==large['counts'][key]
    rows=table('Nivel de comparación')[2:]
    assert len(rows)==5
    for row,key in zip(rows,('raw','pre_digest','s2','s4','s8')):
        actual=large['collision_counts'][key]
        for index,metric in enumerate(('unique','all_equal_pairs','distinct_recovered_code_collision_pairs'),1):
            assert integer(row[index])==actual[metric],(row,metric)
    assert len(tables)==15
    for header,n in [('Componente',13),('Resultado de la familia',6),('Cambio evaluado',5),('Texto de característica',5),('Cantidad',7),('Medida con umbral 0,58',6),('Regla en evaluación',5),('Arquitecturas en evaluación',2),('Binario',5),('Medida',6),('Registros del depósito',5),('Nivel de comparación',5),('Ámbito de los pares',3),('Unidad de recuento',5),('Campaña',14)]:
        assert len(table(header))==n+2,header
    assert list(family.values())==[controlled['successful_functions'],controlled['distinct_feature_vectors']['unique'],
        controlled['hashes']['2']['unique'],controlled['hashes']['2']['collision_pairs'],
        controlled['hashes']['2']['excess'],controlled['emulation']['checks']]
    assert all(controlled['hashes'][w]['unique']==1 for w in ('2','4','8'))
    assert [integer(x) for x in table('Binario')[-1][1:]]==[d['included_records'] for d in corpora]
    new=read('reanalysis.json')
    test=new['compilacion']['evaluacion'];dep=new['deposito'];stages=dep['etapas_codigo_distinto']
    assert read('returns_review.json')['elf_symbols']==compiled['functions']
    assert new['nombres']==dict(pares_4_bytes=1,antes_distintos_a_2_bytes=1)
    assert new['compilacion']['total']['iguales_13']['fp']==0
    assert test['solo_58_puntos']==dict(positivos=1248,negativos=0)
    assert test['firma']['vp']-test['sin_nombre']['vp']==1248
    for split in ('evaluacion','calibracion'):
        assert new['compilacion'][split]['maxima_exactitud_sin_nombre']==.5
    for row,key in zip(table('Regla en evaluación')[2:],('firma','sin_nombre','solo_nombre','iguales_13','iguales_12_sin_nombre'),strict=True):
        m=test[key]
        assert list(map(integer,row[1:]))==[m['vp'],m['fp']]
        assert m['vp']+m['fn']==6080 and m['fp']+m['vn']==198400
    for row,key in zip(table('Arquitecturas en evaluación')[2:],('misma_arquitectura','otra_arquitectura'),strict=True):
        m=test[key]
        assert [[integer(x.strip()) for x in col.split('/')] for col in row[1:]]==[[m['vp'],m['vp']+m['fn']],[m['fp'],m['fp']+m['vn']]]
    for row,part in zip(table('Ámbito de los pares')[2:],('within_binary','across_binaries',None),strict=True):
        keys=['raw','pre_digest','s2']
        a,b,c=[(large['collision_pair_partition'][k][part] if part else large['collision_counts'][k])['distinct_recovered_code_collision_pairs'] for k in keys]
        assert list(map(integer,row[1:]))==[a,b-a,c-b,c]
    assert [integer(row[1]) for row in table('Unidad de recuento')[2:]]==[dep['pares']['mismo_proyecto_y_nombre'],
        dep['internos_por_proyecto_codigo_distinto']['clamav'],dep['registros_con_par_distinto'],
        dep['registros_con_par_anadido'],dep['registros_con_par_solo_por_compresion']]
    assert dep['excedentes_nombre_internos']==0 and dep['perfiles_con_datos']==5357
    assert stages["compresion_con_cantidades_distintas"]==48
    assert stages["compresion_con_aviso"]==5 and dep["pares"]["con_algun_aviso"]==373693
    assert test["negativos_mismo_nombre_literal"]==test["solo_nombre"]["fp"]==6
    assert test["codigo_distinto_iguales_13"]["vp"]==96
    assert test["iguales_13"]["vp"]-test["codigo_distinto_iguales_13"]["vp"]==576
    for literal in ("48 de los 522", "373.693 pares", "cinco de los 522","576 tienen bytes idénticos y 96","seis pares de constantes diferentes"):
        assert literal in text,literal
    assert stages['compresion_nombres_distintos']==314 and stages['compresion_internos']==112
    assert test['codigos_unicos']==320 and test['codigo_distinto']['vp']==3200 and test['codigo_distinto']['fn']==2304
    def pct(a,b,digits=2):
        return f'{a*100/b:.{digits}f}'.replace('.',',')+' %'
    cc=large['counts'];pairs=dep['pares']['codigo_distinto']
    for value in (pct(cc['included'],cc['input_functions']),pct(cc['included'],cc['input_functions']-cc['original_filter']),
            pct(stages['compresion'],pairs,5),pct(dep['pares']['mismo_proyecto_y_nombre'],pairs),
            pct(large['projects']['clamav'],cc['included']),pct(dep['internos_por_proyecto_codigo_distinto']['clamav'],pairs),
            pct(test['sin_nombre']['vp'],6080),pct(test['codigo_distinto']['vp'],5504)):
        assert value in text,value
    from statistics import mean,median
    trials=read('core/birthday_trials.json');stops=[r['evaluated'] for r in trials]
    assert (mean(stops),median(stops),min(stops),max(stops))==(323.695,314.5,10,878)
    assert abs(core['birthday']['monte_carlo_p']-662/2001)<1e-12
    assert round(min(t['holm_p'] for t in core['uniformity_tests']),6)==0.562604
    from collections import defaultdict
    for folder in ('fresh_corpus','fresh_corpus_6.0.4-wasi'):
        captures=defaultdict(list)
        for f in (ROOT/'study/results'/folder/'raw').glob('*.json'):
            for r in json.loads(f.read_text(encoding='utf-8'))['records']:
                if r['status']=='ok' and r['name'] in ('entry.init0','entry.fini0'):
                    captures[r['name']].append([op['bytes'] for b in r['raw_code'][0]['blocks'] for op in b['ops']])
        for name,n,k in [('entry.init0',16,3),('entry.fini0',14,5)]:
            x,y=captures[name]
            assert len(x)==len(y)==n and sum(i!=j for i,j in zip(x,y))==k
    for version in ('5.8.8','6.0.4-wasi'):
        extra=read('adversarial/summary.json')['versions'][version]['tested_pairs']
        assert [r['return_values_equal'] for r in extra]==[False]*4+[True] and all(r['full_collision'] for r in extra)
        variants=read('adversarial/'+version+'_raw.json')
        assert [variants[k]['records'][0]['features']['ninstrs'] for k in ('nop_41','nop_42')]==[41,42]
        group=[]
        for f in (ROOT/'study/results/integration'/version).glob('*.json'):
            w=json.loads(f.read_text(encoding='utf-8'))
            assert list(w['api_signatures'])==['entry0']
            r=w['raw_extraction']['records'][0]
            group.append(canonical(r['features']))
            assert w['api_signatures']['entry0']==r['signature']
        assert len(group)==256 and len(set(group))==1
    # Cotejar cada fila de los cinco CSV de figuras con los datos del estudio.
    import csv,math
    def csv_rows(p):
        with p.open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
    figures=ROOT/'output/figures'
    points=csv_rows(figures/'birthday_cdf.csv')
    assert len(points)==1001
    survival=1
    for i,r in enumerate(points):
        if i>1:survival*=1-(i-1)/65536
        assert int(r['n'])==i and abs(float(r['uniform_cdf'])-(1-survival))<1e-12
        assert float(r['empirical_cdf'])==sum(t<=i for t in stops)/len(stops)
    for r,k in zip(csv_rows(figures/'partial_collisions.csv'),('name','opcodes','args','cfg','callgraph'),strict=True):
        ref=core['text'][k]['2']
        assert r['field']==k and int(r['observed_pairs'])==ref['collision_pairs']
        assert float(r['uniform_expected_pairs'])==math.comb(ref['n'],2)/65536
    for r,m in zip(csv_rows(figures/'compiled_roc.csv'),compiled['results']['test']['roc'],strict=True):
        assert {k:float(v) for k,v in r.items()}==m
    sizes=csv_rows(figures/'large_projects.csv')
    assert len(sizes)==7 and {r['project']:int(r['complete_functions']) for r in sizes}==large['projects']
    from collections import Counter
    counts=defaultdict(Counter)
    for r in csv_rows(ROOT/'study/results/fresh_corpus/pairs.csv'):
        counts[r['same_binary']][round(float(r['score'])*100)]+=1
    scores=csv_rows(figures/'corpus_score_tail.csv')
    assert len(scores)==202
    for i,r in enumerate(scores):
        threshold=i%101
        assert r['same_binary']==str(i<101) and float(r['threshold'])==threshold/100
        h=counts[r['same_binary']];total=sum(h.values())
        above=sum(n for score,n in h.items() if score>=threshold)
        assert int(r['pairs'])==total and int(r['pairs_ge_threshold'])==above
        assert float(r['fraction'])==above/total
    assert len(list(figures.glob('*.png')))==5
    assert '5.489' in text
    checks=read('protocol_completion.json')
    assert checks['status']=='passed' and not checks['pending_protocol_tests']
    dump(ROOT/'study/results/manuscript_checks.json',dict(status='passed',tables_checked=len(tables),
        quantitative_tables_checked=13,figure_data_files_checked=5,scope='13 numeric tables compared with saved metrics. Additional checks on witnesses and selected prose; no automated certification of all prose or the coverage inventory.',
        manuscript_sha256=hashlib.sha256((ROOT/'output/ESTUDIO_CCBHASH.md').read_bytes()).hexdigest()))
    print('Manuscript result tables verified against evaluated evidence')
