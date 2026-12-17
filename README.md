# Crack 128 Big Numbers: Fastest Python Factorer

[![make.fun](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![Rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/isyaweb-a11y/crack-128-factorer-1217/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![Reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/isyaweb-a11y/crack-128-factorer-1217/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

Prime-factors up to 128 integers below 2^62, one line each, factors in
non-decreasing order with multiplicity. `main.py` reads the case from
`/input/<id>.in` and writes `/output/<id>.out` (stdin/stdout when run
by hand). Standard library only, single file.

The mix in each test is the problem: smooth numbers, large primes,
prime squares, pseudoprimes that fool weak tests, and a few genuine
semiprimes with both factors above 2^28. So the program routes each
number to the cheapest tool that can finish it:

- One gcd against the product of all primes up to 1000 decides whether
  trial division is worth entering at all. Smooth numbers shed their
  small factors there; numbers coprime to every small prime skip the
  loop entirely.
- Deterministic Miller–Rabin with the seven bases exact below 2^64 —
  the strong pseudoprimes in the tests (2047, 3215031751,
  341550071728321, …) are all caught, and primes cost only C-speed
  `pow()` calls.
- Perfect squares split via `isqrt`, so a squared prime near 2^31
  never reaches the rho walk.
- The rest goes to Brent's Pollard rho with gcds batched 256
  differences at a time. Seed and polynomial constant derive from the
  number itself, so the hard cases in one test don't share a single
  unlucky walk, while runs stay byte-identical.
- Answers are memoised; repeated values are free.

Verified against all four public examples (brief, edges, practice,
full 128) byte for byte, against brute force for every n in
2..4999, and on Carmichael numbers, published strong pseudoprimes,
prime powers (999999937², 1000003³, 2^61, 3^39) and the top of the
range (2^62 − 1 = 3 × 715827883 × 2147483647). Locally the full
128-number example solves in roughly 0.13–0.19 s of Python time on a
shared, throttled core; the per-test cap is 0.75 s including startup.

Entry for the make.fun bounty [Crack 128 Big Numbers: Fastest Python Factorer](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb).
