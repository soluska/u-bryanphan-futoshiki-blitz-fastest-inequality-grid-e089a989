import os
import sys
from glob import glob


def solve_one(n, grid, ineq):
    cells = n * n
    full = (1 << n) - 1
    peers = [[] for _ in range(cells)]
    units = []
    for r in range(n):
        units.append([r * n + c for c in range(n)])
    for c in range(n):
        units.append([r * n + c for r in range(n)])
    for unit in units:
        for i in unit:
            peers[i].extend(j for j in unit if j != i)
    less = [[] for _ in range(cells)]   # cells that must be greater than i
    greater = [[] for _ in range(cells)]  # cells that must be smaller than i
    for a, b in ineq:
        less[a].append(b)
        greater[b].append(a)
    # Static bounds from inequality chains: longest chain below / above.
    lo = [1] * cells
    hi = [n] * cells
    for _ in range(cells):
        changed = False
        for a, b in ineq:
            if lo[b] < lo[a] + 1:
                lo[b] = lo[a] + 1
                changed = True
            if hi[a] > hi[b] - 1:
                hi[a] = hi[b] - 1
                changed = True
        if not changed:
            break
    dom0 = []
    for i, v in enumerate(grid):
        if v:
            dom0.append(1 << (v - 1))
        else:
            mask = 0
            for v in range(lo[i], hi[i] + 1):
                mask |= 1 << (v - 1)
            dom0.append(mask & full)

    def propagate(dom):
        # Returns False on contradiction; mutates dom in place.
        queue = list(range(cells))
        inqueue = [True] * cells
        head = 0
        while head < len(queue):
            i = queue[head]
            head += 1
            inqueue[i] = False
            d = dom[i]
            if d == 0:
                return False
            if d & (d - 1) == 0:
                for j in peers[i]:
                    if dom[j] & d:
                        dom[j] &= ~d
                        if dom[j] == 0:
                            return False
                        if not inqueue[j]:
                            queue.append(j)
                            inqueue[j] = True
            # Inequality bounds: i < b  =>  i <= max(b)-1, b >= min(i)+1
            low_i = (d & -d).bit_length()  # smallest value in d
            high_i = d.bit_length()       # largest value in d
            for b in less[i]:
                db = dom[b]
                keep = full ^ ((1 << low_i) - 1)  # values > low_i
                nd = db & keep
                if nd != db:
                    if nd == 0:
                        return False
                    dom[b] = nd
                    if not inqueue[b]:
                        queue.append(b)
                        inqueue[b] = True
            for a in greater[i]:
                da = dom[a]
                keep = (1 << (high_i - 1)) - 1  # values < high_i
                nd = da & keep
                if nd != da:
                    if nd == 0:
                        return False
                    dom[a] = nd
                    if not inqueue[a]:
                        queue.append(a)
                        inqueue[a] = True
        # Hidden singles in rows/columns.
        for unit in units:
            seen = 0
            twice = 0
            for i in unit:
                twice |= seen & dom[i]
                seen |= dom[i]
            if seen != full:
                return False
            singles = seen & ~twice
            while singles:
                bit = singles & -singles
                singles ^= bit
                for i in unit:
                    if dom[i] & bit and dom[i] != bit:
                        dom[i] = bit
                        return propagate(dom)
        return True

    def search(dom):
        if not propagate(dom):
            return None
        # MRV: smallest domain larger than one.
        best = -1
        best_size = n + 1
        for i, d in enumerate(dom):
            size = d.bit_count()
            if 1 < size < best_size:
                best = i
                best_size = size
                if size == 2:
                    break
        if best < 0:
            return dom
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            child = dom[:]
            child[best] = bit
            got = search(child)
            if got is not None:
                return got
        return None

    solved = search(dom0)
    return [d.bit_length() for d in solved]


def run(data):
    nums = list(map(int, data.split()))
    pos = 0
    t = nums[pos]
    pos += 1
    out_lines = []
    for _ in range(t):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        grid = nums[pos:pos + n * n]
        pos += n * n
        ineq = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            ineq.append((r1 * n + c1, r2 * n + c2))
        sol = solve_one(n, grid, ineq)
        for r in range(n):
            out_lines.append(" ".join(map(str, sol[r * n:(r + 1) * n])))
    return "\n".join(out_lines) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    inputs = sorted(glob(os.path.join(in_dir, "*.in")))
    if inputs:
        src = inputs[0]
        base = os.path.basename(src)[:-3]
        with open(src, "rb") as f:
            data = f.read().decode()
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, base + ".out"), "w") as f:
            f.write(run(data))
    else:
        sys.stdout.write(run(sys.stdin.read()))


if __name__ == "__main__":
    main()
