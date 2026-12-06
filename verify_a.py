"""Find the exact maximum overlap of a rational step function and its complement."""

import os
import re
import stat
import sys
import zlib
from array import array
from decimal import Decimal, Inexact, Rounded, localcontext
from math import gcd


MAX_N = 2_408_448
MAX_D = 10**18
MAX_COMPRESSED = 20 << 20


class InvalidInput(ValueError):
    pass


def read_regular(path, limit):
    if not stat.S_ISREG(os.stat(path).st_mode):
        raise InvalidInput
    with open(path, "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size > limit:
            raise InvalidInput
        data = stream.read(info.st_size + 1)
        if len(data) != info.st_size:
            raise InvalidInput
        return data


def read_input(paths):
    if not 2 <= len(paths) <= 8:
        raise InvalidInput
    header = read_regular(paths[0], 28)
    match = re.fullmatch(rb"([1-9][0-9]{0,6}) ([1-9][0-9]{0,18})\n", header)
    if match is None:
        raise InvalidInput
    n, d = map(int, match.groups())
    if n > MAX_N or d > MAX_D:
        raise InvalidInput

    decoder = zlib.decompressobj(16 + zlib.MAX_WBITS)
    data = bytearray()
    remaining = MAX_COMPRESSED
    for path in paths[1:]:
        part = read_regular(path, remaining)
        if not part or decoder.eof:
            raise InvalidInput
        remaining -= len(part)
        data.extend(decoder.decompress(part, 8 * n + 1 - len(data)))
        if len(data) > 8 * n or decoder.unused_data:
            raise InvalidInput
    if not decoder.eof or len(data) != 8 * n:
        raise InvalidInput
    q = array("q")
    q.frombytes(data)
    if sys.byteorder != "little":
        q.byteswap()
    if min(q) < 0 or max(q) > d or 2 * sum(q) != n * d:
        raise InvalidInput
    return q, d


def pack(q, d, width, left):
    # Construct each operand in bounded batches to limit temporary strings.
    chunks = []
    batch = 16384
    for start in range(0, len(q), batch):
        section = q[start:start + batch]
        if left:
            chunks.append("".join(str(x).zfill(width) for x in reversed(section)))
        else:
            chunks.append("".join(str(d - x).zfill(width) for x in section))
    if left:
        chunks.reverse()
    return Decimal("".join(chunks))


def maximum_overlap(q, d):
    n = len(q)
    width = len(str(n * d * d))
    digits = width * (2 * n - 1)
    # The highest occupied slot is at most 2*n-2. No coefficient
    # reaches 10**width, so this precision holds the entire integer.
    with localcontext() as context:
        context.prec = digits
        context.Emax = digits
        context.traps[Inexact] = True
        context.traps[Rounded] = True
        product = pack(q, d, width, True) * pack(q, d, width, False)
    blocks = str(product).zfill(digits)
    best = blocks[:width]
    best_start = 0
    for start in range(width, digits, width):
        block = blocks[start:start + width]
        if block > best:
            best = block
            best_start = start
    numerator = 2 * int(best)
    denominator = n * d * d
    factor = gcd(numerator, denominator)
    return numerator // factor, denominator // factor, best_start // width - (n - 1)


def main():
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    try:
        q, d = read_input(sys.argv[1:])
    except (InvalidInput, OSError, zlib.error):
        print("INPUT_ERROR")
        return 2
    print(*maximum_overlap(q, d))
    return 0


if __name__ == "__main__":
    sys.exit(main())
