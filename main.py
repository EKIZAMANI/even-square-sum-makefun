"""Sum of squares of the even integers on one input line.

The grader mounts a single case file at /input/<id>.in and expects the
answer at /output/<id>.out with the same <id>. For local process-driver
grading the directories come from MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR,
falling back to /input and /output. The output directory is created if
needed. Arithmetic is exact Python big-integer arithmetic throughout, so
1000-digit inputs square without any loss of precision; a bounded cache
of short tokens' squares only avoids repeating work on repeated values
and never changes the result.
"""

import os


def main() -> None:
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"

    names = [name for name in os.listdir(input_dir) if name.endswith(".in")]
    if not names:
        names = os.listdir(input_dir)
    case = sorted(names)[0]
    stem = case[:-3] if case.endswith(".in") else case

    with open(os.path.join(input_dir, case), "rb") as handle:
        tokens = handle.read().split()

    total = 0
    # Repeated values are common in some tests; caching a distinct even
    # token's square avoids reconverting and re-squaring it. The cache is
    # deliberately bounded, though: a test can hold 500,000 distinct huge
    # integers, and keeping every square would waste memory for values
    # that may never repeat. Only short tokens are cached, and only until
    # the cache reaches a fixed size; longer or later tokens are simply
    # converted each time they occur.
    squares = {}
    cached_square = squares.get
    for token in tokens:
        # Parity is decided by the last decimal digit. ASCII '0' is 48
        # (even), so the low bit of the last byte matches the digit's
        # parity. Odd tokens are skipped without a full int conversion.
        # This also handles 0 and -0 (last byte '0', square 0) and
        # negative values, whose sign does not affect the square.
        if token[-1] & 1 == 0:
            if len(token) <= 20:
                square = cached_square(token)
                if square is None:
                    value = int(token)
                    square = value * value
                    if len(squares) < 65536:
                        squares[token] = square
            else:
                value = int(token)
                square = value * value
            total += square

    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, stem + ".out"), "wb") as handle:
        handle.write(str(total).encode("ascii"))
        handle.write(b"\n")


if __name__ == "__main__":
    main()
