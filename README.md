# SQL Knowledge Base - Epic Clarity Silver Layer

A Databricks App built with Plotly Dash for searching, browsing, and discovering SQL patterns for the Epic Clarity reporting database.

## Features

- **Global Search** - Fuzzy search across tables, columns, SQL patterns, and clinical domains
- **Table Reference** - Complete documentation for 20+ Clarity tables with key columns, joins, and notes
- **SQL Pattern Library** - 10+ proven query patterns with difficulty levels and tags
- **Clinical Domains** - Browse by domain: Patient Demographics, Encounters, Orders, Medications, ADT, etc.

## Project Structure

```
sqlkb-silver-epic-clarity/
├── app.py                  # Main Dash application
├── app.yaml                # Databricks App entry point
├── databricks.yml          # DAB deployment config
├── requirements.txt        # Python dependencies
├── data/
│   └── clarity_kb.py       # Knowledge base: tables, SQL patterns, domains
└── README.md
```

## Local Development

```bash
pip install -r requirements.txt
python app.py
# Open http://localhost:8050
```

## Deploy to Databricks

```bash
databricks bundle validate
databricks bundle deploy
databricks bundle run sqlkb_epic_clarity
```

## Clinical Domains Covered

| Domain | Tables | Patterns |
|--------|--------|----------|
| Patient Demographics | PATIENT, PATIENT_3, IDENTITY_ID | Demographics summary |
| Encounters & Visits | PAT_ENC, PAT_ENC_HSP | ED throughput, readmissions |
| Orders & Results | ORDER_PROC, ORDER_RESULTS, CLARITY_EAP | Lab trending |
| Diagnoses & Problems | PROBLEM_LIST, PAT_ENC_DX, CLARITY_EDG | Top diagnoses by dept |
| Medications & Pharmacy | ORDER_MED, MAR_ADMIN_INFO | MAR compliance |
| Procedures & Surgeries | OR_LOG | OR utilization |
| Scheduling | V_SCHED_APPT | No-show rates |
| Bed Management & ADT | HSP_TRANSACTIONS | Census calculation |
| Provider & Staff | CLARITY_SER, CLARITY_DEP | Provider productivity |
| Billing & Claims | HSP_ACCT_DX_LIST | - |
| Clinical Documentation | HNO_INFO | - |
| Referrals | REFERRAL | - |
