"""Recompute CCBHash rows directly from verified solid blocks of Zenodo 20439493."""
import ctypes
import hashlib
import json
import lzma
import os
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request
import zlib
from collections import Counter, defaultdict
from contextlib import nullcontext
from pathlib import Path
from common import ROOT, ccb, canonical, digest, FIELDS, TEXT_FIELDS, dump
from large_model import indexed_graph, deposit_features
from native_callgraph import NativeCallgraph

STUDY = ROOT / 'study'
URL = 'https://zenodo.org/api/records/20439493/files/Marcelli-Dataset-1_r2-604-aaa_raw_data.7z/content'
SUFFIXES = ('_cg.json', '_finfo.json', '_func-cfg.jsonl', '_zigs.json')
NUMERIC = tuple(k for k in FIELDS if k not in TEXT_FIELDS)
sha = hashlib.sha256


def checked(path, expected):
    data = path.read_bytes().replace(b'\r\n', b'\n')
    assert sha(data).hexdigest() == expected, path
    return data


def prepare():
    import _lzma
    k = ctypes.windll.kernel32
    process, native = ctypes.c_ushort(), ctypes.c_ushort()
    assert k.IsWow64Process2(ctypes.c_void_p(-1), ctypes.byref(process), ctypes.byref(native))
    assert process.value == 0 and native.value == 0xAA64
    assert sys.version_info[:3] == (3, 12, 10)
    zig, = (ROOT / '.tools/zig').rglob('zig.exe')
    src = STUDY / 'native_callgraph.c'
    checked(src, '58cbd5e9a958a38a5ae345aa50e45ad43b147ceed1a33087c4112b0ca45dde39')
    dll = ROOT / '.tools/native/native_callgraph.dll'
    dll.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([str(zig), 'cc', '-O3', '-shared', '-std=c11', '-target',
                    'aarch64-windows-gnu', str(src), '-o', str(dll)], check=True)
    meta = dict(source_sha256=sha(src.read_bytes()).hexdigest(), dll_sha256=sha(dll.read_bytes()).hexdigest())
    dump(dll.with_suffix('.json'), meta)
    machines = {}
    for path in (Path(sys.executable), Path(_lzma.__file__), zig, dll):
        with path.open('rb') as f:
            f.seek(60)
            f.seek(int.from_bytes(f.read(4), 'little'))
            assert f.read(4) == b'PE\0\0'
            machines[path.name] = int.from_bytes(f.read(2), 'little')
            assert machines[path.name] == native.value
    dump(ROOT / 'evidence/native.json', dict(meta, machines=machines, process=process.value,
                                           native=native.value, python=sys.version))


def signature_key(features, width):
    sig = ccb._features_to_hashes(features, width)
    assert set(sig) == set(FIELDS)
    return b''.join(bytes.fromhex(sig[k]) for k in TEXT_FIELDS) + bytes(sig[k] for k in NUMERIC)


def code_key(cfg):
    blocks = []
    def address(b):
        return b.get('addr', b.get('offset'))
    minimum = min(map(address, cfg['blocks']))
    for block in sorted(cfg['blocks'], key=address):
        blocks.append([address(block) - minimum, [op['bytes'] for op in block['ops']]])
    return bytes.fromhex(digest(blocks))


def profile(files):
    def read(s):
        return json.loads(files[s].read_bytes())
    graph = NativeCallgraph(indexed_graph(read('_cg.json')))
    info, variables = read('_finfo.json'), read('_zigs.json')
    varmap = {v['addr']: v for v in variables}
    by_addr = {f.get('addr', f.get('offset')): f for f in info}
    assert len(variables) == len(varmap) and len(info) == len(by_addr)
    rows, ids = sha(), sha()
    counts = Counter(input_functions=len(info), cfg_records=0)
    seen = set()
    if '_func-cfg.jsonl' in files:
        with files['_func-cfg.jsonl'].open('rb') as stream:
            for line in stream:
                if not line.strip():
                    continue
                cfg = json.loads(line)
                addr = cfg.get('offset', cfg.get('addr'))
                assert addr not in seen
                seen.add(addr)
                counts['cfg_records'] += 1
                fn = by_addr[addr]
                if fn['ninstrs'] < 10 and fn['nbbs'] < 2:
                    continue
                if addr not in varmap:
                    counts['missing_variables'] += 1
                    continue
                features, diag = deposit_features(fn, cfg, varmap[addr], graph)
                assert set(features) == set(FIELDS)
                s2, s4, s8 = (signature_key(features, w) for w in (2, 4, 8))
                assert s2[-7:] == s4[-7:] == s8[-7:]
                texts = b''.join(sha(features[k].encode()).digest() for k in TEXT_FIELDS)
                pre = sha(texts + s2[-7:]).digest()
                raw = sha(canonical(features).encode()).digest()
                end = struct.pack('<7qI', *(features[k] for k in NUMERIC), diag.lines)
                rows.update(code_key(cfg) + raw + s2 + s4 + s8 + pre + end)
                ids.update((canonical([fn['name'], addr]) + '\n').encode())
                counts['included'] += 1
                counts['serialization_diagnostics'] += diag.lines
                if diag.lines:
                    counts['functions_with_diagnostics'] += 1
    graph.close()
    for addr, fn in by_addr.items():
        if fn['ninstrs'] < 10 and fn['nbbs'] < 2:
            counts['original_filter'] += 1
        elif addr not in seen:
            counts['missing_cfg'] += 1
    assert sum(counts[k] for k in ('included', 'original_filter', 'missing_cfg', 'missing_variables')) == len(info)
    return dict(counts=counts, rows=rows.hexdigest(), ids=ids.hexdigest())


