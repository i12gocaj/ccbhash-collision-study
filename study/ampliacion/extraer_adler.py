"""Reunir los 40 registros de Adler-32 de libz x86-64 a partir del depósito de Bucci."""
import json,hashlib,zlib,sys,csv,gzip
from pathlib import Path
import numpy as np
if not __debug__:raise RuntimeError('Usar sin -O')
base=Path(__file__).resolve().parent
large=base.parent/'results/large'

def prepare(folder):
    inv={r['Path'].replace(chr(92),'/'):r for r in json.loads((large/'archive_inventory.json').read_bytes())}
    with gzip.open(large/'record_ids.csv.gz','rt',encoding='utf8',newline='') as f:
        indexes=[(int(i),b,int(a)) for i,b,n,a in csv.reader(f) if b.startswith('zlib/x64-') and b.endswith('_libz.so.1.2.11') and n=='sym.adler32_z']
    assert len(indexes)==len({b for i,b,a in indexes})==40
    with np.load(large/'signature_columns.npz') as data:
        code=data['code']
    out=[]
    for i,b,a in indexes:
        name=b+'_func-cfg.jsonl'
        source=(folder/name).read_bytes()
        assert len(source)==int(inv[name]['Size']) and zlib.crc32(source)==int(inv[name]['CRC'],16)
        f,=[v for line in source.splitlines() if line.strip() and (v:=json.loads(line))['offset']==a]
        assert f['name']=='sym.adler32_z'
        blocks=sorted(f['blocks'],key=lambda x:x['offset'])
        assert blocks[0]['offset']==a
        parts=[]
        skip=set()
        for block in blocks:
            offset=block['offset']
            for op in block['ops']:
                if op['offset']!=offset:skip.add('discontinuidad')
                offset+=len(bytes.fromhex(op['bytes']))
                if op['type'] in ('swi','io','ill'):skip.add('operaciones no admitidas')
            parts.append([block['offset']-a,[op['bytes'] for op in block['ops']]])
        sha=hashlib.sha256(json.dumps(parts,separators=(',',':')).encode()).hexdigest()
        assert sha==bytes(code[i]).hex()
        out.append(dict(i=i,perfil=b,sha256=sha,crc=inv[name]['CRC'],excluir=sorted(skip),bloques=parts if not skip else []))
    return out
if __name__=='__main__':
    target=base/'adler_datos.json'
    values=prepare(Path(sys.argv[1]))
    if target.exists():assert values==json.loads(target.read_bytes())
    else:target.write_text(json.dumps(values,separators=(',',':'))+'\n',encoding='utf8')
    print(len(values),sum(not r['excluir'] for r in values),hashlib.sha256(target.read_bytes()).hexdigest())
