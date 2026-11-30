> **Need to check a column of customs Movement Reference Numbers before you quote them on an invoice or a transit file? Start here.**
> mrn-check confirms that an MRN is eighteen characters (year, country, identifier and check digit) and that the check digit follows the ISO 6346 method used by EU and UK customs. It does not ask a customs system whether the declaration exists.

<div align="center">

# mrn-check

**Is this MRN well formed, and does the check digit agree?**

[![CI](https://github.com/purkat0301-sys/mrn-check/actions/workflows/ci.yml/badge.svg)](https://github.com/purkat0301-sys/mrn-check/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](pyproject.toml)
[![Dependencies: 0](https://img.shields.io/badge/dependencies-0-brightgreen.svg)](pyproject.toml)

<img src="docs/csv.svg" alt="mrn-check csv reporting a bad check digit, an unknown country prefix and a number that is too short" width="800">

<sub>Real output on the fictional file in <a href="examples">examples/</a>. Made with <a href="https://github.com/purkat0301-sys/readme-shots">readme-shots</a>.</sub>

</div>

---

## Why

An MRN is easy to mistype: eighteen characters, letters and digits mixed. The last character is a check digit, so most single-character errors can be caught locally before the number is reused as a previous-document reference or as evidence of exit. A passing number is **not** proof that customs accepted a declaration.

## Quick start

```bash
pip install git+https://github.com/purkat0301-sys/mrn-check

mrn-check code 99IT9876AB88901209
mrn-check make 99IT9876AB8890120
mrn-check csv declarations.csv
```

Spaces and hyphens are ignored. The CSV command looks for columns named `mrn`, `movement_ref` or `declaration`. Override with `--col`.

## What it checks

| Reason | Meaning |
|---|---|
| `bad-length` | Not exactly eighteen characters after spaces and hyphens are removed |
| `bad-format` | The year is not two digits, the country is not two letters, or a character is not A-Z or 0-9 |
| `unknown-country` | The country letters are not an ISO 3166-1 alpha-2 code (snapshot dated 2026-12-01), nor `AN`, `XK`, or `XI` (Northern Ireland, used on UK/EU MRNs) |
| `bad-check` | The last character is not the ISO 6346 check digit of the first seventeen |

The structure is the one in the Union Customs Code implementing rules: two year digits, a country code, a thirteen-character identifier, and a check digit. Older MRNs with a digit in the 17th position and newer ones with a procedure letter are both accepted if the check digit agrees.

Exit codes: `0` all ok, `1` one or more bad numbers, `2` usage or read error.

## Use it in CI

```yaml
- run: pip install git+https://github.com/purkat0301-sys/mrn-check
- run: mrn-check csv declarations.csv
```

## Limitations

- A correct check digit does not mean the declaration exists, is still open, or belongs to this shipment. Only the issuing customs authority can confirm that.
- The country list is a dated snapshot, not a live ISO feed.
- Procedure letters are not interpreted in 0.1.0.
- Tested on the published worked example and made-up tables, not on a live customs extract.

## Compared with other options

A GitHub search on 2026-12-01 found no dedicated MRN CSV checker. Online MRN follow-up pages contact a customs service; mrn-check is a local format and check-digit test and sends nothing.

Related: [unlocode-check](https://github.com/purkat0301-sys/unlocode-check), [incoterm-check](https://github.com/purkat0301-sys/incoterm-check), [pack-csv](https://github.com/purkat0301-sys/pack-csv).

## Develop

```bash
python -m pip install -r requirements-dev.txt -e .
python -m pytest
```

Dependencies are pinned in `requirements-dev.txt`, and the workflow actions are pinned to commit SHAs. Plan: [ROADMAP.md](ROADMAP.md). Changes: [CHANGELOG.md](CHANGELOG.md). How it was checked: [docs/EVAL.md](docs/EVAL.md).

## License

MIT, see [LICENSE](LICENSE).
