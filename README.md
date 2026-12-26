# Erdős Problem #451 — exact values n_k certified for 111 ≤ k ≤ 121

> **Correction / citation update (2026-12-26).** The numbers were already in OEIS A386620 (submission ssu5f7); the contribution here is the independent check of minimality. Any wording below presenting the values themselves as new is withdrawn. This correction supersedes any contrary novelty, priority, sharpness or wording claim anywhere below in this package. Signed: David Balsa <davidbp87@gmail.com>. Consent to publish: yes. AI disclosure: prepared with Muse Spark 1.3; David Balsa did not personally check this work. No peer review. Finite partial result only — not a complete solution and not prize-eligible.


**Status: PARTIAL finite result. This is not a complete solution of Erdős
Problem #451 and is not prize-eligible** (no prize is attached to #451).
The problem asks for the growth of n_k; this package only certifies eleven
exact finite values beyond the previously independently certified range.

## Exact statement

Erdős Problem #451 (erdosproblems.com/451): let n_k be the least integer
n > 2k such that the product (n−k)(n−k+1)···(n−1) has no prime factor in
(k, 2k). Estimate the growth of n_k. Erdős predicted superpolynomial but
subexponential growth. Van Doorn–Tang (arXiv:2606.19863, June 2026) proved
the superpolynomial lower bound n_k > exp(log²k / (20 log log k)) for large
k; the requested upper estimate remains open, so the problem is open.

## Result (computed 2026-12-25)

The erdosproblemaday working report on #451 (2026-07-28) independently
certified exact values through k = 110 and explicitly did **not** adopt the
minimality of the OEIS A386620 entries 111–183. The OEIS A386620 b-file
(accessed 2026-12-25) lists values through k = 209. This package certifies
the next eleven entries exactly, by exhaustive search: each value below is
k-admissible, and no smaller integer > 2k is.

| k | n_k | wheel candidates tested below n_k |
|---|-----|-----------------------------------|
| 111 | 227926762 | 14,729 |
| 112 | 31783595428 | 170,731 |
| 113 | 4278208988 | 2,123,379 |
| 114 | 11261144480 | 4,516,831 |
| 115 | 102850757593 | 32,910,347 |
| 116 | 102850757594 | 5,730,005 |
| 117 | 147061214508 | 6,140,889 |
| 118 | 147061214509 | 4,508,374 |
| 119 | 147061214510 | 3,229,945 |
| 120 | 3596642622544 | 54,953,057 |
| 121 | 9590658786132 | 98,300,001 |

Total wheel candidates exhaustively tested: 212,598,288 (sum of the column
above; per-k details in `data/exact_111_121.json`). The values agree with
OEIS A386620; the contribution here is the independent exhaustive
certification of minimality for 111 ≤ k ≤ 121, extending the certified
range of the July 2026 working report (k ≤ 110). No claim is made about
k ≥ 122, and nothing here estimates the growth of n_k.

## Method (`solve451.py`)

Residue lemma: for a prime p with k < p < 2k, the block [n−k, n−1] contains
a multiple of p iff n mod p ∈ {1, …, k}. Hence n is k-admissible iff
n > 2k and n mod p ∈ {0, k+1, …, p−1} for every prime p ∈ (k, 2k).

For each k, the smallest primes in (k, 2k) form a CRT wheel: all residues
modulo their product satisfying those primes are enumerated completely
(16,640 to 2,629,935 residues). Every integer below the claimed n_k that
could satisfy the wheel primes is generated and tested against all
remaining primes in (k, 2k). None survives, and the claimed value is
admissible, so it is exactly n_k. The search is exhaustive; a negative
answer is a proof of minimality, not a heuristic.

## Verification (`verify451.py`, second implementation)

- Admissibility tested directly from the definition (gcd of each block
  entry with the product of the primes in (k, 2k)), not via residues.
- Residue lemma checked against the direct definition on 1,500
  deterministic samples.
- Exact values for k ≤ 30 recomputed by plain linear scan and matched
  against the published table.
- Minimality for 111 ≤ k ≤ 118 re-proved with a different, smaller wheel
  and pure-Python CRT residue generation.
- Negative controls: a tampered claimed value, a false minimality claim
  (n_30 + 1000), and a block containing a forbidden prime factor are all
  rejected as required.

## Novelty check (2026-12-25)

Searched 2026-12-25: no submission on #451 was found on erdosproblemaday
(only its July 2026 working report, certifying k ≤ 110), and no December
2026 Zenodo record on #451 was found. OEIS A386620 (page and b-file,
accessed 2026-12-25) lists values through k = 209 without an accompanying
independent minimality certification for 111–121 that we could locate;
its Links section was empty in the fetched page. Prior work: Tang's note
(2 Oct 2025, exact experiments through k = 50) and van Doorn–Tang
(arXiv:2606.19863). This problem has therefore been touched before (July
2026 working report); it is not untouched, only without a located reader
submission or December 2026 Zenodo deposit.

## Reproduction

```
nice -n 19 python3 solve451.py    # writes data/exact_111_121.{json,csv}
nice -n 19 python3 verify451.py   # independent checks, prints PASS
```

Python 3 with numpy; no other dependencies. Runtime on the shared VM
2026-12-25: solve ≈ 63 s wall (nice -n 19, other fronts running),
verify ≈ 32 s.

## Disclosure

Produced with Muse (Meta) Spark 1.3 under the direction of David Balsa
<davidbp87@gmail.com>, who authorized the work and its publication and did
not personally check the computation. Not peer reviewed. PARTIAL finite
result only; not a solution of #451 and not prize-eligible.
