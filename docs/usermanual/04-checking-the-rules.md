# Checking the rules

[← Manual](README.md) · [Project README](../../README.md)

The same data gives different results at different times:

| `--at` | Result |
|---|---|
| `2026-11-24T15:14:59Z` | R2: not checked in yet |
| `2026-11-25T12:00:00Z` | no findings |
| `2026-11-28T00:00:00Z` | R2: no reservation covers this time |

![When a mobile key may stay active](../diagrams/key-entitlement-state.svg)

Break the data and watch each rule fire with the [recipes](../how-to.md). The rules are explained in
[Rules](../rules.md).

Next: [Asking questions](05-asking-questions.md)
