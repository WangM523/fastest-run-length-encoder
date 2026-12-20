"""Fastest run-length encoder.

Reads the one .in file in MAKEFUN_INPUT_DIR (default /input): one line of
lowercase letters. Writes its run-length encoding (aaabbc -> a3b2c1) to the
matching .out file in MAKEFUN_OUTPUT_DIR (default /output).

Speed: interleave every letter with a '1' (a single C-level strided copy),
so a one-letter run is already finished. A regex then collapses each
repeated pair c1c1... into c<count>; the regex engine does the scanning in
C and the replacement function runs only once per run of length >= 2.
Counts up to 512 are cached as bytes.
"""
import os
import re

_COUNTS = [str(i).encode() for i in range(513)]
_RUN = re.compile(rb"(?P<c>.)1(?:(?P=c)1)+", re.S)


def encode(data):
    # One run covering the whole line: the regex below would walk every
    # repeated pair, so answer directly (checked exactly with count()).
    if (
        len(data) > 8192
        and data[:4096] == data[:1] * 4096
        and data[-4096:] == data[:1] * 4096
        and data.count(data[:1]) == len(data)
    ):
        return data[:1] + str(len(data)).encode()
    s = bytearray(b"1") * (len(data) * 2)
    s[::2] = data
    return _RUN.sub(
        lambda m: m[1]
        + (_COUNTS[n] if (n := len(m[0]) >> 1) < 513 else str(n).encode()),
        s,
    )


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = next(f for f in os.listdir(in_dir) if f.endswith(".in"))
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read().strip()
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as fh:
        fh.write(encode(data) + b"\n")


if __name__ == "__main__":
    main()
