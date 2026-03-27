# API Documentation - HubSpot Deals Service

## 1. Description
This document describes the REST API exposed by the HubSpot Deals ETL service. It uses a token-based authentication mechanism.

## 2. Authentication Requirements
Every request explicitly expects an authentication token passed inside request body or Headers.

## 3. Endpoints For Deal Extraction

### 3.1 Start a Scan - `/api/v1/scan/start`
Starts a new asynchronous task that extracts Deals from HubSpot CRM.

**Method:** `POST`
**Request Schema:**
```json
{
  "api_token": "pat-na1-xxxx-xxxx-xxxx-xxxx",
  "limit": 100,
  "tenant_id": "93f0b240-a359-450f-aee5-8c01ffbd010e"
}
```

**Response Schemas:**
- `202 Accepted` - Started task.
```json
{
  "message": "Scan started successfully.",
  "job_id": "job_9410313",
  "status": "pending"
}
```

### 3.2 Get Results - `/api/v1/scan/result/<job_id>`
Retrieves the extracted deals given a specific internal task `job_id`.

**Method:** `GET`
**Query Parameters:**
- `page` - Index
- `size` - Results per page

**Response Schemas:**
- `200 OK`
```json
{
  "job_id": "job_9410313",
  "status": "completed",
  "deals": [
    {
      "hs_object_id": 1001,
      "dealname": "Sample Deal 1",
      "amount": 1500.00,
      "dealstage": "appointmentscheduled",
      "createdate": "2023-11-20T14:30:00Z",
      "_extracted_at": "2023-12-01T12:00:00Z"
    }
  ],
  "pagination": {
    "total": 5,
    "current_page": 1,
    "size": 10
  }
}
```

### 3.3 Status Endpoint - `/api/v1/scan/status/<job_id>`
Check execution status of a background job.

**Method:** `GET`
**Response:**
- `200 OK`
```json
{
  "job_id": "job_9410313",
  "status": "completed",
  "records_extracted": 5,
  "start_time": "2023-12-01T11:55:00Z"
}
```

## 4. Error Responses and Status Codes
- `400 Bad Request`: When required parameters are missing explicitly on `POST /api/v1/scan/start`.
- `401 Unauthorized`: API Token matches failing validation from HubSpot or Internal Service.
- `404 Not Found`: When fetching Results or Status for an invalid `job_id`.
- `409 Conflict`: When requested details are still in progress `pending` or have failed unexpectedly.
- `500 Server Error`: Internal issues connecting to Database or Network limits.

**Example Error Response:**
```json
{
  "status": "error",
  "message": "Job ID not found.",
  "error_code": "NOT_FOUND"
}
```