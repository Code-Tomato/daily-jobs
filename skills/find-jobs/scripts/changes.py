"""A streaming, one-release patch for the compact JSONL posting index.

The last field, x, is an offset and length into a freshly compressed excerpt
file. Even a reorder changes it. Keep copy runs separate from posting edits.
"""
import gzip
import hashlib
import json
import mmap
from array import array
from collections import Counter


def compact(row):
    return json.dumps(row, ensure_ascii=False, separators=(",", ":")).encode()


def body(line):
    prefix, sep, _ = line.rpartition(b',"x":[')
    if not sep:
        raise ValueError("Expected x as the last posting field")
    return prefix


def build(previous, current, dest, base, target):
    old = {}
    with gzip.open(previous, "rb") as src:
        for n, line in enumerate(src):
            old[json.loads(line)["id"]] = (n, hashlib.sha256(body(line)).digest())
    counts = Counter()
    digest = hashlib.sha256()
    lengths = []
    start = 0
    with gzip.open(current, "rb") as src, gzip.open(dest, "wb", compresslevel=5) as out:
        def emit(op, **fields):
            out.write(compact(dict(op=op, **fields)) + b"\n")

        def flush():
            if lengths:
                emit("copy", start=start, lengths=lengths)
                lengths.clear()

        emit("header", version=1, base=base, target=target)
        for line in src:
            digest.update(line)
            row = json.loads(line)
            prev = old.pop(row["id"], None)
            if prev and prev[1] == hashlib.sha256(body(line)).digest():
                if len(lengths) >= 4096 or prev[0] != start + len(lengths):
                    flush()
                if not lengths:
                    start = prev[0]
                lengths.append(row["x"][1])
            else:
                flush()
                op = "changed" if prev else "added"
                counts[op] += 1
                emit(op, job=row)
        flush()
        for jid in old:
            emit("removed", id=jid)
        counts["removed"] = len(old)
        emit("end", sha256=digest.hexdigest(), counts=counts)
    return dict(base=base, sha256=digest.hexdigest(), counts=dict(counts))


def apply(previous_plain, patch, dest, base, target, postings):
    """Reconstruct the exact target bytes, checking the tag pair, row count and digest."""
    with gzip.open(patch, "rb") as src, open(previous_plain, "rb") as old:
        header = json.loads(src.readline())
        if header != dict(op="header", version=1, base=base, target=target):
            raise ValueError("No direct patch for this release")
        offsets = array("Q", [0])
        for line in old:
            offsets.append(offsets[-1] + len(line))
        digest = hashlib.sha256()
        n = offset = 0
        with mmap.mmap(old.fileno(), 0, access=mmap.ACCESS_READ) as data, gzip.open(dest, "wb", compresslevel=1) as out:
            for line in src:
                item = json.loads(line)
                op = item["op"]
                if op == "end":
                    if src.read(1) or n != postings or digest.hexdigest() != item["sha256"]:
                        raise ValueError("Patch failed snapshot verification")
                    return digest.hexdigest()
                if op == "removed":
                    continue
                if op == "copy":
                    for i, size in enumerate(item["lengths"], item["start"]):
                        prefix = body(data[offsets[i]:offsets[i+1]])
                        raw = prefix + b',"x":[%d,%d]}\n' % (offset, size)
                        digest.update(raw)
                        out.write(raw)
                        n += 1
                        offset += size
                elif op in ("added", "changed"):
                    row = item["job"]
                    raw = compact(row) + b"\n"
                    digest.update(raw)
                    out.write(raw)
                    n += 1
                    offset += row["x"][1]
                else:
                    raise ValueError("Unknown patch operation")
    raise ValueError("Missing end record")
