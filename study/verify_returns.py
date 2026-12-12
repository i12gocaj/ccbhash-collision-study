"""Revisión 1.4. Sólo cubre los objetos aritméticos del estudio y su retorno bajo.
Compara el ELF, la captura y los resultados guardados. Las operaciones que no
pertenecen al subconjunto de las rutinas dan error. No ejecuta programas externos.
"""
from common import ROOT, dump
from run_compiled import DATA, OPTS, source_symbols, emulate
from publication_audit import pe_code, symbolic_witnesses
from collections import Counter
import hashlib, json, re, struct, random
import capstone as cs
from unicorn import Uc, UC_ARCH_X86, UC_MODE_64
from unicorn import x86_const as xr

if not __debug__:
    raise RuntimeError("Verificación incompatible con -O")

OUT = ROOT / 'study/results'
MASK = 2**32-1
# Decodificador, identificador ELF de máquina, argumento, resultado bajo.
TARGET = {
    'x64': (cs.CS_ARCH_X86, cs.CS_MODE_64, 62,'edi','eax'),
    'arm32': (cs.CS_ARCH_ARM, cs.CS_MODE_ARM, 40,'r0','r0'),
    'arm64': (cs.CS_ARCH_ARM64, 0, 183,'w0','w0'),
    'riscv64': (cs.CS_ARCH_RISCV, cs.CS_MODE_RISCV64|cs.CS_MODE_RISCVC, 243,'a0','a0')
}
def read(p):
    return json.loads(p.read_text(encoding='utf-8'))

def body(lines, arch):
    # Marcos exactos de este corpus. Las posiciones locales no se solapan con
    # la dirección de retorno ni con los registros guardados.
    if arch=='x64':
        assert lines[:2]==['push rbp','mov rbp, rsp'] and lines[-2:]==['pop rbp','ret']
        return lines[2:-2]
    if arch in ('arm32','arm64'):
        n=lines[0].removeprefix('sub sp, sp, #')
        assert n in (('4','8') if arch=='arm32' else ('0x10',))
        assert lines[0]=='sub sp, sp, #'+n
        assert lines[-2:]==['add sp, sp, #'+n, 'bx lr' if arch=='arm32' else 'ret']
        if n=='4':assert all('[sp, #4]' not in t for t in lines)
        return lines[1:-2]
    if lines[0]=='c.addi sp, -0x10':
        assert lines[-2:]==['c.addi sp, 0x10','c.jr ra']
        assert all('(s0)' not in t for t in lines)
        return lines[1:-2]
    assert lines[:4]==['c.addi sp, -0x20','c.sdsp ra, 0x18(sp)','c.sdsp s0, 0x10(sp)','c.addi4spn s0, sp, 0x20']
    assert lines[-4:]==['c.ldsp ra, 0x18(sp)','c.ldsp s0, 0x10(sp)','c.addi16sp sp, 0x20','c.jr ra']
    assert all('(sp)' not in t for t in lines[4:-4])
    return lines[4:-4]

def affine(code, arch):
    # Sólo se necesita trabajar en Z/(2^32). En RISC-V la extensión de signo
    # no altera los bits bajos y no hay desplazamientos a la derecha.
    kind,mode,_,arg,ret=TARGET[arch]
    dec=list(cs.Cs(kind,mode).disasm(code,0))
    assert dec and b''.join(bytes(ins.bytes) for ins in dec)==code
    ops=body([(i.mnemonic+' '+i.op_str).strip() for i in dec],arch)
    state={arg:(1,0),'wzr':(0,0)}
    def val(operand):
        if operand in state:return state[operand]
        return (0,int(operand.lstrip('#'),0)&MASK)
    def scale(pair,k):
        return tuple((u*k)&MASK for u in pair)
    def add(a,b):
        return tuple((x+y)&MASK for x,y in zip(a,b))
    for op in ops:
        k,optext=op.split(' ',1)
        dst,sep,src=optext.partition(', ')
        if k in ('ldr','str'):
            assert src in ('[sp]','[sp, #4]','[sp, #8]','[sp, #0xc]')
            if k=='str':state[src]=state[dst]
            else:state[dst]=state[src]
        elif k in ('lw','sw','c.lwsp','c.swsp'):
            assert src in ('-0x14(s0)','-0x18(s0)','0xc(sp)')
            if k in ('sw','c.swsp'):state[src]=state[dst]
            else:state[dst]=state[src]
        elif k in ('mov','movw','mvn'):
            pair=val(src)
            if k=='mvn':
                assert pair[0]==0
                pair=(0,MASK^pair[1])
            state[dst]=pair
        elif op=='lea eax, [rax + rax*2]':
            state['eax']=scale(state['eax'],3)
        elif op=='inc dword ptr [rbp - 4]':
            state[dst]=add(state[dst],(0,1))
        elif k in ('add','sub','subs','c.add','c.addw','addi','addiw','c.addi','c.addiw',
                   'mul','imul','xor','eor','orr','or','and','slli','slliw'):
            parts=src.split(', ')
            if len(parts)==1:parts=[dst,*parts]
            a,b=map(val,parts[:2])
            if len(parts)==3:
                assert k=='add' and parts[2]=='lsl #1'
                b=scale(b,2)
            else:assert len(parts)==2
            if k in ('sub','subs'):v=add(a,scale(b,-1))
            elif k in ('mul','imul'):
                assert b[0]==0
                v=scale(a,b[1])
            elif k in ('xor','eor','orr','or','and'):
                assert b==(0,MASK if k=='and' else 0)
                v=a
            elif k in ('slli','slliw'):
                assert b==(0,1)
                v=scale(a,2)
            else:v=add(a,b)
            state[dst]=v
        else:raise AssertionError((arch,op))
    return state[ret]

