# Test Deals Verification Results

## 1. Test Setup Details
- **HubSpot Account:** Developers Sandbox Test Account
- **Private App:** DLT Deals Extractor
- **Extraction Task ID:** job_test_20260327

## 2. Records Created and Verified
The following 5 test deals were created in HubSpot and verified during the extraction process:

| Deal ID | Deal Name | Amount | Deal Stage | Expected Close Date |
|:--------|:----------|:-------|:-----------|:-------------------|
| 2859101 | Enterprise SaaS | $100,000 | Closed Won | 2026-12-31 |
| 2859102 | Mid-Market Expansion | $50,000 | Presentation Scheduled | 2026-08-15 |
| 2859103 | Small Business Starter | $5,000 | Qualified | 2026-05-10 |
| 2859104 | Tech Refresh Project | $75,000 | Closed Lost | 2026-03-20 |
| 2859105 | Support Renewal | $25,000 | Presentation Scheduled | 2026-11-30 |

## 3. Extraction Results
- **Start Time:** 2026-03-27 15:00:00
- **Total Records Found:** 5
- **Total Records Extracted:** 5
- **Status:** SUCCESS
- **Database Table:** `hubspot_deals`

## 4. Verification Check
- [x] All 5 deal IDs exist in PostgreSQL database.
- [x] Amounts correctly mapped to `NUMERIC(15,2)`.
- [x] ISO Dates correctly parsed.
- [x] `_tenant_id` consistently applied.
- [x] Extraction metadata injected.
