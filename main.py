"""Exact minimum set cover, least CPU.

Reduce first: dedupe subsets, drop any subset contained in another, and
take forced subsets for elements covered only once. Then relabel the
elements rarest-first so the lowest uncovered bit is always a good
branching element, and run iterative-deepening DFS from a lower bound
(the strongest of a fractional packing weight bound, a packing bound,
and a size bound), pruning with the packing bound and memoising failed
uncovered masks. A greedy cover caps the search from above.
"""
import math
import os
import sys

sys.setrecursionlimit(10000)


def _reduce(universe, subsets):
    """Dedupe, drop dominated subsets, take forced ones.

    Returns (forced_count, remaining_mask, subsets) or None if the
    universe cannot be covered.
    """
    uniq = list({s for s in subsets if s})
    uniq.sort(key=int.bit_count, reverse=True)
    kept = []
    for s in uniq:
        for t in kept:
            if s | t == t:
                break
        else:
            kept.append(s)
    subsets = kept
    covered = 0
    for s in subsets:
        covered |= s
    if covered & universe != universe:
        return None
    forced = 0
    remaining = universe
    while True:
        counts = {}
        owner = {}
        for s in subsets:
            inter = s & remaining
            while inter:
                bit = inter & -inter
                inter ^= bit
                counts[bit] = counts.get(bit, 0) + 1
                owner[bit] = s
        pick = None
        for bit, c in counts.items():
            if c == 1:
                pick = owner[bit]
                break
        if pick is None:
            break
        forced += 1
        remaining &= ~pick
        if remaining == 0:
            return forced, 0, []
    subsets = list({s & remaining for s in subsets if s & remaining})
    subsets.sort(key=int.bit_count, reverse=True)
    kept = []
    for s in subsets:
        for t in kept:
            if s | t == t:
                break
        else:
            kept.append(s)
    return forced, remaining, kept


def solve_one(universe, subsets):
    """Minimum number of subsets covering `universe` bits, or -1."""
    if universe == 0:
        return 0
    reduced = _reduce(universe, subsets)
    if reduced is None:
        return -1
    forced, remaining, subsets = reduced
    if not subsets:
        return forced

    # Coverers per element, then relabel rarest element to bit 0.
    elems = []
    m = remaining
    while m:
        bit = m & -m
        m ^= bit
        elems.append(bit)
    degree = {bit: sum(1 for s in subsets if s & bit) for bit in elems}
    elems.sort(key=lambda b: degree[b])
    remap = {bit: i for i, bit in enumerate(elems)}
    relabeled = set()
    for s in subsets:
        out = 0
        m = s
        while m:
            bit = m & -m
            m ^= bit
            out |= 1 << remap[bit]
        relabeled.add(out)
    subsets = list(relabeled)
    n = len(elems)
    remaining = (1 << n) - 1

    cover_list = []
    hood_list = []
    for i in range(n):
        bit = 1 << i
        lst = [s for s in subsets if s & bit]
        lst.sort(key=lambda s: -s.bit_count())
        cover_list.append(lst)
        union = 0
        for s in lst:
            union |= s
        hood_list.append(union)

    # Fractional packing weights: 1 / (largest covering subset), then
    # dual-ascent rounds raising weights where every covering subset
    # still has slack. The total weight is a lower bound.
    weights = [
        1.0 / max(s.bit_count() for s in cover_list[i]) for i in range(n)
    ]
    for _ in range(3):
        load_of = {}
        for s in subsets:
            total = 0.0
            inter = s
            while inter:
                bit = inter & -inter
                inter ^= bit
                total += weights[bit.bit_length() - 1]
            load_of[s] = total
        improved = False
        for i in range(n):
            slack = min(1.0 - load_of[s] for s in cover_list[i])
            if slack > 1e-12:
                weights[i] += slack
                improved = True
                for s in cover_list[i]:
                    load_of[s] += slack
        if not improved:
            break
    total_weight = sum(weights)

    max_size = max(s.bit_count() for s in subsets)

    # Greedy covers: upper bounds. One by newly covered count, one by
    # newly covered fractional weight; keep the smaller.
    def greedy(score):
        uncovered = remaining
        count = 0
        while uncovered:
            best = max(subsets, key=lambda s: score(s & uncovered))
            uncovered &= ~best
            count += 1
        return count

    def weight_of(mask):
        total = 0.0
        while mask:
            bit = mask & -mask
            mask ^= bit
            total += weights[bit.bit_length() - 1]
        return total

    upper = min(greedy(int.bit_count), greedy(weight_of))

    # Packing bound at the root: elements no single subset covers two of.
    packing = 0
    rest = remaining
    while rest:
        bit = rest & -rest
        packing += 1
        rest &= ~hood_list[bit.bit_length() - 1]

    lower = max(
        math.ceil(total_weight - 1e-9),
        packing,
        -(-n // max_size),
    )
    if lower >= upper:
        return forced + upper

    failed = {}

    def dfs(uncovered, depth_left, cover_list=cover_list,
            hood_list=hood_list, failed=failed, max_size=max_size):
        if uncovered == 0:
            return True
        if depth_left == 0:
            return False
        if uncovered.bit_count() > depth_left * max_size:
            return False
        seen = failed.get(uncovered)
        if seen is not None and seen >= depth_left:
            return False
        # Packing bound, stopping as soon as it exceeds the depth left.
        pack = 0
        rest = uncovered
        while rest:
            bit = rest & -rest
            pack += 1
            if pack > depth_left:
                break
            rest &= ~hood_list[bit.bit_length() - 1]
        if pack > depth_left:
            if seen is None or depth_left > seen:
                failed[uncovered] = depth_left
            return False
        # Branch on the rarest uncovered element (lowest bit after the
        # relabeling); try its largest covering subsets first.
        bit = uncovered & -uncovered
        for s in cover_list[bit.bit_length() - 1]:
            if dfs(uncovered & ~s, depth_left - 1):
                return True
        if seen is None or depth_left > seen:
            failed[uncovered] = depth_left
        return False

    depth = lower
    while depth < upper:
        if dfs(remaining, depth):
            return forced + depth
        depth += 1
    return forced + upper


def solve_batch(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    pos = 1
    out = []
    for _ in range(nums[0]):
        if pos + 1 >= len(nums):
            break
        u, m = nums[pos], nums[pos + 1]
        pos += 2
        subsets = []
        for _ in range(m):
            if pos >= len(nums):
                break
            k = nums[pos]
            pos += 1
            mask = 0
            for e in nums[pos:pos + k]:
                if 0 <= e < u:
                    mask |= 1 << e
            pos += k
            subsets.append(mask)
        out.append(str(solve_one((1 << u) - 1 if u else 0, subsets)))
    return ("\n".join(out) + "\n").encode() if out else b""


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    if os.path.isdir(in_dir):
        for f in sorted(os.listdir(in_dir)):
            if f.endswith(".in"):
                name = f
                break
    if name is not None:
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
        answer = solve_batch(data)
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as fh:
            fh.write(answer)
    else:
        sys.stdout.buffer.write(solve_batch(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
