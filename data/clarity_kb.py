"""
Epic Clarity Silver Layer Knowledge Base

Contains table metadata, SQL patterns, and clinical domain mappings
for the Epic Clarity reporting database.
"""

CLINICAL_DOMAINS = [
    "Patient Demographics",
    "Encounters & Visits",
    "Orders & Results",
    "Diagnoses & Problems",
    "Medications & Pharmacy",
    "Procedures & Surgeries",
    "Scheduling & Appointments",
    "Billing & Claims",
    "Provider & Staff",
    "Clinical Documentation",
    "Bed Management & ADT",
    "Referrals & Authorizations",
]

CLARITY_TABLES = [
    {
        "table": "PATIENT",
        "schema": "silver_epic_clarity",
        "domain": "Patient Demographics",
        "description": "Core patient demographics table. One row per patient. Contains MRN, name, DOB, gender, race, ethnicity, address, phone, and primary care provider.",
        "key_columns": ["PAT_ID", "PAT_MRN_ID", "PAT_NAME", "BIRTH_DATE", "SEX_C", "ADD_LINE_1", "CITY", "STATE_C", "ZIP"],
        "primary_key": "PAT_ID",
        "row_estimate": "5M+",
        "update_frequency": "Real-time (ADT feed)",
        "common_joins": ["PAT_ENC via PAT_ID", "PATIENT_3 via PAT_ID", "PATIENT_4 via PAT_ID", "IDENTITY_ID via PAT_ID"],
        "notes": "PAT_ID is the internal Epic ID. PAT_MRN_ID is the medical record number. Sex, race, ethnicity stored as category codes (_C suffix) - join to ZC_ tables for descriptions.",
    },
    {
        "table": "PATIENT_3",
        "schema": "silver_epic_clarity",
        "domain": "Patient Demographics",
        "description": "Extended patient demographics - SSN, mother's name, language, interpreter needs, religion, marital status, and additional contact info.",
        "key_columns": ["PAT_ID", "LANGUAGE_C", "MARITAL_STATUS_C", "RELIGION_C", "IS_INTERPRETER_NEED_YN"],
        "primary_key": "PAT_ID",
        "row_estimate": "5M+",
        "update_frequency": "Real-time",
        "common_joins": ["PATIENT via PAT_ID"],
        "notes": "1:1 extension of PATIENT table. Contains sensitive fields (SSN) - apply masking policies.",
    },
    {
        "table": "IDENTITY_ID",
        "schema": "silver_epic_clarity",
        "domain": "Patient Demographics",
        "description": "Patient identity crosswalk table. Maps PAT_ID to various external identifiers (MRN, SSN, insurance IDs).",
        "key_columns": ["PAT_ID", "LINE", "IDENTITY_TYPE_ID", "IDENTITY_ID"],
        "primary_key": "PAT_ID, LINE",
        "row_estimate": "20M+",
        "update_frequency": "Real-time",
        "common_joins": ["PATIENT via PAT_ID", "ZC_IDENTITY_TYPE via IDENTITY_TYPE_ID"],
        "notes": "Multi-row per patient. Filter by IDENTITY_TYPE_ID to get specific ID types (e.g., type 0 = MRN).",
    },
    {
        "table": "PAT_ENC",
        "schema": "silver_epic_clarity",
        "domain": "Encounters & Visits",
        "description": "Patient encounters/visits master table. One row per encounter. Contains visit type, department, dates, providers, disposition, and admit/discharge info.",
        "key_columns": ["PAT_ENC_CSN_ID", "PAT_ID", "CONTACT_DATE", "ENC_TYPE_C", "DEPARTMENT_ID", "VISIT_PROV_ID", "DISCH_DISP_C", "HOSP_ADMSN_TIME", "HOSP_DISCH_TIME"],
        "primary_key": "PAT_ENC_CSN_ID",
        "row_estimate": "50M+",
        "update_frequency": "Real-time (ADT feed)",
        "common_joins": ["PATIENT via PAT_ID", "CLARITY_DEP via DEPARTMENT_ID", "CLARITY_SER via VISIT_PROV_ID", "PAT_ENC_HSP via PAT_ENC_CSN_ID"],
        "notes": "PAT_ENC_CSN_ID = Contact Serial Number, globally unique encounter ID. ENC_TYPE_C: 1=Office Visit, 2=Procedure, 3=Hospital Encounter, 50=Telephone, 101=ED Visit.",
    },
    {
        "table": "PAT_ENC_HSP",
        "schema": "silver_epic_clarity",
        "domain": "Encounters & Visits",
        "description": "Hospital encounter details. Extension of PAT_ENC for inpatient/ED stays. Contains admit source, discharge disposition, LOS, acuity, bed assignments.",
        "key_columns": ["PAT_ENC_CSN_ID", "ADMIT_SOURCE_C", "DISCH_DISP_C", "ED_DISPOSITION_C", "ACUITY_LEVEL_C", "ADT_PAT_CLASS_C", "EXP_LEN_OF_STAY"],
        "primary_key": "PAT_ENC_CSN_ID",
        "row_estimate": "10M+",
        "update_frequency": "Real-time",
        "common_joins": ["PAT_ENC via PAT_ENC_CSN_ID", "CLARITY_DEP via DEPARTMENT_ID"],
        "notes": "Only populated for hospital encounters (IP, ED, observation). Join to PAT_ENC for the full picture. ADT_PAT_CLASS_C differentiates IP vs ED vs OBS.",
    },
    {
        "table": "HSP_TRANSACTIONS",
        "schema": "silver_epic_clarity",
        "domain": "Bed Management & ADT",
        "description": "ADT event log. Every admit, discharge, transfer event. Core table for census and patient flow analysis.",
        "key_columns": ["EVENT_ID", "PAT_ENC_CSN_ID", "PAT_ID", "EVENT_TYPE_C", "EVENT_TIME", "DEPARTMENT_ID", "BED_ID", "FROM_BASE_CLASS_C", "TO_BASE_CLASS_C"],
        "primary_key": "EVENT_ID",
        "row_estimate": "100M+",
        "update_frequency": "Real-time",
        "common_joins": ["PAT_ENC via PAT_ENC_CSN_ID", "CLARITY_DEP via DEPARTMENT_ID", "CLARITY_BED via BED_ID"],
        "notes": "EVENT_TYPE_C: 1=Admission, 2=Discharge, 3=Transfer In, 4=Transfer Out, 5=Census, 6=Leave of Absence. Critical for census calculations.",
    },
    {
        "table": "ORDER_PROC",
        "schema": "silver_epic_clarity",
        "domain": "Orders & Results",
        "description": "Procedure orders table. Contains lab, imaging, and other orders. Links to results via ORDER_PROC_ID.",
        "key_columns": ["ORDER_PROC_ID", "PAT_ENC_CSN_ID", "PAT_ID", "PROC_ID", "PROC_CODE", "ORDER_TIME", "ORDER_STATUS_C", "LAB_STATUS_C", "RESULT_TIME", "AUTHRZING_PROV_ID"],
        "primary_key": "ORDER_PROC_ID",
        "row_estimate": "200M+",
        "update_frequency": "Real-time",
        "common_joins": ["PAT_ENC via PAT_ENC_CSN_ID", "ORDER_RESULTS via ORDER_PROC_ID", "CLARITY_EAP via PROC_ID"],
        "notes": "Covers labs, radiology, pathology, and other procedure-type orders. ORDER_STATUS_C: 2=Sent, 3=Preliminary, 4=Final, 5=Completed.",
    },
    {
        "table": "ORDER_RESULTS",
        "schema": "silver_epic_clarity",
        "domain": "Orders & Results",
        "description": "Lab/procedure results. Contains component-level results with values, units, reference ranges, and abnormal flags.",
        "key_columns": ["ORDER_PROC_ID", "LINE", "COMPONENT_ID", "ORD_VALUE", "ORD_NUM_VALUE", "REFERENCE_UNIT", "REFERENCE_LOW", "REFERENCE_HIGH", "RESULT_FLAG_C"],
        "primary_key": "ORDER_PROC_ID, LINE",
        "row_estimate": "500M+",
        "update_frequency": "Real-time",
        "common_joins": ["ORDER_PROC via ORDER_PROC_ID", "CLARITY_COMPONENT via COMPONENT_ID"],
        "notes": "Multi-row per order. LINE is the result component sequence. RESULT_FLAG_C indicates abnormal (High, Low, Critical). ORD_NUM_VALUE for numeric comparisons.",
    },
    {
        "table": "CLARITY_EAP",
        "schema": "silver_epic_clarity",
        "domain": "Orders & Results",
        "description": "Enterprise Access Point - procedure/order catalog. Master list of all orderable items with CPT codes and descriptions.",
        "key_columns": ["PROC_ID", "PROC_NAME", "PROC_CODE", "PROC_CAT_ID"],
        "primary_key": "PROC_ID",
        "row_estimate": "100K+",
        "update_frequency": "Weekly",
        "common_joins": ["ORDER_PROC via PROC_ID"],
        "notes": "Reference table for order catalog. PROC_CODE often contains CPT or internal codes.",
    },
    {
        "table": "PROBLEM_LIST",
        "schema": "silver_epic_clarity",
        "domain": "Diagnoses & Problems",
        "description": "Active problem list for patients. Contains ICD-10/SNOMED codes, onset dates, status, and managing provider.",
        "key_columns": ["PROBLEM_LIST_ID", "PAT_ID", "DX_ID", "DATE_OF_ENTRY", "PROBLEM_STATUS_C", "NOTED_DATE", "RESOLVED_DATE"],
        "primary_key": "PROBLEM_LIST_ID",
        "row_estimate": "50M+",
        "update_frequency": "Real-time",
        "common_joins": ["PATIENT via PAT_ID", "CLARITY_EDG via DX_ID"],
        "notes": "PROBLEM_STATUS_C: 1=Active, 2=Resolved, 3=Deleted. Always filter to active status for current problem lists.",
    },
    {
        "table": "PAT_ENC_DX",
        "schema": "silver_epic_clarity",
        "domain": "Diagnoses & Problems",
        "description": "Encounter-level diagnoses. Links diagnosis codes to specific encounters with primary/secondary indicators.",
        "key_columns": ["PAT_ENC_CSN_ID", "LINE", "DX_ID", "PRIMARY_DX_YN"],
        "primary_key": "PAT_ENC_CSN_ID, LINE",
        "row_estimate": "100M+",
        "update_frequency": "Real-time",
        "common_joins": ["PAT_ENC via PAT_ENC_CSN_ID", "CLARITY_EDG via DX_ID"],
        "notes": "Multi-row per encounter. PRIMARY_DX_YN='Y' for the principal diagnosis. LINE ordering reflects diagnosis priority.",
    },
    {
        "table": "CLARITY_EDG",
        "schema": "silver_epic_clarity",
        "domain": "Diagnoses & Problems",
        "description": "Epic diagnosis grouper - master diagnosis reference table. Maps internal DX_ID to ICD-10 codes and descriptions.",
        "key_columns": ["DX_ID", "DX_NAME", "CURRENT_ICD10_LIST", "REF_BILL_CODE"],
        "primary_key": "DX_ID",
        "row_estimate": "500K+",
        "update_frequency": "Monthly",
        "common_joins": ["PAT_ENC_DX via DX_ID", "PROBLEM_LIST via DX_ID", "EDG_CURRENT_ICD10 via DX_ID"],
        "notes": "DX_ID is Epic's internal diagnosis ID. CURRENT_ICD10_LIST contains the mapped ICD-10 code. Use EDG_CURRENT_ICD10 for the many-to-many ICD mapping.",
    },
    {
        "table": "ORDER_MED",
        "schema": "silver_epic_clarity",
        "domain": "Medications & Pharmacy",
        "description": "Medication orders. Contains drug name, dose, route, frequency, start/end dates, prescribing provider, and order status.",
        "key_columns": ["ORDER_MED_ID", "PAT_ENC_CSN_ID", "PAT_ID", "MEDICATION_ID", "MED_ROUTE_C", "HV_DOSE_UNIT_C", "START_DATE", "END_DATE", "ORDERING_DATE", "ORD_PROV_ID"],
        "primary_key": "ORDER_MED_ID",
        "row_estimate": "200M+",
        "update_frequency": "Real-time",
        "common_joins": ["PAT_ENC via PAT_ENC_CSN_ID", "CLARITY_MEDICATION via MEDICATION_ID"],
        "notes": "Covers inpatient, outpatient, and discharge medications. Join to MAR (Medication Administration Record) for actual administration data.",
    },
    {
        "table": "MAR_ADMIN_INFO",
        "schema": "silver_epic_clarity",
        "domain": "Medications & Pharmacy",
        "description": "Medication Administration Record. Tracks actual medication administration events - who gave what drug, when, dose, and route.",
        "key_columns": ["ORDER_MED_ID", "LINE", "MAR_ACTION_C", "TAKEN_TIME", "DOSE", "DOSE_UNIT_C", "MAR_ENC_CSN"],
        "primary_key": "ORDER_MED_ID, LINE",
        "row_estimate": "500M+",
        "update_frequency": "Real-time",
        "common_joins": ["ORDER_MED via ORDER_MED_ID"],
        "notes": "MAR_ACTION_C: 1=Given, 2=New Bag, 6=Missed, 7=Refused, 8=Held. Filter MAR_ACTION_C=1 for actual administrations.",
    },
    {
        "table": "OR_LOG",
        "schema": "silver_epic_clarity",
        "domain": "Procedures & Surgeries",
        "description": "Operating room log. Contains surgery details - case times, room, surgeon, anesthesia type, ASA class.",
        "key_columns": ["LOG_ID", "PAT_ID", "PAT_ENC_CSN_ID", "SURGERY_DATE", "SCHED_START_TIME", "IN_OR_DTTM", "OUT_OR_DTTM", "PRIMARY_PHYSICIAN_ID", "ROOM_ID"],
        "primary_key": "LOG_ID",
        "row_estimate": "5M+",
        "update_frequency": "Real-time",
        "common_joins": ["PAT_ENC via PAT_ENC_CSN_ID", "OR_LOG_ALL_PROCS via LOG_ID", "CLARITY_SER via PRIMARY_PHYSICIAN_ID"],
        "notes": "One row per surgical case. Join to OR_LOG_ALL_PROCS for the list of procedures performed in each case.",
    },
    {
        "table": "CLARITY_SER",
        "schema": "silver_epic_clarity",
        "domain": "Provider & Staff",
        "description": "Provider master table. Contains provider demographics, NPI, specialty, department affiliations, and credentials.",
        "key_columns": ["PROV_ID", "PROV_NAME", "NPI", "PROV_TYPE_C", "ACTIVE_STATUS_C"],
        "primary_key": "PROV_ID",
        "row_estimate": "100K+",
        "update_frequency": "Weekly",
        "common_joins": ["PAT_ENC via VISIT_PROV_ID", "ORDER_PROC via AUTHRZING_PROV_ID", "ORDER_MED via ORD_PROV_ID"],
        "notes": "PROV_ID is the internal provider ID. Join to SER_SPEC for specialties. PROV_TYPE_C differentiates physicians, nurses, etc.",
    },
    {
        "table": "CLARITY_DEP",
        "schema": "silver_epic_clarity",
        "domain": "Provider & Staff",
        "description": "Department master table. Contains department name, specialty, location, service area, and revenue center info.",
        "key_columns": ["DEPARTMENT_ID", "DEPARTMENT_NAME", "SPECIALTY_C", "REV_LOC_ID", "SERV_AREA_ID"],
        "primary_key": "DEPARTMENT_ID",
        "row_estimate": "10K+",
        "update_frequency": "Weekly",
        "common_joins": ["PAT_ENC via DEPARTMENT_ID", "HSP_TRANSACTIONS via DEPARTMENT_ID"],
        "notes": "Reference table for departments. Join to ZC_DEP_SPECIALTY for specialty descriptions.",
    },
    {
        "table": "V_SCHED_APPT",
        "schema": "silver_epic_clarity",
        "domain": "Scheduling & Appointments",
        "description": "Scheduled appointments view. Contains appointment date, time, duration, status, provider, department, and visit type.",
        "key_columns": ["PAT_ENC_CSN_ID", "PAT_ID", "APPT_TIME", "APPT_STATUS_C", "DEPARTMENT_ID", "PROV_ID", "APPT_LENGTH", "VISIT_TYPE_ID"],
        "primary_key": "PAT_ENC_CSN_ID",
        "row_estimate": "50M+",
        "update_frequency": "Real-time",
        "common_joins": ["PATIENT via PAT_ID", "CLARITY_DEP via DEPARTMENT_ID", "CLARITY_SER via PROV_ID"],
        "notes": "APPT_STATUS_C: 1=Scheduled, 2=Completed, 3=Cancelled, 4=No Show. Use for no-show rate analytics and scheduling optimization.",
    },
    {
        "table": "HSP_ACCT_DX_LIST",
        "schema": "silver_epic_clarity",
        "domain": "Billing & Claims",
        "description": "Hospital account diagnosis list for billing. Maps diagnoses to hospital accounts with DRG and billing codes.",
        "key_columns": ["HSP_ACCOUNT_ID", "LINE", "DX_ID"],
        "primary_key": "HSP_ACCOUNT_ID, LINE",
        "row_estimate": "50M+",
        "update_frequency": "Daily",
        "common_joins": ["HSP_ACCOUNT via HSP_ACCOUNT_ID", "CLARITY_EDG via DX_ID"],
        "notes": "Used for billing/claims analysis. LINE=1 is typically the principal diagnosis for the hospital account.",
    },
    {
        "table": "HNO_INFO",
        "schema": "silver_epic_clarity",
        "domain": "Clinical Documentation",
        "description": "Clinical notes header. Contains note type, author, filing date, encounter link, and status.",
        "key_columns": ["NOTE_ID", "PAT_ENC_CSN_ID", "PAT_ID", "NOTE_TYPE", "ENTRY_INSTANT_DTTM", "AUTH_PROV_ID", "NOTE_STATUS_C"],
        "primary_key": "NOTE_ID",
        "row_estimate": "100M+",
        "update_frequency": "Real-time",
        "common_joins": ["PAT_ENC via PAT_ENC_CSN_ID", "CLARITY_SER via AUTH_PROV_ID"],
        "notes": "Note text is in HNO_NOTE_TEXT (separate table). NOTE_STATUS_C: 1=Signed, 2=Unsigned, 4=Addended. Filter for signed notes in most analyses.",
    },
    {
        "table": "REFERRAL",
        "schema": "silver_epic_clarity",
        "domain": "Referrals & Authorizations",
        "description": "Referral orders and tracking. Contains referral reason, status, referring/referred-to providers, and authorization details.",
        "key_columns": ["REFERRAL_ID", "PAT_ID", "PAT_ENC_CSN_ID", "REFERRING_PROV_ID", "RFL_STATUS_C", "REFERRAL_DATE", "AUTH_NUM"],
        "primary_key": "REFERRAL_ID",
        "row_estimate": "10M+",
        "update_frequency": "Real-time",
        "common_joins": ["PAT_ENC via PAT_ENC_CSN_ID", "CLARITY_SER via REFERRING_PROV_ID"],
        "notes": "RFL_STATUS_C tracks referral lifecycle: open, scheduled, completed, cancelled.",
    },
]

