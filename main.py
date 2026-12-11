"""Minimum spanning tree weight, exact and fast.

Reads the graph from the only file in /input and writes the answer to the
matching file in /output (falling back to stdin/stdout when /input is absent,
for local runs).

Speed notes (the hidden tests hold up to 50,000 vertices / 100,000 edges
with weights below 2**62, so parsing dominates):
  * The input format is fixed -- plain decimal integers separated by single
    spaces and newlines -- so the bytes are translated to a JSON array and
    parsed by the standard library's C scanner (_json, the same scanner
    json.loads uses, without json's import cost).  A split/int fallback
    covers any environment where that scanner is unavailable.
  * Edges are never materialised as tuples.  The three columns are sliced
    out of the flat integer list and only an index list is sorted, keyed by
    the weight column, so the sort moves small ints and compares weights
    in C.  Weights stay exact Python ints throughout (the answer can pass
    2**63), never floats.
  * Kruskal with union by size and path halving, stopping as soon as the
    tree is complete.  On dense graphs (m >> n) only the smallest few
    thousand edges can matter: heapq.nsmallest picks a prefix of the
    weight order, and if that prefix already connects the graph its
    Kruskal tree is the full graph's tree, because Kruskal on the whole
    graph stops inside that same prefix.  Otherwise the prefix grows.
"""

from heapq import nsmallest
from os import listdir

try:
    from _json import make_scanner

    class _ScannerContext:
        object_hook = None
        object_pairs_hook = None
        parse_int = int
        parse_float = float
        parse_constant = None
        strict = True
        memo = {}

    _scan = make_scanner(_ScannerContext())
except Exception:  # pragma: no cover - _json ships with CPython
    _scan = None

# Space and newline both become the JSON element separator.
_TO_COMMAS = bytes.maketrans(b" \n", b",,")


def parse_ints(data):
    """All integers in the input, as one flat list."""
    if _scan is not None:
        try:
            text = "[" + data.translate(_TO_COMMAS).decode().rstrip(",") + "]"
            return _scan(text, 0)[0]
        except Exception:
            pass
    return list(map(int, data.split()))


def kruskal(n, order, us, vs, ws):
    """MST weight scanning edges in the given index order, or None if the
    scanned edges do not connect the graph."""
    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1
    for idx in order:
        u = us[idx]
        v = vs[idx]
        ru = u
        while parent[ru] != ru:
            parent[ru] = parent[parent[ru]]
            ru = parent[ru]
        rv = v
        while parent[rv] != rv:
            parent[rv] = parent[parent[rv]]
            rv = parent[rv]
        if ru != rv:
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]
            total += ws[idx]
            taken += 1
            if taken == need:
                return total
    return None


def solve(data):
    ints = parse_ints(data)
    n = ints[0]
    m = ints[1]
    if n <= 1:
        return 0
    if m < n - 1:
        return -1
    us = ints[2::3]
    vs = ints[3::3]
    ws = ints[4::3]
    if m > 10 * n:
        # Dense: a small prefix of the weight order almost surely connects
        # the graph (connectivity needs only ~n log n / 2 random edges, and
        # 5n connected in every local trial while costing measurably less
        # heap work than 8n); grow it geometrically until it does, or it
        # covers every edge.
        k = 5 * n
        if k < 1024:
            k = 1024
        while True:
            if k >= m:
                order = sorted(range(m), key=ws.__getitem__)
                result = kruskal(n, order, us, vs, ws)
                return -1 if result is None else result
            order = nsmallest(k, range(m), key=ws.__getitem__)
            result = kruskal(n, order, us, vs, ws)
            if result is not None:
                return result
            k *= 4
    order = sorted(range(m), key=ws.__getitem__)
    result = kruskal(n, order, us, vs, ws)
    return -1 if result is None else result


def main():
    try:
        name = listdir("/input")[0]
    except OSError:
        import sys

        sys.stdout.write(str(solve(sys.stdin.buffer.read())) + "\n")
        return
    with open("/input/" + name, "rb") as f:
        data = f.read()
    answer = solve(data)
    stem = name.rsplit(".", 1)[0] if "." in name else name
    with open("/output/" + stem + ".out", "w") as f:
        f.write(str(answer) + "\n")


if __name__ == "__main__":
    main()
