"""Exact maximum of the overlap of two complementary step functions.

For h = 2/N, the integral at kh is h/D**2 times the cross-correlation
C(k) = sum(q[i] * (D - q[i+k])) over pairs of in-range indices. For a
shift (k+u)h, 0 <= u <= 1, each cell overlaps its two shifted neighbors
in lengths (1-u)h and uh. Zero extension therefore makes the integral
the linear interpolation of adjacent grid values, including at the ends.
C(-N) and C(N) vanish, while the sum over all shifts is (ND/2)**2 > 0.
"""

from array import array
from decimal import Decimal, Inexact, Rounded, localcontext
from itertools import islice
from math import gcd
import os
import re
import stat
import sys
import zlib


MAX_N = 2_408_448
MAX_D = 10**18
MAX_COMPRESSED = 20 * 1024**2
MAX_HEADER = len(f"{MAX_N} {MAX_D}\n")
HEADER = re.compile(rb"([1-9][0-9]*) ([1-9][0-9]*)\n")


class InputError(Exception):
    pass


def read_file(path, limit):
    if not stat.S_ISREG(os.stat(path).st_mode):
        raise InputError
    with open(path, "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or not 1 <= info.st_size <= limit:
            raise InputError
        data = stream.read(info.st_size + 1)
    if len(data) != info.st_size:
        raise InputError
    return data


def read_grid(paths):
    if not 2 <= len(paths) <= 8:
        raise InputError
    match = HEADER.fullmatch(read_file(paths[0], MAX_HEADER))
    if match is None:
        raise InputError
    n, denominator = map(int, match.groups())
    if n > MAX_N or denominator > MAX_D:
        raise InputError

    member = bytearray()
    for path in paths[1:]:
        member.extend(read_file(path, MAX_COMPRESSED - len(member)))
    decoder = zlib.decompressobj(16 + zlib.MAX_WBITS)
    raw = decoder.decompress(member, n * 8 + 1)
    if len(raw) != n * 8 or not decoder.eof or decoder.unused_data:
        raise InputError
    q = array("q")
    q.frombytes(raw)
    if sys.byteorder != "little":
        q.byteswap()
    if min(q) < 0 or max(q) > denominator or 2 * sum(q) != n * denominator:
        raise InputError
    return q, denominator


def pack(values, width):
    """Construct an integer from most to least significant decimal blocks."""
    blocks = (str(x).zfill(width) for x in values)
    chunks = []
    while chunk := "".join(islice(blocks, 8192)):
        chunks.append(chunk)
    return Decimal("".join(chunks))


def maximum(q, denominator):
    n = len(q)
    divisor = n * denominator**2
    # In the product, powers (N-1-i) and j add to N-1+k for j-i=k.
    # Each coefficient is <= sum(q)*D = divisor/2, so blocks cannot carry.
    width = len(str(divisor // 2))
    lhs = pack(q, width)
    rhs = pack((denominator - x for x in reversed(q)), width)
    with localcontext() as ctx:
        ctx.prec = ctx.Emax = width * (2*n - 1)
        ctx.traps[Inexact] = ctx.traps[Rounded] = True
        digits = str(lhs * rhs)
    del lhs, rhs

    # Traverse from units upwards, visiting shifts in increasing order.
    # Omitted leading zero blocks cannot attain the positive maximum.
    best = "0" * width
    best_shift = 0
    for block, end in enumerate(range(len(digits), 0, -width)):
        value = digits[max(0, end - width):end]
        if end < width:
            value = value.zfill(width)
        if value > best:
            best, best_shift = value, block + 1 - n
    numerator = 2 * int(best)
    factor = gcd(numerator, divisor)
    return numerator // factor, divisor // factor, best_shift


def main():
    try:
        grid, denominator = read_grid(sys.argv[1:])
    except (InputError, OSError, zlib.error):
        sys.stdout.buffer.write(b"INPUT_ERROR\n")
        return 2
    p, q, k = maximum(grid, denominator)
    sys.stdout.buffer.write(f"{p} {q} {k}\n".encode("ascii"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
