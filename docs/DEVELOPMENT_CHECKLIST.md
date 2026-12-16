# CST1510 CW2 development checklist

| Requirement | Implementation | Verification/status |
|---|---|---|
| Week 8 external data | `fetch_data.py`, `DataLoader`, `DataProcessor`, cleaned export | Automated processor and failed-request tests |
| Official data | DfT final 2025 collision CSV; coded values mapped from DfT data guide | URL and guide verified on GOV.UK, 16 Dec 2026 |
| Dataset approval | DfT STATS19 is outside the Week 8 suggested examples | **Outstanding: ask tutor for approval** |
| Week 9 auth | `AuthService`, bcrypt salt/hash/check | User tests |
| Week 10 database/CRUD | SQLite schema, parameterised SQL, owner-scoped notes | CRUD and ownership tests |
| Week 11 Streamlit | Protected pages, filters, charts, map, export | Manual launch check pending data import |
| Week 12 AI | Grounded context, optional secrets, error handling/mocking | AI tests |
| Test evidence | 12 observed automated tests after final run | `docs/TESTING_EVIDENCE.md` |
| Report/video | Draft and speaking notes | Personal reflections and screenshots remain student input |

## Data transformation record

Raw downloads remain under `DATA/collisions_2025_raw.csv`; cleaning writes a separate `collisions_2025_clean.csv`. The processor removes duplicate collision identifiers, rejects rows without a valid date or severity, converts numeric columns using coercion, records missing coordinates, maps public DfT codes, and records its counts in the import report.

## GenAI boundary

This project was created with AI-assisted planning, code drafting, testing guidance and documentation support. Before submission, the student must review every file, understand it, state this assistance honestly in the report, and comply with any tutor-specific Amber-rule restrictions.
