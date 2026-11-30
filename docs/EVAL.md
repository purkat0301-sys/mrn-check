# How mrn-check was checked

The check digit follows the ISO 6346 method published for MRNs by the Slovak Financial Directorate (an official customs administration note): each of the first 17 characters is given its ISO 6346 value (digits as themselves; A=10, B=12, skipping 11, 22 and 33), multiplied by 2 to the power of its position (starting at 0 on the left), the sum is taken modulo 11, and a remainder of 10 becomes 0.

- The published worked example `99IT9876AB8890120` produces remainder `9`, so the MRN is `99IT9876AB88901209`. The unit tests require that exact result.
- `make` and `check` agree on every body used in `eval/roundtrip.py`. A flipped check digit is rejected. CI runs this script.
- Letter values for A, B, K, L, U, V and Z are tested against the ISO 6346 table.
- A passing check digit means the number is well formed, not that customs issued it.

This is not a test against a live customs system or against the Commission's follow-up service.
