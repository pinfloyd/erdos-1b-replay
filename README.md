Verified with UMC, an AI-output verification system developed by pinfloyd.

# Independent verification of Feng2026b for the Erdős minimum overlap problem

Kairui Feng's construction gives **C(1b) < 0.380855629031502489**. UMC independently recomputed the maximum overlap from Feng's published data. pinfloyd owns and operates UMC. The construction and the bound are due to Feng.

See [problem 1b in Terence Tao's registry](https://teorth.github.io/optimizationproblems/constants/1b.html) and [submission #565](https://github.com/teorth/optimizationproblems/pull/565).

## Result

Both programs evaluated the maximum over 4,816,895 grid shifts. They returned the same reduced fraction and a maximizing index of **k = +780144**.

```text
M = 28664718063427003272977060178822533352377 / 75264000000000000000000000000000000000000
0.380855629031502488 < M < 0.380855629031502489
```

The inequalities follow by integer cross-multiplication. The upper endpoint is a valid upper bound for the constant. The lower endpoint is too small for this certificate. Another construction could give a smaller maximum.

## Reproduce the calculation

Use 64-bit CPython 3.11 or later. Both programs use only the standard library. Allow roughly 10–15 seconds per program on a comparable machine. Runtime varies by hardware.

1. Download [Feng's certificate](https://raw.githubusercontent.com/kelvinfkr/erdos-min-overlap-certificate/74a3f1404629d5185744bf67c9871e7ada2cdcc9/tao1b-auto8/c1b_n2408448_lp_auto8.i64le.gz) from the [source repository at the pinned commit](https://github.com/kelvinfkr/erdos-min-overlap-certificate/tree/74a3f1404629d5185744bf67c9871e7ada2cdcc9). Save it beside the programs, still compressed.
2. Check the file size and SHA-256 against the values below. Stop if either differs.

```text
Commit   74a3f1404629d5185744bf67c9871e7ada2cdcc9
File     c1b_n2408448_lp_auto8.i64le.gz
Bytes    5801003
SHA-256  b8a792bd6e99e391babcc16a325b04af752eadc42724ebfec8b1c2a230a90358
```

```sh
python -c "import hashlib, pathlib; data = pathlib.Path('c1b_n2408448_lp_auto8.i64le.gz').read_bytes(); print(len(data), hashlib.sha256(data).hexdigest())"
```

3. Run this command from the directory containing the files.

```sh
python verify_a.py feng_header.txt c1b_n2408448_lp_auto8.i64le.gz
```

For the second implementation, replace `verify_a.py` with `verify_b.py`. Both should exit with code 0 and print one line containing the numerator, denominator and signed grid index.

```text
28664718063427003272977060178822533352377 75264000000000000000000000000000000000000 780144
```

The header contains `2408448 1000000000000000000` followed by a single LF. After decompression, the file contains N signed 64-bit little-endian integers. Both programs check the count, the range 0 ≤ qᵢ ≤ D and the normalization 2Σqᵢ = ND, with N = 2,408,448 and D = 10¹⁸.

## Why the finite calculation suffices

Take measurable functions f and g on [−1, 1] with values in [0, 1], f + g = 1 and ∫f = 1. Extend both by zero outside the interval. Define

```text
H(x) = ∫ from −1 to 1 of f(t) g(t + x) dt
M    = max H(x) over −2 ≤ x ≤ 2
C(1b)  = inf M over all admissible pairs (f, g).
```

One admissible pair therefore proves C(1b) ≤ M. Divide [−1, 1] into N cells of width h = 2/N. Set f = qᵢ/D and g = 1 − f on cell i, indexed from 0. The normalization gives ∫f = 2Σqᵢ/(ND) = 1.

Let b[j] = D − q[j] for 0 ≤ j < N and zero elsewhere. With the sign convention g(t + x), a positive grid shift k pairs cell i with cell i + k.

```text
T(k)  = Σ over i = 0,…,N−1 of q[i] b[i + k]
H(kh) = 2T(k) / (ND²)
```

For x = (k + θ)h with 0 ≤ θ ≤ 1, the two overlap lengths in each cell are (1 − θ)h and θh. Summing gives

```text
H((k + θ)h) = (1 − θ)H(kh) + θH((k + 1)h).
```

This interpolation cannot exceed the larger endpoint value. At x = ±2 the supports meet at most at one point, so H(±2) = 0. Since Σₖ T(k) = (ND/2)² > 0, the 2N − 1 shifts from 1 − N through N − 1 suffice. Each program returns the smallest maximizing k.

## Exact arithmetic and checks

The two programs were written independently using the same mathematical method. Each packs q and b into decimal blocks, reversing one sequence. The programs differ in which sequence they reverse. Multiplication yields one correlation per block. Each coefficient is at most DΣqᵢ = ND²/2, strictly below the block base. No carry can cross a block boundary.

For block width w, the full product fits in w(2N − 1) digits. Both programs set the precision and exponent limit accordingly and enable the `Inexact` and `Rounded` traps during multiplication. They scan the blocks in opposite directions and reduce the final fraction by the integer greatest common divisor.

Multi-stage testing included exhaustive comparisons on small inputs. The final test suite accepted both verifiers and rejected all 15 deliberately incorrect programs. Both verifiers also passed a withheld test with the same N and D as Feng's certificate and a different answer. Source review found no hard-coded Feng result or certificate-specific shortcut.

## AI assistance and human verification

Both programs were produced and checked inside UMC. AI coding agents (OpenAI Codex) were used as executors within the system. No program was used until it passed the system's checks: a multi-stage test suite, rejection of 15 deliberately incorrect programs, and a withheld full-size control with a different answer. An independent AI auditor reviewed the procedure. pinfloyd ran the final verification personally.

The independent AI auditor also reviewed the mathematical argument and the recorded numerical result. The auditor did not repeat the full computation.

**Final human run by pinfloyd: MATCH.** Both programs exited with code 0 on 64-bit Python 3.13.15. The run finished on 2026-12-06 at 20:19:54 UTC. The certificate SHA-256 matched the value above.

```text
verify_a.py (10.35 s)
28664718063427003272977060178822533352377 75264000000000000000000000000000000000000 780144
verify_b.py (12.10 s)
28664718063427003272977060178822533352377 75264000000000000000000000000000000000000 780144
```

## License

The [MIT License](LICENSE) covers the verification code. Feng's certificate is distributed separately by its author.

## Verifications by UMC

| Result | Construction and bound | Verification by UMC |
|---|---|---|
| [Feng2026b](https://github.com/teorth/optimizationproblems/pull/565) | Kairui Feng | [Exact result and reproduction](#result) |
| [Samar's upper bound 0.380855628332932095 (N = 4,816,896), submitted in #598](https://github.com/teorth/optimizationproblems/pull/598) | J. P. Samar | [Exact result and reproduction](https://github.com/pinfloyd/erdos-1b-replay/tree/main/samar-n4816896) |
