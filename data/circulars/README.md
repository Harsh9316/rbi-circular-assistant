# Circulars (not committed)

Download these from rbi.org.in (Master Directions) and save them here with these file names, then run
`python -m rbi_assistant.ingest data/circulars`:

| File name | Document |
|---|---|
| `hfc_directions_2025.pdf` | Reserve Bank of India (Housing Finance Companies) Directions, 2025 (updated as on Oct 1, 2026) |
| `nbfc_credit_facilities_2025.pdf` | Reserve Bank of India (NBFCs - Credit Facilities) Directions, 2025 |
| `digital_lending_2025.pdf` | Reserve Bank of India (Digital Lending) Directions, 2025 |
| `nbfc_registration_scale_based_2025.pdf` | Reserve Bank of India (NBFCs - Registration, Exemptions and Framework for Scale Based Regulation) Directions, 2025 |

The PDFs are public RBI documents but are not redistributed here, and RBI may amend them. Check the current
version before relying on any figure. `tests/test_rules_sources.py` is skipped when the PDFs are absent.
