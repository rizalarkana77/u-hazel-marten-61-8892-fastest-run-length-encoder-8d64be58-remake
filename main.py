"""Fastest run-length encoder (remake).

Reads the single file in /input and writes its run-length encoding
(letter + decimal length of every maximal run) to /output/<id>.out.
Python 3.13, standard library only, no network.

Two paths, picked from a cheap sample of the input:

* Sparse long runs (alternating letters, repeating alphabet,
  random a-z, one huge run): most runs have length 1, so build the
  all-ones encoding ``a1b1c1...`` with a single strided bytearray
  assignment, locate the rare runs of length >= 2 through an
  adjacent-equality mask computed by big-int XOR at C speed, and
  splice the true counts into that template.  There is no Python
  work per run, and no ``re`` import (measured ~6 ms by itself).

* Dense long runs (random a/b, a/b/c, x/y/z, mixed short runs):
  a tight byte loop appending to a bytearray beats the regex,
  groupby and bytes.replace variants measured for this brief.
"""
import os

# bytes.translate table: byte 0 -> 1, every other byte -> 0.
_EQUAL_TABLE = b"\x01" + bytes(255)


def _equality_mask(data):
    """Return mask where mask[i] == 1 iff data[i] == data[i + 1].

    XOR-ing the data (as a little-endian big int) with itself
    shifted by one byte gives 0 exactly where neighbours match.
    The final byte is always 0, which terminates the last run.
    """
    value = int.from_bytes(data, "little")
    return (value ^ (value >> 8)).to_bytes(len(data), "little").translate(
        _EQUAL_TABLE
    )


def _encode_sparse(data):
    """Encode when almost every run has length 1 (splice path)."""
    n = len(data)
    mask = _equality_mask(data)
    template = bytearray(b"1" * (2 * n))
    template[0::2] = data
    template = bytes(template)
    pos = mask.find(1)
    if pos == -1:
        return template
    parts = []
    append = parts.append
    last = 0
    while pos != -1:
        end = mask.find(0, pos)
        if end == -1:
            end = n - 1
        # Run spans data[pos:end + 1].  Keep the template up to and
        # including its letter, then splice in the real count.
        append(template[last:2 * pos + 1])
        append(str(end - pos + 1).encode())
        last = 2 * (end + 1)
        pos = mask.find(1, end)
    append(template[last:])
    return b"".join(parts)


def _encode_dense(data):
    """Encode when long runs are common (byte-loop path).

    Iterating a memoryview yields ints without copying data[1:],
    and the append method is bound once outside the loop; both
    measurably trim the dense cases (random a/b, a/b/c, x/y/z).
    """
    out = bytearray()
    append = out.append
    prev = data[0]
    count = 1
    for ch in memoryview(data)[1:]:
        if ch == prev:
            count += 1
        else:
            append(prev)
            if count < 10:
                append(count + 48)
            else:
                out += str(count).encode()
            prev = ch
            count = 1
    append(prev)
    if count < 10:
        append(count + 48)
    else:
        out += str(count).encode()
    return bytes(out)


def encode(data):
    n = len(data)
    if n == 0:
        return b""
    if n < 8192:
        return _encode_dense(data)
    # Estimate the density of runs with length >= 2 from eight
    # slices spread across the input: each such run contributes
    # one b"\x01\x00" cluster boundary pattern to the mask.
    step = n // 8
    sample = b"".join(data[i:i + 1024] for i in range(0, n, step))
    clusters = _equality_mask(sample).count(b"\x01\x00")
    if clusters * 14 < len(sample):  # density below ~0.07
        return _encode_sparse(data)
    return _encode_dense(data)


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as handle:
        # Strip only the line ending (LF or CRLF), per the brief.
        data = handle.read().rstrip(b"\r\n")
    result = encode(data)
    os.makedirs("/output", exist_ok=True)
    stem = name.rsplit(".", 1)[0]
    with open("/output/" + stem + ".out", "wb") as handle:
        handle.write(result)


if __name__ == "__main__":
    main()
