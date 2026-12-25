#!/usr/bin/env python3
"""Erdos #451: exact certification of n_k for 111 <= k <= 121.

n_k is the least integer n > 2k such that the block product
(n-k)(n-k+1)...(n-1) has no prime factor in (k, 2k).  Equivalently
(residue lemma, see README), n is k-admissible iff n > 2k and
n mod p in {0, k+1, ..., p-1} for every prime p with k < p < 2k.

The erdosproblemaday working report (2026-07-28) independently certified
exact values through k=110 and explicitly did not adopt the minimality of
the OEIS A386620 entries 111..183.  The OEIS b-file (accessed 2026-12-25)
now lists values through k=209.  Here the entries for 111 <= k <= 121 are
certified exactly by exhaustive CRT-wheel search: residues modulo the
smallest primes in (k,2k) that satisfy those primes are enumerated
completely, every resulting candidate below the claimed value is tested
against all remaining primes, and none survives; the claimed value itself
is admissible.  Hence the claimed value is exactly n_k.
"""
import csv
import json
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

# OEIS A386620 b-file values, accessed 2026-12-25 (candidate certificates;
# minimality is proved by the exhaustive search below, not assumed).
CLAIMED = {
    111: 227926762,
    112: 31783595428,
    113: 4278208988,
    114: 11261144480,
    115: 102850757593,
    116: 102850757594,
    117: 147061214508,
    118: 147061214509,
    119: 147061214510,
    120: 3596642622544,
    121: 9590658786132,
}


def primes_between(k: int):
    n = 2 * k - 1
    s = np.ones(n + 1, dtype=bool)
    s[:2] = False
    for i in range(2, int(n**0.5) + 1):
        if s[i]:
            s[i * i :: i] = False
    return [int(p) for p in np.nonzero(s)[0] if p > k]


def admissible(k: int, n: int, primes) -> bool:
    return n > 2 * k and all((r := n % p) == 0 or r > k for p in primes)


def wheel_residues(k: int, wheel):
    """All residues mod prod(wheel) satisfying the wheel primes (numpy CRT)."""
    res = np.zeros(1, dtype=np.int64)
    mod = 1
    for p in wheel:
        inv = pow(mod, -1, p)
        allowed = np.array([0] + list(range(k + 1, p)), dtype=np.int64)
        # new_res = res + mod * ((target - res) * inv mod p)
        t = (allowed[None, :] - res[:, None]) % p
        t = (t * inv) % p
        res = (res[:, None] + mod * t).ravel()
        mod *= p
    return np.sort(res), mod


def certify(k: int, claimed: int):
    primes = primes_between(k)
    assert admissible(k, claimed, primes), f"claimed n_{k} not admissible"
    # Choose the smallest primes as wheel until the residue list is large
    # enough to keep the candidate count manageable.
    wheel, res_count, mod = [], 1, 1
    for p in primes:
        if wheel and res_count * (p - k) > 3_000_000:
            break
        wheel.append(p)
        res_count *= p - k
        mod *= p
        if mod > claimed:
            break
    rest = [p for p in primes if p not in wheel]
    res, mod = wheel_residues(k, wheel)
    assert len(res) == res_count
    tested = 0
    survivors = []
    j = 0
    while True:
        cand = res + mod * j
        cand = cand[(cand > 2 * k) & (cand < claimed)]
        if len(cand) == 0 and mod * j >= claimed:
            break
        tested += len(cand)
        if len(cand):
            ok = np.ones(len(cand), dtype=bool)
            for p in rest:
                r = cand % p
                ok &= (r == 0) | (r > k)
                if not ok.any():
                    break
            if ok.any():
                survivors.extend(int(x) for x in cand[ok][:10])
        j += 1
        if mod * j >= claimed and (len(cand) == 0 or cand.min() >= claimed):
            # further blocks only contain larger candidates
            if mod * j - mod >= claimed:
                break
    return {
        "k": k,
        "n_k": claimed,
        "wheel_primes": wheel,
        "wheel_residues": int(len(res)),
        "wheel_modulus": int(mod),
        "candidates_tested_below_claimed": int(tested),
        "survivors_below_claimed": survivors,
    }


def main() -> int:
    rows = []
    for k, claimed in CLAIMED.items():
        t0 = time.time()
        row = certify(k, claimed)
        row["elapsed_seconds"] = round(time.time() - t0, 3)
        assert row["survivors_below_claimed"] == [], (
            f"k={k}: smaller admissible values found "
            f"{row['survivors_below_claimed']}; claimed {claimed} is not n_k"
        )
        rows.append(row)
        print(row, flush=True)
    (HERE / "data").mkdir(exist_ok=True)
    with open(HERE / "data" / "exact_111_121.json", "w") as f:
        json.dump(rows, f, indent=2)
        f.write("\n")
    with open(HERE / "data" / "exact_111_121.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["k", "n_k", "wheel_primes", "wheel_residues",
                    "candidates_tested_below_claimed"])
        for r in rows:
            w.writerow([r["k"], r["n_k"], " ".join(map(str, r["wheel_primes"])),
                        r["wheel_residues"],
                        r["candidates_tested_below_claimed"]])
    print("PASS solve451 (n_k exact for 111<=k<=121)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
