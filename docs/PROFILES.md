# Locale profiles

Each profile runs shared structural checks. The profile identifier is included in reports, and original passing/failing samples exercise the same placeholder checks for each locale. No profile proves linguistic correctness or requires a certain letter to occur in every string.

| Locale | Tested script / sample | Structural sample | Glyph coverage | Linguistic QA |
| --- | --- | --- | --- | --- |
| `mn` | Mongolian Cyrillic; `ӨөҮү` | PASS and missing-placeholder FAIL | Not tested | Not performed |
| `kk` | Kazakh Cyrillic; `ӘәҚқҢңӨөҰұҮүҺһІі` | PASS and missing-placeholder FAIL | Not tested | Not performed |
| `uk` | Ukrainian Cyrillic; `ЄєІіЇїҐґ` | PASS and missing-placeholder FAIL | Not tested | Not performed |
| `ru` | Russian Cyrillic; `Ёё` | PASS and missing-placeholder FAIL | Not tested | Not performed |
| `ky` | Kyrgyz Cyrillic; `ҢңӨөҮү` | PASS and missing-placeholder FAIL | Not tested | Not performed |
| `ja` | Japanese kana and kanji; `かな漢字` | PASS and missing-placeholder FAIL | Not tested | Not performed |
| `ko` | Hangul; `한글` | PASS and missing-placeholder FAIL | Not tested | Not performed |
| `zh` | Simplified Chinese (`zh-Hans`); `中文，！` | PASS and missing-placeholder FAIL | Not tested | Not performed |

Mongolian code points checked explicitly: `Ө` U+04E8, `ө` U+04E9, `Ү` U+04AE, `ү` U+04AF. The tool verifies UTF-8 decoding and can warn about non-NFC text; it does not check installed fonts, glyph rendering, script completeness, translation fluency, or cultural correctness.

