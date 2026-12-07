Verified with UMC, an AI-output verification system developed by pinfloyd.

# Samar's upper bound 0.380855628332932095 (N = 4,816,896), submitted in #598

**UMC independently verified the upper bound of 0.380855628332932095** from the [published witness](https://github.com/jsamar/erdos-min-overlap-record/tree/bea27a9f083fc47f58fa43426f418f5a78dbed85/c1b_4816896). J. P. Samar is the author of the construction and the bound in [submission #598](https://github.com/teorth/optimizationproblems/pull/598). pinfloyd owns and operates UMC.

## Exact result

Both programs checked all 9,633,791 grid shifts. The maximum was unique. With the convention `g(t + x)`, it occurs at **k = −1403552**. Samar pairs cell `i` with `i − k`, so the same alignment has **k = +1403552** in Samar's convention.

```text
T_max = 917270976347193638012183653291400418323378
M = 458635488173596819006091826645700209161689 / 1204224000000000000000000000000000000000000
0.380855628332932094 < M < 0.380855628332932095
```

UMC also summed the products directly at both signed shifts.

| k in this repository | T(k) |
|---:|---:|
| −1403552 | 917270976347193638012183653291400418323378 |
| +1403552 | 917270976347182040796413653291400418323378 |

The witness divides [−1, 1] into N = 4,816,896 equal cells. On cell i, set f = qᵢ/D and g = 1 − f, with D = 10¹⁸. Extend both functions by zero outside the interval. Both programs checked 0 ≤ qᵢ ≤ D and 2Σqᵢ = ND. The sum of the integer heights was 2,408,448,000,000,000,000,000,000.

```text
T(k) = Σ q[i] (D − q[i + k])   over 0 ≤ i < N and 0 ≤ i + k < N
H(x) = ∫ f(t) g(t + x) dt
H(2k/N) = 2T(k) / (ND²)
M = max H(x) = 2T_max / (ND²)
```

Between consecutive grid shifts the overlap varies linearly. At either outer endpoint it is zero. The largest grid value therefore gives the continuous maximum. Since the constant is the infimum over admissible pairs, this witness proves an upper bound. Integer cross-multiplication gives the strict inequalities above. See the [full interpolation argument](../README.md#why-the-finite-calculation-suffices).

## Reproduce the result

Use 64-bit CPython 3.11 or later. The two verifiers use only the standard library. Run the commands from the `samar-n4816896` directory. The [checksums](SHA256SUMS.txt) cover the two programs, the header and this README.

1. Download [Samar's gzip file](https://raw.githubusercontent.com/jsamar/erdos-min-overlap-record/bea27a9f083fc47f58fa43426f418f5a78dbed85/c1b_4816896/heights_4816896_D1e18_u64.bin.gz) from commit `bea27a9f083fc47f58fa43426f418f5a78dbed85`. Save it beside the programs, still compressed. The witness is distributed separately by Samar.
2. Check the byte counts and SHA-256 values. Stop if any value differs.

| Data | Bytes | SHA-256 |
|---|---:|---|
| gzip | 18,316,116 | `74860506cdaba3aa2114dac1342de5c2c52a510651626f9164c8b44262e28342` |
| Decompressed array | 38,535,168 | `f67eb4929d1bf14108dc5bcb999124b2ef315f710b6f6dda2c00cb899b5b7b79` |

```sh
python -c "import hashlib,pathlib; b=pathlib.Path('heights_4816896_D1e18_u64.bin.gz').read_bytes(); print(len(b),hashlib.sha256(b).hexdigest())"
python -c "import gzip,hashlib; b=gzip.open('heights_4816896_D1e18_u64.bin.gz','rb').read(38535169); print(len(b),hashlib.sha256(b).hexdigest())"
```

3. Run both programs, passing the whole gzip file after the header.

```sh
python -I -S -B verify_a_ext.py samar_header.txt heights_4816896_D1e18_u64.bin.gz
python -I -S -B verify_b_ext.py samar_header.txt heights_4816896_D1e18_u64.bin.gz
```

The [header](samar_header.txt) contains `4816896 1000000000000000000` followed by one LF. Samar supplies little-endian unsigned 64-bit integers. Every admissible height fits exactly in a signed 64-bit integer, so both representations agree throughout the allowed range.

Each program should exit with code 0 and print the following line, giving the reduced numerator, denominator and signed shift.

```text
458635488173596819006091826645700209161689 1204224000000000000000000000000000000000000 -1403552
```

## What changed and how UMC checked it

Relative to [the Feng2026b release at b81cacc](https://github.com/pinfloyd/erdos-1b-replay/commit/b81cacc7c3858b41f07c1472e95845e1e3af1ec3), the only source change in each renamed copy was the cell limit. The compressed size limit remains 20 MiB.

```diff
--- verify_a.py
+++ verify_a_ext.py
@@ -13 +13 @@
-MAX_N = 2_408_448
+MAX_N = 4_816_896
--- verify_b.py
+++ verify_b_ext.py
@@ -22 +22 @@
-MAX_N = 2_408_448
+MAX_N = 4_816_896
```

- **Regression.** Each copy matched 612 of the 613 original expectations. Test 396 expected rejection at N = 2,408,449, one cell above the old limit. With all heights equal to 1 and D = 2, this input is now valid. Both programs correctly returned `1 2 0`. Both rejected an otherwise valid input at N = 4,816,897, one cell above the new limit.
- **Two full-size controls.** UMC derived the exact answers in advance from Feng2026b. The first control split every cell in two without changing its height. The second added 1 at zero-based indices 0 and 1560288 and subtracted 1 at 1 and 1560289. Both programs reproduced the two expected answers below.

| Control | Exact maximum overlap | k |
|---|---|---:|
| Doubled grid | 28664718063427003272977060178822533352377 / 75264000000000000000000000000000000000000 | +1560288 |
| Four adjusted heights | 65519355573547436052518994694451504805433 / 172032000000000000000000000000000000000000 | +1560288 |

- **Independent arithmetic.** Both programs use exact decimal packing with rounding traps. UMC separately computed the correlations with number-theoretic transforms (NTT) and the Chinese remainder theorem (CRT). For each control and for Samar's witness, every one of the 9,633,791 integer values agreed with both programs. The two Python commands above reproduce the maximum. The separate NTT/CRT cross-check is documented here and is not bundled with these programs.

## AI disclosure and personal verification

The following checks refer to the two original verifiers. The tests of the extended copies are described above.

Both programs were produced and checked inside UMC. AI coding agents (OpenAI Codex) were used as executors within the system. No program was used until it passed the system's checks: a multi-stage test suite, rejection of 15 deliberately incorrect programs, and a withheld full-size control with a different answer. An independent AI auditor reviewed the procedure. pinfloyd ran the final verification personally.

**Personal run by pinfloyd — MATCH.** Both programs exited with code 0 on 64-bit Python 3.13.15. The run finished on 2026-12-07 at 07:26:57 UTC. The SHA-256 values for the witness, header and both programs matched.

```text
verify_a_ext.py   21.29 s   exit 0
458635488173596819006091826645700209161689 1204224000000000000000000000000000000000000 -1403552
verify_b_ext.py   21.91 s   exit 0
458635488173596819006091826645700209161689 1204224000000000000000000000000000000000000 -1403552
```

The repository's [MIT License](../LICENSE) applies to the verification code.
