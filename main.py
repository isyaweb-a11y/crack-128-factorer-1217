#!/usr/bin/env python3
"""Crack 128 Big Numbers: prime-factor up to 128 integers below 2^62.

Reads /input/<id>.in (N, then N integers) and writes /output/<id>.out,
one line per integer: its prime factors in non-decreasing order, repeated
with multiplicity, separated by single spaces.  With no /input case the
same text is read from stdin and answered on stdout (the sample check).

How it stays fast in pure Python:

* One gcd against the product of every prime up to 1000 tells us whether
  a number has any small factor at all.  Smooth numbers then get stripped
  by trial division; numbers with no small factor skip that loop entirely.
* Primality is deterministic Miller-Rabin with the seven bases that are
  exact for every integer below 2^64, so the strong pseudoprimes that
  fool small-base tests are still caught.  Most composites die on the
  first base; primes pay for all seven built-in pow() calls, which run
  in C.
* Perfect squares are split with isqrt before Pollard rho ever sees
  them, so a squared prime near 2^31 costs one square root instead of
  tens of thousands of rho steps.
* What is left goes to Brent's variant of Pollard rho with batched
  gcds: 256 differences are multiplied together between gcd calls.
  The seed and polynomial constant are derived from n itself, so one
  unlucky polynomial cannot slow down every hard number in a test the
  same way, yet two runs still write identical bytes.
* Answers are memoised per run, because the same X may repeat.
"""

import os
import sys
from math import gcd, isqrt

# Primes up to 1000, sieved once at import.  Their product is about
# 1400 bits; gcd() reduces it modulo each candidate in C, which is far
# cheaper than 168 Python-level trial divisions per number.
def _sieve(limit):
    flags = bytearray(b"\x01") * (limit + 1)
    flags[0:2] = b"\x00\x00"
    for i in range(2, isqrt(limit) + 1):
        if flags[i]:
            step = i
            start = i * i
            flags[start:limit + 1:step] = b"\x00" * ((limit - start) // step + 1)
    return [i for i in range(limit + 1) if flags[i]]


_SMALL = _sieve(1000)
_SMALL_PRODUCT = 1
for _p in _SMALL:
    _SMALL_PRODUCT *= _p

# Deterministic for n < 2^64 (Sinclair's base set).
_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def _is_prime(n):
    """Exact primality for n < 2^64; n is odd and free of small factors."""
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    for a in _BASES:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _brent(n):
    """Return a nontrivial factor of the odd composite n."""
    # Seed and constant come from n: reproducible, but different hard
    # numbers walk different polynomials, spreading the luck.  On the
    # rare batch that swallows both factors and cannot be replayed,
    # c simply steps to the next polynomial.
    c = 1 + ((n >> 16) % 89)
    seed = 2 + (n % 97)
    while True:
        y = seed
        r = 1
        q = 1
        g = 1
        x = ys = 0
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                take = 256 if r - k > 256 else r - k
                for _ in range(take):
                    y = (y * y + c) % n
                    q = (q * (x - y)) % n
                g = gcd(q, n)
                k += take
            r <<= 1
        if g == n:
            # The batch swallowed both factors; replay it step by step.
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
            if g == n:
                c += 1
                continue
        return g


def _split(n, out):
    """Append the prime factors of n (no small factors) to out."""
    if n == 1:
        return
    root = isqrt(n)
    if root * root == n:
        _split(root, out)
        _split(root, out)
        return
    if _is_prime(n):
        out.append(n)
        return
    d = _brent(n)
    _split(d, out)
    _split(n // d, out)


def factor_line(n, cache):
    """The answer line for one X, memoised across the run."""
    line = cache.get(n)
    if line is not None:
        return line
    factors = []
    m = n
    if gcd(m, _SMALL_PRODUCT) != 1:
        for p in _SMALL:
            if p * p > m:
                break
            while m % p == 0:
                factors.append(p)
                m //= p
            if m == 1:
                break
    if m > 1:
        # Whatever survived has no prime factor <= 1000 (or is itself
        # a small prime left over after stripping).
        if m < 1000000:
            factors.append(m)
        else:
            _split(m, factors)
    factors.sort()
    line = " ".join(map(str, factors))
    cache[n] = line
    return line


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return []
    count = nums[0]
    cache = {}
    return [factor_line(x, cache) for x in nums[1:1 + count]]


def main():
    in_dir = "/input"
    name = None
    if os.path.isdir(in_dir):
        names = sorted(os.listdir(in_dir))
        if names:
            name = names[0]
    if name is None:
        answers = solve(sys.stdin.buffer.read())
        sys.stdout.write("\n".join(answers) + "\n")
        return
    with open(os.path.join(in_dir, name), "rb") as f:
        answers = solve(f.read())
    stem = name[:-3] if name.endswith(".in") else name
    os.makedirs("/output", exist_ok=True)
    with open(os.path.join("/output", stem + ".out"), "w") as f:
        f.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
