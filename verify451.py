#!/usr/bin/env python3
"""Independent verification for publish-451 (second implementation).

Differences from solve451.py:
  * admissibility tested directly from the definition: gcd of each block
    entry n-i (1<=i<=k) with the product of the primes in (k,2k) must be 1;
  * residue lemma checked against the direct definition on samples;
  * exact n_k recomputed by plain linear scan for k <= 30 and compared
    with the published table (erdosproblemaday report, 2026-07-28);
  * minimality for 111 <= k <= 118 re-proved with a different wheel
    (residue cap 200000 instead of 3000000, pure-Python CRT lists);
  * negative controls: tampered claimed values must be rejected.
"""
import json
import math
import random
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

# Exact table k=1..30 from the erdosproblemaday working report (2026-07-28).
TABLE_1_30 = [
    3, 6, 9, 20, 13, 21, 21, 22, 65, 220,
    51, 338, 133, 321, 339, 340, 113, 114, 368, 550,
    805, 2691, 1884, 2664, 7653, 7654, 36887, 36888, 21234, 21235,
]


def primes_between(k: int):
    out = []
    for x in range(k + 1, 2 * k):
        if all(x % d for d in range(2, int(x**0.5) + 1)):
            out.append(x)
    return out


def admissible_direct(k: int, n: int) -> bool:
    """Definition: no prime in (k,2k) divides any of n-k..n-1."""
    if n <= 2 * k:
        return False
    prod = 1
    for p in primes_between(k):
        prod *= p
    return all(math.gcd(n - i, prod) == 1 for i in range(1, k + 1))


def admissible_residue(k: int, n: int) -> bool:
    return n > 2 * k and all(
        (r := n % p) == 0 or r > k for p in primes_between(k)
    )


def certify_alt(k: int, claimed: int) -> int:
    """Exhaustive minimality with a smaller wheel, pure-Python CRT."""
    primes = primes_between(k)
    wheel, res_count = [], 1
    for p in primes:
        if wheel and res_count * (p - k) > 200_000:
            break
        wheel.append(p)
        res_count *= p - k
    rest = [p for p in primes if p not in wheel]
    res, mod = [0], 1
    for p in wheel:
        inv = pow(mod, -1, p)
        allowed = [0] + list(range(k + 1, p))
        res = [r + mod * ((t - r) * inv % p) for r in res for t in allowed]
        mod *= p
    res = np.array(sorted(res), dtype=np.int64)
    tested = 0
    j = 0
    while mod * j < claimed:
        cand = res + mod * j
        cand = cand[(cand > 2 * k) & (cand < claimed)]
        tested += len(cand)
        if len(cand):
            ok = np.ones(len(cand), dtype=bool)
            for p in rest:
                r = cand % p
                ok &= (r == 0) | (r > k)
                if not ok.any():
                    break
            assert not ok.any(), (
                f"k={k}: smaller admissible {cand[ok][:5]} below {claimed}"
            )
        j += 1
    return tested


def main() -> int:
    rows = json.loads((HERE / "data" / "exact_111_121.json").read_text())

    # 1. Residue lemma vs direct definition on deterministic samples.
    rng = random.Random(451)
    for k in (5, 17, 30, 60, 111):
        for _ in range(300):
            n = rng.randrange(2 * k + 1, 10**7)
            assert admissible_direct(k, n) == admissible_residue(k, n), (k, n)
    print("residue lemma matches direct definition on 1500 samples")

    # 2. Linear-scan exact values for k <= 30 vs published table.
    for k in range(1, 31):
        n = 2 * k + 1
        while not admissible_direct(k, n):
            n += 1
        assert n == TABLE_1_30[k - 1], (k, n, TABLE_1_30[k - 1])
    print("linear scan reproduces exact table k=1..30")

    # 3. Claimed values admissible by the direct definition.
    for row in rows:
        assert admissible_direct(row["k"], row["n_k"]), row
    print(f"all {len(rows)} claimed values admissible (direct gcd test)")

    # 4. Minimality re-proved with a different wheel for k=111..118.
    for row in rows:
        if row["k"] > 118:
            continue
        t0 = time.time()
        tested = certify_alt(row["k"], row["n_k"])
        print(f"alt wheel k={row['k']}: {tested} candidates, none "
              f"admissible below {row['n_k']} ({time.time()-t0:.1f}s)")

    # 5. Negative controls.
    controls = 0
    # A tampered (smaller) claimed value that is not admissible:
    k0, v0 = rows[0]["k"], rows[0]["n_k"]
    assert not admissible_direct(k0, v0 - 1) or v0 - 1 <= 2 * k0
    controls += 1
    # certify_alt must detect a false minimality claim: claim n_30+1000
    # as if it were n_30; the true n_30=21235 lies below and is admissible.
    try:
        certify_alt(30, TABLE_1_30[29] + 1000)
        raise AssertionError("false minimality claim not detected")
    except AssertionError as e:
        if "not detected" in str(e):
            raise
        controls += 1
    # Direct test must reject a block containing a forbidden prime factor:
    # k=5, n=16: block 11..15 contains 11 in (5,10).
    assert not admissible_direct(5, 16)
    controls += 1
    print(f"negative controls rejected as required: {controls}")
    print("PASS verify451")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
