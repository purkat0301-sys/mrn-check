"""EU/UK customs Movement Reference Numbers: structure and ISO 6346 check."""
from __future__ import annotations

import re
from dataclasses import dataclass

# ISO 3166-1 alpha-2 (snapshot from iso-codes, 2026-12-01) plus withdrawn AN,
# user-assigned XK, and XI (Northern Ireland), which appears on UK/EU customs MRNs.
COUNTRY_PREFIXES: frozenset[str] = frozenset((
    "AD", "AE", "AF", "AG", "AI", "AL", "AM", "AN", "AO", "AQ", "AR", "AS", "AT", "AU", "AW", "AX",
    "AZ", "BA", "BB", "BD", "BE", "BF", "BG", "BH", "BI", "BJ", "BL", "BM", "BN", "BO", "BQ", "BR",
    "BS", "BT", "BV", "BW", "BY", "BZ", "CA", "CC", "CD", "CF", "CG", "CH", "CI", "CK", "CL", "CM",
    "CN", "CO", "CR", "CU", "CV", "CW", "CX", "CY", "CZ", "DE", "DJ", "DK", "DM", "DO", "DZ", "EC",
    "EE", "EG", "EH", "ER", "ES", "ET", "FI", "FJ", "FK", "FM", "FO", "FR", "GA", "GB", "GD", "GE",
    "GF", "GG", "GH", "GI", "GL", "GM", "GN", "GP", "GQ", "GR", "GS", "GT", "GU", "GW", "GY", "HK",
    "HM", "HN", "HR", "HT", "HU", "ID", "IE", "IL", "IM", "IN", "IO", "IQ", "IR", "IS", "IT", "JE",
    "JM", "JO", "JP", "KE", "KG", "KH", "KI", "KM", "KN", "KP", "KR", "KW", "KY", "KZ", "LA", "LB",
    "LC", "LI", "LK", "LR", "LS", "LT", "LU", "LV", "LY", "MA", "MC", "MD", "ME", "MF", "MG", "MH",
    "MK", "ML", "MM", "MN", "MO", "MP", "MQ", "MR", "MS", "MT", "MU", "MV", "MW", "MX", "MY", "MZ",
    "NA", "NC", "NE", "NF", "NG", "NI", "NL", "NO", "NP", "NR", "NU", "NZ", "OM", "PA", "PE", "PF",
    "PG", "PH", "PK", "PL", "PM", "PN", "PR", "PS", "PT", "PW", "PY", "QA", "RE", "RO", "RS", "RU",
    "RW", "SA", "SB", "SC", "SD", "SE", "SG", "SH", "SI", "SJ", "SK", "SL", "SM", "SN", "SO", "SR",
    "SS", "ST", "SV", "SX", "SY", "SZ", "TC", "TD", "TF", "TG", "TH", "TJ", "TK", "TL", "TM", "TN",
    "TO", "TR", "TT", "TV", "TW", "TZ", "UA", "UG", "UM", "US", "UY", "UZ", "VA", "VC", "VE", "VG",
    "VI", "VN", "VU", "WF", "WS", "XI", "XK", "YE", "YT", "ZA", "ZM", "ZW",
))


def iso6346_value(ch: str) -> int:
    """Numeric value of a character under ISO 6346 (A=10, skip 11/22/33)."""
    if "0" <= ch <= "9":
        return int(ch)
    if not ("A" <= ch <= "Z"):
        raise ValueError(f"not an ISO 6346 character: {ch!r}")
    v = 10
    for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        if v % 11 == 0:
            v += 1
        if c == ch:
            return v
        v += 1
    raise ValueError(f"not an ISO 6346 character: {ch!r}")


def iso6346_check(body: str) -> str:
    """Check digit for a 17-character MRN body (ISO 6346, powers of two)."""
    if len(body) != 17:
        raise ValueError(f"MRN body must be 17 characters, got {len(body)}")
    total = sum(iso6346_value(ch) * (2 ** i) for i, ch in enumerate(body))
    r = total % 11
    return "0" if r == 10 else str(r)


@dataclass(frozen=True)
class Result:
    raw: str
    compact: str
    ok: bool
    reason: str  # ok, empty, bad-length, bad-format, unknown-country, bad-check
    year: str = ""
    country: str = ""
    check_digit: str = ""
    expected_check: str = ""


def compact(s: str) -> str:
    return re.sub(r"[\s\-]", "", s).upper()


def make(body: str) -> str:
    c = compact(body)
    if len(c) == 18 and c[-1].isdigit():
        c = c[:17]
    if not re.fullmatch(r"[0-9]{2}[A-Z]{2}[A-Z0-9]{13}", c):
        raise ValueError(f"MRN body must be year + country + 13 characters, got {body!r}")
    return c + iso6346_check(c)


def check(s: str) -> Result:
    raw = s
    c = compact(s)
    if c == "":
        return Result(raw, c, False, "empty")
    if len(c) != 18:
        return Result(raw, c, False, "bad-length")
    if not re.fullmatch(r"[0-9]{2}[A-Z]{2}[A-Z0-9]{14}", c):
        return Result(raw, c, False, "bad-format")
    year, country, cd = c[:2], c[2:4], c[17]
    if country not in COUNTRY_PREFIXES:
        return Result(raw, c, False, "unknown-country", year, country, cd)
    if not cd.isdigit():
        return Result(raw, c, False, "bad-format", year, country, cd)
    expected = iso6346_check(c[:17])
    if cd != expected:
        return Result(raw, c, False, "bad-check", year, country, cd, expected)
    return Result(raw, c, True, "ok", year, country, cd, expected)
