"""Contrasta bytes y diferencia ocurrencias de posiciones iniciales en cuatro controles.
Uso: python -B ocurrencias.py /ruta/al/paquete_1.4
"""

from evaluar import *


def maps(buf, sections=False):
    def val(pos, n):
        return int.from_bytes(buf[pos : pos + n], "little")

    if buf[:2] == b"MZ":
        pe = val(60, 4)
        assert buf[pe : pe + 4] == b"PE\x00\x00"
        opt = pe + 24
        is64 = val(opt, 2) == 0x20B
        base = val(opt + 24, 8) if is64 else val(opt + 28, 4)
        start = opt + val(pe + 20, 2)
        for i in range(val(pe + 6, 2)):
            s = start + i * 40
            yield (
                base + val(s + 12, 4),
                val(s + 16, 4),
                val(s + 20, 4),
                bool(val(s + 36, 4) & 0x20000000),
            )
    else:
        assert buf[:6] == b"\x7fELF\x02\x01"
        if not sections:
            for i in range(val(56, 2)):
                s = val(32, 8) + i * val(54, 2)
                if val(s, 4) == 1:
                    yield val(s + 16, 8), val(s + 32, 8), val(s + 8, 8), bool(val(s + 4, 4) & 1)
            return
        # Secciones con datos en el fichero y memoria asignada.
        for i in range(val(60, 2)):
            s = val(40, 8) + i * val(58, 2)
            if val(s + 4, 4) != 8 and val(s + 8, 8) & 2:
                yield val(s + 16, 8), val(s + 32, 8), val(s + 24, 8), bool(val(s + 8, 8) & 4)


def occurrences(d):
    byaddr = defaultdict(list)
    totals = Counter()
    affected = set()
    src = defaultdict(set)
    sites = defaultdict(set)
    with_external = set()
    bybytes = defaultdict(list)
    for path in sorted((results / d / "raw").glob("*.json")):
        data = read(path)
        key = data["file"]
        binary = (root / "references/binrankbench/tests/test_data/binaries" / key).read_bytes()
        segments = list(maps(binary))
        sections = list(maps(binary, True))
        for x in data["records"]:
            if x["status"] != "ok":
                continue
            positions = {addr(b) for b in x["raw_code"][0]["blocks"]}
            rid = key + "/" + x["name"]
            if any(
                b[k] not in positions
                for b in x["raw_code"][0]["blocks"]
                for k in ("jump", "fail")
                if k in b
            ):
                with_external.add(rid)
            seq = []
            for b in sorted(x["raw_code"][0]["blocks"], key=addr):
                for op in b["ops"]:
                    offset = addr(op)
                    raw = bytes.fromhex(op["bytes"])
                    assert len(raw) == op["size"] > 0
                    available = [
                        (p + offset - m, ex)
                        for m, size, p, ex in segments
                        if m <= offset and offset + len(raw) <= m + size
                    ]
                    assert len(available) == 1
                    file_pos, ex = available[0]
                    totals["outside_executable_segment_or_PE_section"] += not ex
                    in_section = any(
                        m <= offset and offset + len(raw) <= m + size
                        for m, size, p, exec_flag in sections
                    )
                    totals["outside_single_file_section"] += not in_section
                    if not ex or not in_section:
                        affected.add(rid)
                    if not ex:
                        sites[key].add(offset)
                    src[key, offset].add(rid)
                    assert binary[file_pos : file_pos + len(raw)] == raw
                    seq.append(raw)
                    byaddr[key, offset].append(len(raw))
            bybytes[b"".join(seq)].append(key + "/" + x["name"])
    rows = read(results / d / "records.json")
    inconsistent = {
        rid for pair, sizes in byaddr.items() if len(set(sizes)) > 1 for rid in src[pair]
    }
    repeated = {rid for pair, sizes in byaddr.items() if len(sizes) > 1 for rid in src[pair]}
    assert (affected | repeated) <= {r["id"] for r in rows}

    def sensitivity(excluded):
        keep = [x for x in rows if x["id"] not in excluded]
        stats = Counter(functions=len(keep))
        for a, b in itertools.combinations(keep, 2):
            if a["recovered_code_sha256"] == b["recovered_code_sha256"]:
                continue
            stats["pairs"] += 1
            ah, bh = a["signature"], b["signature"]
            s = score(ah, bh)
            for cut in (50, 75, 90, 100):
                stats[str(cut)] += s >= cut
            stats["added_name"] += (
                ah["name"] == bh["name"] and a["features"]["name"] != b["features"]["name"]
            )
        return stats

    return dict(
        memory=totals,
        nonexec_unique_starts_by_binary={k: len(v) for k, v in sites.items()},
        outside_section_or_nonexec_functions=len(affected),
        also_external_cfg=len(affected & with_external),
        functions_with_conflicting_sizes=len(inconsistent),
        functions_with_repeated_start=len(repeated),
        without_nonexec_or_outside_section=sensitivity(affected),
        without_these_or_conflicts=sensitivity(affected | inconsistent),
        without_these_or_repeated_starts=sensitivity(affected | repeated),
        without_these_or_repeated_starts_or_external_cfg=sensitivity(
            affected | repeated | with_external
        ),
        occurrences=sum(map(len, byaddr.values())),
        unique_file_and_address=len(byaddr),
        same_start_multiple_sizes=sum(len(set(sizes)) > 1 for sizes in byaddr.values()),
        duplicate_bytes_ignoring_segmentation=[v for v in bybytes.values() if len(v) > 1],
    )


if __name__ == "__main__":
    print(
        json.dumps(
            {d: occurrences(d) for d in ("fresh_corpus", "fresh_corpus_6.0.4-wasi")}, indent=2
        )
    )