def segment(start, stop, expected, local):
    if local:
        with local.open('rb') as f:
            f.seek(start)
            data = f.read(stop - start)
    else:
        span = f'{start}-{stop - 1}'
        req = urllib.request.Request(URL, headers={'Range': 'bytes=' + span, 'Accept-Encoding': 'identity'})
        for attempt in range(7):
            try:
                with urllib.request.urlopen(req, timeout=180) as response:
                    assert response.status == 206
                    assert response.headers['Content-Range'] == 'bytes ' + span + '/29071158824'
                    data = response.read(stop - start + 1)
                    if len(data) != stop - start:
                        raise IOError('short response')
                    break
            except (OSError, EOFError) as err:
                if attempt == 6 or getattr(err, 'code', 500) in (401, 403, 404):
                    raise
                delay = int((getattr(err, 'headers', None) or {}).get('Retry-After', '0'))
                print(start, type(err).__name__, getattr(err, 'code', ''), flush=True)
                time.sleep(max(delay, 5 * 2**attempt))
    assert len(data) == stop - start and sha(data).hexdigest() == expected, start
    return data


def run(first, last, out, local=None):
    inventory = json.loads(checked(STUDY / 'results/large/archive_inventory.json',
                                  '71a80527e7c0172e6e52417fdbd49881ec966a519977f6eeb53747ebd65c5004'))
    expected = json.loads(checked(STUDY / 'replica/perfiles.json',
                                 '3f02aea784f531e6701d7e608dbb682400c67d7a905516242814bb0e0a5e4a44'))
    pieces = json.loads(Path(__file__).with_name('segmentos.json').read_bytes())
    assert len(pieces) == 433 and pieces[0][0] == 0 and pieces[-1][1] == 29071158824
    assert all(a[1] == b[0] for a, b in zip(pieces, pieces[1:]))
    members, blocks, sizes = defaultdict(dict), defaultdict(list), Counter()
    for item in inventory:
        b = int(item['Block'])
        assert item['Method'] == 'LZMA2:26' and item['Encrypted'] == '-'
        sizes[b] += int(item['Packed Size'] or 0)
        name = item['Path'].replace(chr(92), '/')
        key = None
        for suffix in SUFFIXES:
            if name.endswith(suffix):
                key = name[:-len(suffix)]
                assert suffix not in members[key]
                members[key][suffix] = b
                break
        blocks[b].append((key, suffix if key else None, int(item['Size']), int(item['CRC'], 16)))
    assert set(members) == set(expected) and len(members) == 5489
    selected = {i for i, d in members.items() if first <= min(d.values()) <= last}
    final = max(max(members[i].values()) for i in selected)
    start = 32 + sum(sizes[b] for b in range(first))
    results, checks, segments, pending = {}, {}, {}, defaultdict(dict)
    cache = None
    with tempfile.TemporaryDirectory() as temp:
        for b in range(first, final + 1):
            stop = start + sizes[b]
            packed = Path(temp) / 'block'
            print('Block', b, start, stop, flush=True)
            with packed.open('wb') as f:
                for lo, hi, checksum in pieces:
                    if hi <= start or lo >= stop:
                        continue
                    if not cache or cache[0] != lo:
                        cache = lo, segment(lo, hi, checksum, local)
                    segments[lo] = checksum
                    f.write(memoryview(cache[1])[max(0, start-lo):min(hi, stop)-lo])
                    print('Verified', lo, flush=True)
            assert packed.stat().st_size == sizes[b]
            unpacked = 0
            with lzma.LZMAFile(packed, 'rb', format=lzma.FORMAT_RAW,
                               filters=[dict(id=lzma.FILTER_LZMA2, dict_size=1 << 26)]) as source:
                for ident, suffix, size, crc in blocks[b]:
                    path = Path(temp) / (sha(ident.encode()).hexdigest() + suffix) if ident in selected else None
                    checksum = 0
                    unpacked += size
                    with (path.open('wb') if path else nullcontext()) as target:
                        while size:
                            data = source.read(min(size, 1 << 20))
                            assert data
                            checksum = zlib.crc32(data, checksum)
                            if target:
                                target.write(data)
                            size -= len(data)
                    assert crc == checksum
                    if path:
                        pending[ident][suffix] = path
                        if pending[ident].keys() == members[ident].keys():
                            files = pending.pop(ident)
                            value = profile(files)
                            lo, hi, expected_hash = expected[ident]
                            assert value['rows'] == expected_hash and value['counts']['included'] == hi-lo, ident
                            assert ident not in results
                            results[ident] = value
                            for p in files.values():
                                p.unlink()
                assert not source.read(1)
            packed.unlink()
            checks[b] = [start, stop, len(blocks[b]), unpacked]
            start = stop
            print('Verified profiles', len(results), flush=True)
    assert not pending and set(results) == selected
    dump(out, dict(first=first, last=last, blocks=checks, segments=segments, profiles=results))


if __name__ == '__main__':
    prepare()
    first, last = map(int, os.environ['RANGO'].split('-'))
    run(first, last, ROOT / 'evidence/recomputed.json')
