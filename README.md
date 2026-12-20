# Fastest Run-Length Encoder

![make.fun](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)
![rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/rizalarkana77/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58-remake/rank.svg)
![reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/rizalarkana77/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58-remake/reward.svg)

Entry for the make.fun bounty
[Fastest Run-Length Encoder](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58).

`main.py` (Python 3.13, standard library only, run as
`python3 -P -s main.py`) reads the single file in `/input`
(1..900,000 lowercase letters `a`-`z` plus a line ending) and
writes its run-length encoding to `/output/<id>.out`: every
maximal run becomes its letter followed by the decimal run
length, e.g. `aaabbc` -> `a3b2c1`, `abcd` -> `a1b1c1d1`,
`abba` -> `a1b2a1`, 900,000 `f`s -> `f900000`.

## How it is fast

The encoder samples eight slices of the input and estimates the
density of runs with length >= 2 from an adjacent-equality mask
computed by big-int XOR (`x ^ (x >> 8)`) at C speed:

- **Sparse long runs** (alternating letters, repeating alphabet,
  random a-z, one huge run): the all-ones encoding `a1b1c1...`
  is built with one strided bytearray assignment, and the few
  longer runs found in the mask are spliced in with their true
  counts. No Python work per run, and no `re` import.
- **Dense long runs** (random a/b, a/b/c, x/y/z, mixed short
  runs): a tight byte loop over a memoryview appending to a
  bytearray, which beats the regex/groupby/replace variants
  measured for this brief.

Local encode timings: alternating 205k ~0.8 ms, alphabet 200k
~0.8 ms, one run of 900k ~3.3 ms, random a-z 212k ~5.8 ms,
random a/b 378k ~26 ms, random a/b/c 705k ~52 ms.

## License

MIT — see [LICENSE](LICENSE).
