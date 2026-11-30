"""Generate many MRNs and confirm check() agrees with make() and the published example."""
from __future__ import annotations

from mrn_check.mrn import check, iso6346_check, iso6346_value, make

BODIES = [
    "99IT9876AB8890120",
    "26DE1234567890ABC",
    "25GBAAAA11111111A",
    "24NL0000000000001",
    "26FRZZZZZZZZZZZZZ",
    "23BEA1B2C3D4E5F6J",
    "26XIABCDE1234567J",
    "22ATEXPORT1234567",
    "21PLIMPORT999999A",
    "20CHTRANSIT00000J",
]
# a block of numeric identifiers
for i in range(0, 400, 3):
    BODIES.append(f"26DE{i:013d}")


def remainder(body: str) -> int:
    total = sum(iso6346_value(ch) * (2 ** i) for i, ch in enumerate(body))
    return total % 11


def main() -> int:
    n = 0
    rems = set()
    for body in BODIES:
        built = make(body)
        r = check(built)
        assert r.ok and r.expected_check == iso6346_check(body)
        rems.add(remainder(body))
        wrong = str((int(r.check_digit) + 1) % 10)
        bad = check(body + wrong)
        assert not bad.ok
        n += 1
    official = check("99IT9876AB88901209")
    assert official.ok
    print(f"{n} generated MRNs: make and check agree; a flipped check digit is rejected")
    print("published example 99IT9876AB88901209: ok")
    print(f"remainders seen in this run: {sorted(rems)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
