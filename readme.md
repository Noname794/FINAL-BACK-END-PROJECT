# HubSpot Deals ETL Service

## 1. Description
This service provides an automated data extraction and loading (ETL) pipeline to fetch Deals data from HubSpot CRM and load it into a PostgreSQL database using the [DLT (Data Load Tool)](https://dlthub.com/) framework.

## 2. Installation and Selection
**Prerequisites:**
- Python 3.9 or higher
- PostgreSQL 13 or higher
- Docker and Docker Compose (Optional for containerized deployment)

**Local Installation:**
1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd hubspot-deals-etl
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure environment variables in `.env` (copy from `.env.example`).

## 3. Configuration Overrides (.env)
The ETL service is configured via environment variables. The following variables are required specifically for HubSpot:

- `HUBSPOT_API_BASE_URL`: `https://api.hubapi.com`
- `HUBSPOT_ACCESS_TOKEN`: Your Private App Access Token.
- `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`: PostgreSQL connection details.
- `DB_SCHEMA`: Target schema (default: `hubspot_deals`).
- `DLT_PIPELINE_NAME`: Internal DLT pipeline name tracker.

## 4. Usage Instructions

### Running with Docker (Recommended)
```bash
docker-compose up -d --build
```
This will start the API service on port 5200 (Dev), 5201 (Stage), or 5202 (Prod) as configured.

### Using the API Service
1. **Check Service Health:**
   ```bash
   curl http://localhost:5200/health
   ```
2. **Initiate Deal Extraction:**
   ```bash
   curl -X POST http://localhost:5200/api/v1/scan/start \
     -H "Content-Type: application/json" \
     -d '{
       "organizationId": "tenant-001",
       "auth": {"accessToken": "pat-na1-xxxx-your-token"}
     }'
   ```
3. **Monitor Progress:**
   ```bash
   curl http://localhost:5200/api/v1/scan/status/<scan_id>
   ```
4. **Retrieve Results:**
   ```bash
   curl http://localhost:5200/api/v1/scan/result/<scan_id>
   ```

## 5. Documentation
Refer to the `docs/` folder for more detailed specifications:
- `api-integration.md`: HubSpot CRM API v3 endpoint details.
- `database-schema.md`: PostgreSQL table structure and performance indexes.
- `api-documentation.md`: Full REST API reference for this service.

## 6. Testing
Verification results and logs can be found in the `test-results/` directory.
- `deal-verification.md`: Summary of 5 successfully extracted test deals.