SQL_PATTERNS = [
    {
        "title": "Active Patient Census by Department",
        "domain": "Bed Management & ADT",
        "description": "Calculates current inpatient census by department using ADT events. Sums admissions minus discharges to get point-in-time occupancy.",
        "difficulty": "Intermediate",
        "tables_used": ["HSP_TRANSACTIONS", "CLARITY_DEP"],
        "sql": """SELECT
    dep.DEPARTMENT_NAME,
    SUM(CASE WHEN ht.EVENT_TYPE_C IN (1, 3) THEN 1 ELSE 0 END) AS admissions,
    SUM(CASE WHEN ht.EVENT_TYPE_C IN (2, 4) THEN 1 ELSE 0 END) AS discharges,
    SUM(CASE WHEN ht.EVENT_TYPE_C IN (1, 3) THEN 1 ELSE 0 END)
    - SUM(CASE WHEN ht.EVENT_TYPE_C IN (2, 4) THEN 1 ELSE 0 END) AS current_census
FROM silver_epic_clarity.HSP_TRANSACTIONS ht
JOIN silver_epic_clarity.CLARITY_DEP dep ON ht.DEPARTMENT_ID = dep.DEPARTMENT_ID
WHERE ht.EVENT_TIME >= DATE_SUB(CURRENT_TIMESTAMP(), 30)
GROUP BY dep.DEPARTMENT_NAME
ORDER BY current_census DESC""",
        "tags": ["census", "ADT", "occupancy", "capacity", "department"],
    },
    {
        "title": "ED Throughput - Door to Disposition",
        "domain": "Encounters & Visits",
        "description": "Measures ED throughput by calculating door-to-disposition times. Includes median, 90th percentile, and mean times by acuity level.",
        "difficulty": "Intermediate",
        "tables_used": ["PAT_ENC", "PAT_ENC_HSP"],
        "sql": """SELECT
    CASE hsp.ACUITY_LEVEL_C
        WHEN 1 THEN 'ESI-1 Resuscitation'
        WHEN 2 THEN 'ESI-2 Emergent'
        WHEN 3 THEN 'ESI-3 Urgent'
        WHEN 4 THEN 'ESI-4 Less Urgent'
        WHEN 5 THEN 'ESI-5 Non-Urgent'
    END AS acuity,
    COUNT(*) AS visit_count,
    ROUND(AVG(TIMESTAMPDIFF(MINUTE, enc.HOSP_ADMSN_TIME, enc.HOSP_DISCH_TIME)), 1) AS avg_los_min,
    ROUND(PERCENTILE_APPROX(
        TIMESTAMPDIFF(MINUTE, enc.HOSP_ADMSN_TIME, enc.HOSP_DISCH_TIME), 0.5), 1) AS median_los_min,
    ROUND(PERCENTILE_APPROX(
        TIMESTAMPDIFF(MINUTE, enc.HOSP_ADMSN_TIME, enc.HOSP_DISCH_TIME), 0.9), 1) AS p90_los_min
FROM silver_epic_clarity.PAT_ENC enc
JOIN silver_epic_clarity.PAT_ENC_HSP hsp ON enc.PAT_ENC_CSN_ID = hsp.PAT_ENC_CSN_ID
WHERE enc.ENC_TYPE_C = 101  -- ED Visit
  AND enc.HOSP_ADMSN_TIME >= DATE_SUB(CURRENT_DATE(), 90)
  AND enc.HOSP_DISCH_TIME IS NOT NULL
GROUP BY hsp.ACUITY_LEVEL_C
ORDER BY hsp.ACUITY_LEVEL_C""",
        "tags": ["ED", "throughput", "LOS", "acuity", "door-to-disposition", "emergency"],
    },
    {
        "title": "Top Diagnoses by Department",
        "domain": "Diagnoses & Problems",
        "description": "Ranks the most common encounter diagnoses by department. Uses ICD-10 groupings from the Clarity EDG table.",
        "difficulty": "Beginner",
        "tables_used": ["PAT_ENC", "PAT_ENC_DX", "CLARITY_EDG", "CLARITY_DEP"],
        "sql": """SELECT
    dep.DEPARTMENT_NAME,
    edg.DX_NAME,
    edg.CURRENT_ICD10_LIST AS icd10_code,
    COUNT(*) AS dx_count,
    RANK() OVER (PARTITION BY dep.DEPARTMENT_NAME ORDER BY COUNT(*) DESC) AS dx_rank
FROM silver_epic_clarity.PAT_ENC_DX dx
JOIN silver_epic_clarity.PAT_ENC enc ON dx.PAT_ENC_CSN_ID = enc.PAT_ENC_CSN_ID
JOIN silver_epic_clarity.CLARITY_EDG edg ON dx.DX_ID = edg.DX_ID
JOIN silver_epic_clarity.CLARITY_DEP dep ON enc.DEPARTMENT_ID = dep.DEPARTMENT_ID
WHERE enc.CONTACT_DATE >= DATE_SUB(CURRENT_DATE(), 365)
GROUP BY dep.DEPARTMENT_NAME, edg.DX_NAME, edg.CURRENT_ICD10_LIST
QUALIFY dx_rank <= 10
ORDER BY dep.DEPARTMENT_NAME, dx_rank""",
        "tags": ["diagnoses", "ICD-10", "department", "top", "ranking"],
    },
    {
        "title": "Lab Result Trending with Abnormal Flags",
        "domain": "Orders & Results",
        "description": "Trends lab results over time for a specific component, highlighting abnormal values. Useful for monitoring panels like BMP, CBC.",
        "difficulty": "Intermediate",
        "tables_used": ["ORDER_PROC", "ORDER_RESULTS", "CLARITY_COMPONENT"],
        "sql": """SELECT
    op.PAT_ID,
    comp.NAME AS component_name,
    ore.ORD_NUM_VALUE AS result_value,
    ore.REFERENCE_UNIT AS unit,
    ore.REFERENCE_LOW,
    ore.REFERENCE_HIGH,
    CASE ore.RESULT_FLAG_C
        WHEN 1 THEN 'Abnormal'
        WHEN 2 THEN 'Low'
        WHEN 3 THEN 'High'
        WHEN 4 THEN 'Critical Low'
        WHEN 5 THEN 'Critical High'
        ELSE 'Normal'
    END AS result_flag,
    op.RESULT_TIME
FROM silver_epic_clarity.ORDER_RESULTS ore
JOIN silver_epic_clarity.ORDER_PROC op ON ore.ORDER_PROC_ID = op.ORDER_PROC_ID
JOIN silver_epic_clarity.CLARITY_COMPONENT comp ON ore.COMPONENT_ID = comp.COMPONENT_ID
WHERE op.PAT_ID = :patient_id
  AND comp.NAME = :component_name
  AND op.RESULT_TIME >= DATE_SUB(CURRENT_DATE(), 365)
ORDER BY op.RESULT_TIME""",
        "tags": ["labs", "results", "trending", "abnormal", "BMP", "CBC", "component"],
    },
    {
        "title": "Medication Administration Compliance",
        "domain": "Medications & Pharmacy",
        "description": "Measures medication administration compliance rates by comparing ordered vs actually administered doses. Identifies missed/refused medications.",
        "difficulty": "Advanced",
        "tables_used": ["ORDER_MED", "MAR_ADMIN_INFO"],
        "sql": """SELECT
    om.MEDICATION_ID,
    om.DISPLAY_NAME AS medication_name,
    COUNT(DISTINCT mar.LINE) AS total_scheduled,
    SUM(CASE WHEN mar.MAR_ACTION_C = 1 THEN 1 ELSE 0 END) AS given,
    SUM(CASE WHEN mar.MAR_ACTION_C = 6 THEN 1 ELSE 0 END) AS missed,
    SUM(CASE WHEN mar.MAR_ACTION_C = 7 THEN 1 ELSE 0 END) AS refused,
    SUM(CASE WHEN mar.MAR_ACTION_C = 8 THEN 1 ELSE 0 END) AS held,
    ROUND(SUM(CASE WHEN mar.MAR_ACTION_C = 1 THEN 1 ELSE 0 END) * 100.0
        / NULLIF(COUNT(DISTINCT mar.LINE), 0), 1) AS compliance_pct
FROM silver_epic_clarity.ORDER_MED om
JOIN silver_epic_clarity.MAR_ADMIN_INFO mar ON om.ORDER_MED_ID = mar.ORDER_MED_ID
WHERE om.START_DATE >= DATE_SUB(CURRENT_DATE(), 30)
GROUP BY om.MEDICATION_ID, om.DISPLAY_NAME
HAVING COUNT(DISTINCT mar.LINE) >= 10
ORDER BY compliance_pct ASC""",
        "tags": ["MAR", "medication", "compliance", "missed", "refused", "administration"],
    },
    {
        "title": "Provider Productivity - Encounters per Day",
        "domain": "Provider & Staff",
        "description": "Calculates provider productivity metrics - encounters per day, unique patients, and RVU-weighted volume by specialty.",
        "difficulty": "Intermediate",
        "tables_used": ["PAT_ENC", "CLARITY_SER", "CLARITY_DEP"],
        "sql": """SELECT
    ser.PROV_NAME,
    dep.DEPARTMENT_NAME,
    COUNT(*) AS total_encounters,
    COUNT(DISTINCT enc.PAT_ID) AS unique_patients,
    COUNT(DISTINCT enc.CONTACT_DATE) AS active_days,
    ROUND(COUNT(*) * 1.0 / NULLIF(COUNT(DISTINCT enc.CONTACT_DATE), 0), 1) AS enc_per_day
FROM silver_epic_clarity.PAT_ENC enc
JOIN silver_epic_clarity.CLARITY_SER ser ON enc.VISIT_PROV_ID = ser.PROV_ID
JOIN silver_epic_clarity.CLARITY_DEP dep ON enc.DEPARTMENT_ID = dep.DEPARTMENT_ID
WHERE enc.CONTACT_DATE >= DATE_SUB(CURRENT_DATE(), 90)
  AND enc.ENC_TYPE_C IN (1, 2, 101)  -- Office Visit, Procedure, ED
GROUP BY ser.PROV_NAME, dep.DEPARTMENT_NAME
HAVING COUNT(DISTINCT enc.CONTACT_DATE) >= 5
ORDER BY enc_per_day DESC""",
        "tags": ["provider", "productivity", "encounters", "RVU", "workload"],
    },
    {
        "title": "Readmission Rate (30-Day)",
        "domain": "Encounters & Visits",
        "description": "Calculates 30-day all-cause readmission rates by department and discharge disposition. Identifies index admissions and readmissions using self-join.",
        "difficulty": "Advanced",
        "tables_used": ["PAT_ENC", "PAT_ENC_HSP", "CLARITY_DEP"],
        "sql": """WITH index_admissions AS (
    SELECT
        enc.PAT_ENC_CSN_ID,
        enc.PAT_ID,
        enc.HOSP_DISCH_TIME AS discharge_time,
        dep.DEPARTMENT_NAME,
        hsp.DISCH_DISP_C
    FROM silver_epic_clarity.PAT_ENC enc
    JOIN silver_epic_clarity.PAT_ENC_HSP hsp ON enc.PAT_ENC_CSN_ID = hsp.PAT_ENC_CSN_ID
    JOIN silver_epic_clarity.CLARITY_DEP dep ON enc.DEPARTMENT_ID = dep.DEPARTMENT_ID
    WHERE enc.ENC_TYPE_C = 3  -- Hospital Encounter
      AND enc.HOSP_DISCH_TIME BETWEEN DATE_SUB(CURRENT_DATE(), 395) AND DATE_SUB(CURRENT_DATE(), 30)
      AND hsp.DISCH_DISP_C NOT IN (20, 40, 41)  -- Exclude expired/hospice
),
readmissions AS (
    SELECT
        idx.PAT_ENC_CSN_ID AS index_csn,
        MIN(re.HOSP_ADMSN_TIME) AS readmit_time
    FROM index_admissions idx
    JOIN silver_epic_clarity.PAT_ENC re ON idx.PAT_ID = re.PAT_ID
    WHERE re.ENC_TYPE_C = 3
      AND re.HOSP_ADMSN_TIME BETWEEN idx.discharge_time
          AND TIMESTAMPADD(DAY, 30, idx.discharge_time)
      AND re.PAT_ENC_CSN_ID != idx.PAT_ENC_CSN_ID
    GROUP BY idx.PAT_ENC_CSN_ID
)
SELECT
    idx.DEPARTMENT_NAME,
    COUNT(DISTINCT idx.PAT_ENC_CSN_ID) AS index_discharges,
    COUNT(DISTINCT r.index_csn) AS readmitted,
    ROUND(COUNT(DISTINCT r.index_csn) * 100.0
        / NULLIF(COUNT(DISTINCT idx.PAT_ENC_CSN_ID), 0), 1) AS readmit_rate_pct
FROM index_admissions idx
LEFT JOIN readmissions r ON idx.PAT_ENC_CSN_ID = r.index_csn
GROUP BY idx.DEPARTMENT_NAME
ORDER BY readmit_rate_pct DESC""",
        "tags": ["readmission", "30-day", "quality", "CMS", "department"],
    },
    {
        "title": "Appointment No-Show Rate by Provider",
        "domain": "Scheduling & Appointments",
        "description": "Calculates no-show rates by provider and department. Helps identify scheduling optimization opportunities.",
        "difficulty": "Beginner",
        "tables_used": ["V_SCHED_APPT", "CLARITY_SER", "CLARITY_DEP"],
        "sql": """SELECT
    ser.PROV_NAME,
    dep.DEPARTMENT_NAME,
    COUNT(*) AS total_scheduled,
    SUM(CASE WHEN appt.APPT_STATUS_C = 2 THEN 1 ELSE 0 END) AS completed,
    SUM(CASE WHEN appt.APPT_STATUS_C = 3 THEN 1 ELSE 0 END) AS cancelled,
    SUM(CASE WHEN appt.APPT_STATUS_C = 4 THEN 1 ELSE 0 END) AS no_show,
    ROUND(SUM(CASE WHEN appt.APPT_STATUS_C = 4 THEN 1 ELSE 0 END) * 100.0
        / NULLIF(SUM(CASE WHEN appt.APPT_STATUS_C IN (2, 4) THEN 1 ELSE 0 END), 0), 1) AS no_show_rate_pct
FROM silver_epic_clarity.V_SCHED_APPT appt
JOIN silver_epic_clarity.CLARITY_SER ser ON appt.PROV_ID = ser.PROV_ID
JOIN silver_epic_clarity.CLARITY_DEP dep ON appt.DEPARTMENT_ID = dep.DEPARTMENT_ID
WHERE appt.APPT_TIME >= DATE_SUB(CURRENT_DATE(), 90)
GROUP BY ser.PROV_NAME, dep.DEPARTMENT_NAME
HAVING COUNT(*) >= 20
ORDER BY no_show_rate_pct DESC""",
        "tags": ["no-show", "scheduling", "appointments", "provider", "access"],
    },
    {
        "title": "Surgical Case Volume & Utilization",
        "domain": "Procedures & Surgeries",
        "description": "Tracks OR utilization metrics - case volume, average case duration, turnover time, and first-case on-time starts.",
        "difficulty": "Advanced",
        "tables_used": ["OR_LOG", "CLARITY_SER"],
        "sql": """SELECT
    ser.PROV_NAME AS surgeon,
    COUNT(*) AS total_cases,
    ROUND(AVG(TIMESTAMPDIFF(MINUTE, orl.IN_OR_DTTM, orl.OUT_OR_DTTM)), 1) AS avg_case_min,
    ROUND(PERCENTILE_APPROX(
        TIMESTAMPDIFF(MINUTE, orl.IN_OR_DTTM, orl.OUT_OR_DTTM), 0.5), 1) AS median_case_min,
    ROUND(AVG(CASE WHEN orl.CASE_ORDER = 1 AND
        TIMESTAMPDIFF(MINUTE, orl.SCHED_START_TIME, orl.IN_OR_DTTM) <= 10
        THEN 1 ELSE 0 END) * 100, 1) AS first_case_ontime_pct
FROM silver_epic_clarity.OR_LOG orl
JOIN silver_epic_clarity.CLARITY_SER ser ON orl.PRIMARY_PHYSICIAN_ID = ser.PROV_ID
WHERE orl.SURGERY_DATE >= DATE_SUB(CURRENT_DATE(), 90)
  AND orl.IN_OR_DTTM IS NOT NULL
  AND orl.OUT_OR_DTTM IS NOT NULL
GROUP BY ser.PROV_NAME
HAVING COUNT(*) >= 5
ORDER BY total_cases DESC""",
        "tags": ["OR", "surgery", "utilization", "case volume", "turnover", "first-case"],
    },
    {
        "title": "Patient Demographics Summary",
        "domain": "Patient Demographics",
        "description": "Aggregate demographics for a patient population - age distribution, sex breakdown, ethnicity, and primary language.",
        "difficulty": "Beginner",
        "tables_used": ["PATIENT", "PATIENT_3"],
        "sql": """SELECT
    CASE
        WHEN FLOOR(DATEDIFF(CURRENT_DATE(), pat.BIRTH_DATE) / 365.25) < 18 THEN '0-17'
        WHEN FLOOR(DATEDIFF(CURRENT_DATE(), pat.BIRTH_DATE) / 365.25) BETWEEN 18 AND 30 THEN '18-30'
        WHEN FLOOR(DATEDIFF(CURRENT_DATE(), pat.BIRTH_DATE) / 365.25) BETWEEN 31 AND 50 THEN '31-50'
        WHEN FLOOR(DATEDIFF(CURRENT_DATE(), pat.BIRTH_DATE) / 365.25) BETWEEN 51 AND 65 THEN '51-65'
        ELSE '65+'
    END AS age_group,
    COUNT(*) AS patient_count,
    SUM(CASE WHEN pat.SEX_C = 1 THEN 1 ELSE 0 END) AS female,
    SUM(CASE WHEN pat.SEX_C = 2 THEN 1 ELSE 0 END) AS male,
    SUM(CASE WHEN pat3.IS_INTERPRETER_NEED_YN = 'Y' THEN 1 ELSE 0 END) AS interpreter_needed
FROM silver_epic_clarity.PATIENT pat
LEFT JOIN silver_epic_clarity.PATIENT_3 pat3 ON pat.PAT_ID = pat3.PAT_ID
WHERE pat.BIRTH_DATE IS NOT NULL
GROUP BY age_group
ORDER BY age_group""",
        "tags": ["demographics", "age", "sex", "population", "language"],
    },
]
