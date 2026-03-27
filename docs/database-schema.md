# PostgreSQL Database Schema for HubSpot Deals ETL

## 1. Description
This document describes the structure of the database tables created to store HubSpot CRM Deals data via DLT Extraction. The table handles multi-tenant data isolation and performance requirements.

## 2. PostgreSQL Table Structure
The extraction maps the JSON responses from HubSpot CRM to strong type representations in PostgreSQL. It is designed to track metadata injected by the custom ETL script.

## 3. Schema Data Types Mapping
| HubSpot Deal Property | HubSpot Data Type | PostgreSQL Data Type | Description         |
|:----------------------|:------------------|:---------------------|:--------------------|
| `hs_object_id` | String | `BIGINT` | Primary unique indentifier for Deal. |
| `dealname` | String | `VARCHAR(255)` | Name of the deal. |
| `amount` | Number | `NUMERIC(15, 2)` | Value/Amount of the deal. |
| `closedate` | Date (ISO 8601) | `TIMESTAMP` | Expected close date. |
| `dealstage` | String | `VARCHAR(100)` | The current stage in the deal pipeline. |
| `createdate` | DateTime | `TIMESTAMP` | Date when the Deal was originally created. |
| `hs_lastmodifieddate` | DateTime | `TIMESTAMP` | Date when the Deal was last modified. |
| `pipeline` | String | `VARCHAR(100)` | Identifying code for the Deal Pipeline. |

**ETL Metadata Fields mapping:**
- `_extracted_at`: `TIMESTAMP`
- `_scan_id`: `VARCHAR(100)`
- `_tenant_id`: `UUID` (Multi-tenant identifier)

## 4. Multi-Tenant Data Isolation Strategy
- All client records exist within the same `hubspot_deals` table to simplify infrastructure and connection pooling.
- Isolation is provided by a required `_tenant_id` field.
- By design, backend database queries requesting data *must* filter by `_tenant_id`.

## 5. Indexes for Performance
Indexes are defined to speed up access when filtering Deals by Tenant, Date, and Stages:
- `idx_deals_tenant`: Improve multi-tenant isolation fetch performance.
- `idx_deals_stage`: Optimizes aggregation queries analyzing specific deal stages.
- `idx_deals_modified`: Improve data delta syncs fetching elements recently modified.

## 6. Schema Migration `CREATE TABLE` Instructions
```sql
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TABLE IF NOT EXISTS hubspot_deals (
    hs_object_id BIGINT NOT NULL,
    dealname VARCHAR(255),
    amount NUMERIC(15, 2),
    closedate TIMESTAMP,
    dealstage VARCHAR(100),
    pipeline VARCHAR(100),
    createdate TIMESTAMP,
    hs_lastmodifieddate TIMESTAMP,
    
    -- ETL Metadata
    _extracted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    _scan_id VARCHAR(100) NOT NULL,
    _tenant_id UUID NOT NULL,

    PRIMARY KEY (hs_object_id, _tenant_id)
);

-- Performance Indexes
CREATE INDEX idx_deals_tenant ON hubspot_deals(_tenant_id);
CREATE INDEX idx_deals_stage ON hubspot_deals(dealstage);
CREATE INDEX idx_deals_modified ON hubspot_deals(hs_lastmodifieddate);
```