def compiled():
    rows=read(OUT/'compiled/records.json')
    index={(r['architecture'],r['optimisation'],r['constant']):r for r in rows}
    assert len(rows)==len(index)==1280
    inputs=read_inputs(20261011,16)
    proofs=[]; cells=set()
    for entry in read(DATA/'manifest.json'):
        arch,opt=entry['architecture'],entry['optimisation']
        assert (arch,opt) not in cells and entry['file']==f'{arch}_{opt}.o'
        cells.add((arch,opt))
        path=DATA/entry['file']
        elf=path.read_bytes()
        assert elf[:4]==b'\x7fELF' and elf[5]==1 and int.from_bytes(elf[18:20],'little')==TARGET[arch][2]
        assert hashlib.sha256(elf).hexdigest()==entry['sha256']
        syms=source_symbols(path)
        captured=read(OUT/'compiled'/(entry['file']+'.raw.json'))
        assert captured['file']==entry['file'] and captured['file_sha256']==entry['sha256']
        records={r['raw_info']['addr']:r for r in captured['records'] if r['status']=='ok'}
        assert {s['constant'] for s in syms.values()}==set(range(64))
        for addr,symbol in syms.items():
            c=symbol['constant']; saved=index[arch,opt,c]; r=records[addr]
            assert saved['id']==entry['file']+'/'+r['name']
            assert saved['source_symbol']==symbol['symbol']==f'case_{c:02d}'
            data=symbol['code_bytes']
            assert hashlib.sha256(data).hexdigest()==saved['code_sha256']
            pair=affine(data,arch)
            assert pair==(3,(3*c-1)&MASK),(saved['id'],pair)
            code,values=emulate(dict(r,source_constant=c),arch,inputs)
            assert code==data and [list(t) for t in values]==saved['emulation']
            proofs.append(dict(id=saved['id'],symbol=symbol['symbol'],code_sha256=saved['code_sha256'],a=pair[0],b=pair[1]))
    assert cells=={(a,o) for a in TARGET for o in OPTS}
    return proofs

def read_inputs(seed,n):
    rng=random.Random(seed)
    return [0,1,2,0x7fffffff,0x80000000,MASK]+[rng.getrandbits(32) for _ in range(n-6)]

def check_pe():
    assert symbolic_witnesses()['routines']==263
    sums={}
    for folder,seed in [('controlled',20261008),('adversarial',20261009)]:
        path=ROOT/'study/data'/folder
        rows=read(OUT/folder/'emulation.json')['rows']
        key='constant' if folder=='controlled' else 'function'
        ref={(r[key],r['x']):r['actual'] for r in rows}
        assert len(ref)==len(rows)
        tested=set()
        for r in read(path/'manifest.json'):
            k=r['constant'] if key=='constant' else r['file'][:-4]
            code=bytes.fromhex(r['code_hex'])
            assert code==pe_code(path/r['file'],len(code))
            uc=Uc(UC_ARCH_X86,UC_MODE_64)
            uc.mem_map(0x100000,4096);uc.mem_write(0x100000,code)
            uc.mem_map(0x200000,4096);uc.mem_map(0x300000,4096)
            for x in read_inputs(seed,32):
                uc.reg_write(xr.UC_X86_REG_RCX,x);uc.reg_write(xr.UC_X86_REG_RSP,0x200800)
                uc.mem_write(0x200800,struct.pack('<Q',0x300000))
                uc.emu_start(0x100000,0x300000,count=100)
                assert uc.reg_read(xr.UC_X86_REG_RIP)==0x300000
                assert (uc.reg_read(xr.UC_X86_REG_RAX)&MASK)==ref[k,x]
                tested.add((k,x))
        assert tested==set(ref)
        sums[folder]=len(tested)
    return sums

if __name__=='__main__':
    proofs=compiled()
    counts=check_pe()
    assert counts=={'controlled':8192,'adversarial':224}
    dump(OUT/'returns_review.json',dict(status='passed',pe_emulations=counts,
        elf_emulations=16*len(proofs),elf_symbols=len(proofs),domain=2**32,
        scope='Low 32 return bits for archived arithmetic routines, valid call and stack, no external interference',
        verifier_sha256=hashlib.sha256((ROOT/'study/verify_returns.py').read_bytes()).hexdigest(),proofs=proofs))
    print('ELF:',len(proofs),'PE:',counts)
