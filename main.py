import os
import sys
import bisect
from array import array


def solve_capacity(ws, vs, cap):
    # dense DP over capacities, 8 bytes a cell
    dp = array('q', bytes(8 * (cap + 1)))
    for w, v in zip(ws, vs):
        for c in range(cap, w - 1, -1):
            t = dp[c - w] + v
            if t > dp[c]:
                dp[c] = t
    return dp[cap]


def solve_value(ws, vs, W):
    # DP over values keeping the least weight for each total value
    sv = sum(vs)
    inf = float('inf')
    dp = [inf] * (sv + 1)
    dp[0] = 0
    cur = 0
    for w, v in zip(ws, vs):
        cur += v
        for s in range(cur, v - 1, -1):
            t = dp[s - v] + w
            if t < dp[s]:
                dp[s] = t
    for s in range(sv, -1, -1):
        if dp[s] <= W:
            return s
    return 0


def solve_mitm(ws, vs, W):
    # meet in the middle: every subset of each half, the best value per weight
    h = len(ws) // 2
    left = [(0, 0)]
    for w, v in zip(ws[:h], vs[:h]):
        left += [(a + w, b + v) for a, b in left]
    right = [(0, 0)]
    for w, v in zip(ws[h:], vs[h:]):
        right += [(a + w, b + v) for a, b in right]
    left.sort()
    best_w = []
    best_v = []
    mv = -1
    for w, v in left:
        if v > mv:
            mv = v
            best_w.append(w)
            best_v.append(v)
    ans = 0
    for w, v in right:
        if w > W:
            continue
        i = bisect.bisect_right(best_w, W - w) - 1
        if i >= 0:
            t = v + best_v[i]
            if t > ans:
                ans = t
    return ans


def best_for_case(items, W):
    usable = [(w, v) for w, v in items if w <= W]
    if not usable:
        return 0
    ws = [w for w, v in usable]
    vs = [v for w, v in usable]
    if sum(ws) <= W:
        return sum(vs)
    n = len(ws)
    # price each exact method by the work it does on this case, take the least
    price_cap = n * min(W, sum(ws))
    price_val = n * sum(vs)
    pick = (price_cap, 0)
    if price_val < pick[0]:
        pick = (price_val, 1)
    if n <= 30 and (1 << (n // 2)) < pick[0]:
        pick = (1 << (n // 2), 2)
    if pick[1] == 0:
        return solve_capacity(ws, vs, min(W, sum(ws)))
    if pick[1] == 1:
        return solve_value(ws, vs, W)
    return solve_mitm(ws, vs, W)


def solve_text(text):
    it = iter(text.split())
    t = int(next(it))
    out = []
    for _ in range(t):
        n = int(next(it))
        W = int(next(it))
        items = [(int(next(it)), int(next(it))) for _ in range(n)]
        out.append(best_for_case(items, W))
    return out


def main():
    name = os.listdir('/input')[0]
    case_id = name.rsplit('.', 1)[0]
    with open('/input/' + name) as f:
        text = f.read()
    ans = solve_text(text)
    with open('/output/' + case_id + '.out', 'w') as f:
        f.write('\n'.join(map(str, ans)) + '\n')


def selftest():
    import random
    import itertools
    random.seed(7)
    for _ in range(400):
        n = random.randint(0, 9)
        items = [(random.randint(1, 15), random.randint(0, 25)) for _ in range(n)]
        W = random.randint(0, 50)
        brute = 0
        for mask in itertools.product((0, 1), repeat=n):
            w = sum(i[0] for i, t in zip(items, mask) if t)
            if w <= W:
                v = sum(i[1] for i, t in zip(items, mask) if t)
                brute = max(brute, v)
        assert best_for_case(items, W) == brute, (items, W)
        ws = [w for w, v in items]
        vs = [v for w, v in items]
        assert solve_capacity(ws, vs, W) == brute, ('cap', items, W)
        assert solve_value(ws, vs, W) == brute, ('val', items, W)
        assert solve_mitm(ws, vs, W) == brute, ('mitm', items, W)
    print('ok')


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--selftest':
        selftest()
    else:
        main()
