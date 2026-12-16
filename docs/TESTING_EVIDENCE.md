# Testing evidence

Observed on 16 December 2026 using `.venv/bin/python -m pytest -v`: **12 passed** in 3.51 seconds.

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

Integration evidence: the verified DfT 2025 download and import completed successfully with 101,525 output rows, dates 2025-01-01 to 2025-12-31, and 2 rows missing coordinates. This was a real local run, not an automated test.
