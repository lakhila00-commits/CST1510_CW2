# Testing evidence

Observed on 16 December 2026 using `.venv/bin/python -m pytest -v`: **23 passed** in 5.90 seconds.

| ID | Feature and purpose | Input | Expected and actual result | What would cause failure |
|---|---|---|---|---|
| T01 | Registration and hashing | Valid user/password | Account added; non-plaintext bcrypt hash stored. Passed. | Missing hash or plain storage |
| T02 | Validation/duplicate user | Duplicate and short values | Registration rejected. Passed. | No validation/UNIQUE handling |
| T03 | Login | Correct/wrong password | Correct accepted, wrong rejected. Passed. | Incorrect `checkpw` use |
| T04 | Injection defence | SQL-like username | Login rejected. Passed. | String-concatenated SQL |
| T05 | CRUD | Valid private record | Create/read/update/delete succeeds. Passed. | Broken transaction/query |
| T06 | Ownership | Second user ID | Update/delete rejected. Passed. | Missing user ID WHERE clause |
| T07 | Cleaning | Duplicate/coded fixture | Duplicate removed; codes mapped; invalid number null. Passed. | Missing dedupe/mapping |
| T08 | Required data fields | Missing speed limit | Validation error raised. Passed. | Missing schema validation |
| T09 | HTTP failure | Mock connection error | Clear runtime error raised. Passed. | Unhandled request error |
| T10 | Analytics | Two-row fixture | KPI and date/severity filter correct. Passed. | Incorrect filter/aggregation |
| T11 | AI mock | Fake client | Returned mocked answer. Passed. | Client integration error |
| T12 | AI no key | No key/client | Safe unavailable message. Passed. | Hard dependency on secret |
| T13 | Normalised IDs | Blank and whitespace IDs | Blank rejected; ` A1 ` / `A1` deduplicated. Passed. | Conversion before validation |
| T14 | Invalid data | Bad severity / negative casualties | No valid dataset accepted. Passed. | Invalid public records imported |
| T15 | Empty/conflicting data | Empty frame / alias collision | Clear validation error. Passed. | Unclear or corrupt schema handling |
| T16 | Empty dashboard | Empty selection / empty frame | No rows and average 0. Passed. | NaN KPI or ignored filter |
| T17 | Invalid note update | Blank required title | ValueError. Passed. | Create/update validation mismatch |
| T18 | Collision working copy | User-owned collision record | CRUD works; other user cannot update/delete. Passed. | Missing ownership WHERE clause |
| T19 | AI service failure | Mock client error | Friendly service message. Passed. | Unhandled provider exception |
| T20 | Repeat import | Same raw file twice | One collision remains; no destructive replacement. Passed. | Duplicate/destroyed dataset |
| T21 | Fresh initialisation | Empty DB + local raw CSV | Imports once, then reports ready. Passed. | Repeat download/import |
| T22 | Import rollback | Invalid source after valid import | Existing collision table remains intact. Passed. | Destructive failed import |
| T23 | Collision date validation | Invalid working-copy date | Create rejected with a clear validation error. Passed. | Invalid dates stored |

Integration evidence: the stricter verified DfT 2025 import completed successfully with 101,525 output rows, dates 2025-01-01 to 2025-12-31, 2 missing coordinates, no duplicate IDs, no invalid codes, and no removed out-of-range coordinates. SQL independently returned 101,525 rows: Fatal 1,453, Serious 25,191 and Slight 74,881. pandas calculated 127,883 casualties and 1.26 average casualties per collision. This was a real local run, not an automated test.
