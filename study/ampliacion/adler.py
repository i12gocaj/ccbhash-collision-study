"""Contraste acotado de la función matemática Adler-32 de zlib 1.2.11 con RFC 1950."""
import csv,gzip,hashlib,itertools,json,zlib
from pathlib import Path
import numpy as np
from unicorn import Uc,UC_ARCH_X86,UC_MODE_64,UC_PROT_READ,UC_PROT_WRITE,UC_PROT_EXEC,UcError
from unicorn.x86_const import (UC_X86_REG_RSP,UC_X86_REG_RAX,UC_X86_REG_RIP,UC_X86_REG_RDI,
                               UC_X86_REG_RSI,UC_X86_REG_RDX)
if not __debug__: raise RuntimeError('Usar sin -O')
root=Path(__file__).resolve().parent
large=root.parent/'results/large'
def sha(blob):return hashlib.sha256(blob).hexdigest()

def checksum(data):
    a,b=1,0
    for v in data:
        a=(a+v)%65521
        b=(b+a)%65521
    return (b<<16)+a

def cases():
    yield b''
    for v in range(256):yield bytes([v])
    for n in (2,3,7,8,15,16,17,31,32,33,255,256,257,5551,5552,5553,11104,11105):
        yield bytes(n)
        yield b'\xff'*n
        yield bytes(i%256 for i in range(n))
        yield hashlib.shake_256(b'CCBHash 1.5 Adler-32').digest(n)

def test_adler(entry,tests,ref):
    # Solo se admiten extractos del conjunto fijo validado en run(). Sin ejecución nativa.
    assert entry['perfil'].startswith('zlib/x64-') and not entry['excluir']
    assert sha(json.dumps(entry['bloques'],separators=(',',':')).encode())==entry['sha256']
    code,buf,stack,end=0x100000,0x200000,0x300000,0x400000
    u=Uc(UC_ARCH_X86,UC_MODE_64)
    u.mem_map(code,65536,UC_PROT_READ|UC_PROT_EXEC)
    u.mem_write(code,b'\xcc'*65536)
    previous=0
    for pos,parts in entry['bloques']:
        block=bytes.fromhex(''.join(parts))
        assert previous<=pos and pos+len(block)<65536
        u.mem_write(code+pos,block)
        previous=pos+len(block)
    u.mem_map(buf,16384,UC_PROT_READ)
    u.mem_map(stack,16384,UC_PROT_READ|UC_PROT_WRITE)
    sp=stack+16384-8
    for reg,value in [(UC_X86_REG_RSP,sp),(UC_X86_REG_RDI,1),(UC_X86_REG_RSI,buf)]:
        u.reg_write(reg,value)
    ctx=u.context_save()
    results=[]
    for data,expected in zip(tests,ref,strict=True):
        u.context_restore(ctx)
        u.mem_write(stack,bytes(16376)+end.to_bytes(8,'little'))
        u.mem_write(buf,data.ljust(16384,b'\x00'))
        u.reg_write(UC_X86_REG_RDX,len(data))
        try:
            u.emu_start(code,end,count=2000000)
        except UcError as err:
            return dict(completos=len(results),interrupcion=str(err),longitud=len(data),salidas=sha(json.dumps(results).encode()))
        assert u.reg_read(UC_X86_REG_RIP)==end and u.reg_read(UC_X86_REG_RSP)==sp+8
        actual=u.reg_read(UC_X86_REG_RAX)
        assert actual==expected,(entry['i'],len(data),actual,expected)
        results.append(actual)
    return dict(completos=len(results),salidas=sha(json.dumps(results).encode()))

def run():
    data=(root/'adler_datos.json').read_bytes()
    assert sha(data)=='490c104f1af02cd409b69c6bff1f12891eae45c9b03951b6d24369c8e34fe46f'
    items=json.loads(data)
    with gzip.open(large/'record_ids.csv.gz','rt',encoding='utf8',newline='') as f:
        rows=[(int(i),b) for i,b,n,a in csv.reader(f) if b.startswith('zlib/x64-') and b.endswith('_libz.so.1.2.11') and n=='sym.adler32_z']
    assert rows==[(x['i'],x['perfil']) for x in items]
    with np.load(large/'signature_columns.npz') as data:
        s,c=data['s2'],data['code']
    assert all(bytes(c[r['i']]).hex()==r['sha256'] for r in items)
    tests=list(cases())
    assert len(set(tests))==len(tests)==329
    ref=list(map(checksum,tests))
    assert ref==[zlib.adler32(t) for t in tests]
    result={}
    for entry in items:
        result[str(entry['i'])]=dict(excluido=entry['excluir']) if entry['excluir'] else test_adler(entry,tests,ref)
    ok=[i for i,b in rows if result[str(i)].get('completos')==len(tests)]
    equal=[(i,j) for i,j in itertools.combinations([a for a,b in rows],2) if s[i]==s[j]]
    distinct=[[i,j] for i,j in equal if c[i]!=c[j]]
    assert len(ok)==33 and sum(bool(r['excluir']) for r in items)==5
    assert {int(k):v['completos'] for k,v in result.items() if 'interrupcion' in v}=={32820:265,3646855:265}
    assert len(equal)==7 and len(distinct)==2
    assert all(i in ok and j in ok for i,j in distinct)
    return dict(entradas=len(tests),perfiles=len(rows),completos=len(ok),firmas_iguales=len(equal),
                pares_completos=sum(i in ok and j in ok for i,j in equal),codigo_distinto=distinct,referencia=sha(json.dumps(ref).encode()),por_indice=result)
if __name__=='__main__':
    data=run()
    path=root/'adler.json'
    if path.exists():assert data==json.loads(path.read_bytes())
    else:path.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n',encoding='utf8')
    print({k:v for k,v in data.items() if k!='por_indice'})
