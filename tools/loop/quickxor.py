"""Microsoft QuickXorHash (the OneDrive content hash), computed while a stream is written, so an archive streamed
to OneDrive with `rclone rcat` can be verified against OneDrive's own hash without reading it back and without a
local copy (G-20261209-1447 item 6, the OneDrive port of the Drive backup tools).

The algorithm: a 160-bit accumulator; byte i of the stream is XORed in at bit (11 * i) mod 160, wrapping past
bit 159 to bit 0; at the end the stream length, as a little-endian 64-bit number, is XORed into the last 8 of
the 20 little-endian bytes; the result is the base64 of those 20 bytes (rclone's `hashsum quickxor` form).
Bytes are folded by their position modulo 160 with numpy, so gigabyte streams are fast.

    py -3.12 -X utf8 tools/loop/quickxor.py FILE...      # print "<hash>  <name>" like rclone hashsum quickxor
"""
from __future__ import annotations

import base64
import sys

import numpy as np

WIDTH = 160
SHIFT = 11
MASK = (1 << WIDTH) - 1
# the bit shift of each residue r (position modulo 160): 11 * r mod 160; 160 positions cover every shift once
SHIFTS = [(SHIFT * r) % WIDTH for r in range(WIDTH)]


def _rotl(value, shift):
    """A byte placed at `shift` in the 160-bit ring (bits past 159 wrap to the bottom)."""
    value <<= shift
    return (value & MASK) | (value >> WIDTH)


class QuickXor:
    def __init__(self):
        self.acc = 0
        self.length = 0

    def update(self, data):
        if not data:
            return self
        arr = np.frombuffer(memoryview(data), dtype=np.uint8)
        start = self.length % WIDTH
        # pad in front so the array starts at residue 0, and behind to a whole number of 160-byte rows
        head = np.zeros(start, dtype=np.uint8)
        total = start + arr.size
        tail = np.zeros((-total) % WIDTH, dtype=np.uint8)
        rows = np.concatenate((head, arr, tail)).reshape(-1, WIDTH)
        folded = np.bitwise_xor.reduce(rows, axis=0)
        acc = self.acc
        for r in np.nonzero(folded)[0].tolist():
            acc ^= _rotl(int(folded[r]), SHIFTS[r])
        self.acc = acc
        self.length += arr.size
        return self

    def digest(self):
        out = bytearray(self.acc.to_bytes(WIDTH // 8, 'little'))
        for i, b in enumerate(self.length.to_bytes(8, 'little')):
            out[WIDTH // 8 - 8 + i] ^= b
        return bytes(out)

    def b64(self):
        return base64.b64encode(self.digest()).decode('ascii')

    def hex(self):
        """rclone `hashsum quickxor` prints this form (lower-case hex) unless --base64 is given."""
        return self.digest().hex()


def reference(data):
    """The plain byte-by-byte definition, for the proofs only (slow)."""
    acc = 0
    for i, b in enumerate(data):
        acc ^= _rotl(b, (SHIFT * i) % WIDTH)
    out = bytearray(acc.to_bytes(WIDTH // 8, 'little'))
    for i, b in enumerate(len(data).to_bytes(8, 'little')):
        out[WIDTH // 8 - 8 + i] ^= b
    return base64.b64encode(bytes(out)).decode('ascii')


def file_hash(path, chunk=64 * 1024 * 1024, form='hex'):
    h = QuickXor()
    with open(path, 'rb') as f:
        while True:
            block = f.read(chunk)
            if not block:
                break
            h.update(block)
    return h.hex() if form == 'hex' else h.b64()


if __name__ == '__main__':
    for name in sys.argv[1:]:
        print('%s  %s' % (file_hash(name), name))
