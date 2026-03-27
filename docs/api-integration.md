# HubSpot Deals API Integration Document

## 1. Overview
This document outlines the API integration with HubSpot CRM API v3 specifically for the Deals endpoint (`/crm/v3/objects/deals`). It details the necessary parameters, authentication, response formats, and error handling for robust extraction of Deal records.

## 2. Authentication
**Method:** Private App Access Tokens (Bearer Token)
To authenticate your requests, you must provide a Private App Access Token in the `Authorization` header of each HTTP request.

**Header Format:**
```http
Authorization: Bearer YOUR_ACCESS_TOKEN
```
*Note: Keep your access token secure and do not commit it to version control.*

## 3. Endpoint Structure
**Base URL:** `https://api.hubapi.com`
**Endpoint:** `/crm/v3/objects/deals`
**Method:** `GET`

This endpoint returns a paginated list of deals in the HubSpot CRM.

## 4. Query Parameters
The endpoint accepts several query parameters to control data extraction filtering and pagination:

| Parameter  | Type    | Description |
|:-----------|:--------|:------------|
| `limit`    | Integer | The maximum number of results to display per page (Maximum: 100, Default: 10). |
| `after`    | String  | The paging cursor token of the last successfully read resource, used to get the next page. |
| `properties`| String | A comma-separated list of the properties to be returned in the response. By default, only the `hs_object_id` is returned. |
| `archived` | Boolean | Whether to return only results that have been archived (`true`), or only active deals (`false`). Default is `false`. |

## 5. Response Structure with Sample JSON
A successful request returns a `200 OK` status with a JSON object containing the `results` array and `paging` metadata if more records are available.

**Sample JSON Response:**
```json
{
  "results": [
    {
      "id": "1001",
      "properties": {
        "amount": "1500.00",
        "closedate": "2023-12-31T23:59:59.999Z",
        "createdate": "2023-11-20T14:30:00Z",
        "dealname": "Sample Deal 1",
        "dealstage": "appointmentscheduled",
        "hs_lastmodifieddate": "2023-11-21T10:00:00Z",
        "pipeline": "default"
      },
      "createdAt": "2023-11-20T14:30:00Z",
      "updatedAt": "2023-11-21T10:00:00Z",
      "archived": false
    }
  ],
  "paging": {
    "next": {
      "after": "1001",
      "link": "https://api.hubapi.com/crm/v3/objects/deals?after=1001"
    }
  }
}
```

## 6. Rate Limits
HubSpot enforces API rate limits to maintain service stability:
- **Free and Starter editions:** 100 requests per 10 seconds.
- **Professional and Enterprise editions:** 150 requests per 10 seconds.
- **Daily Limit:** Typically 500,000 API calls per day (depending on your HubSpot tier).

If a rate limit is hit, the API will return a `429 Too Many Requests` status code. The ETL process should implement exponential backoff taking into consideration HubSpot's burst limits.

## 7. Error Handling
Common HTTP status codes and error responses from HubSpot:

- **`200 OK`**: Request successful.
- **`400 Bad Request`**: Malformed request or invalid parameters.
- **`401 Unauthorized`**: Authentication failed (e.g., missing or invalid access token).
- **`403 Forbidden`**: Valid authentication, but insufficient permissions/scopes.
- **`404 Not Found`**: The requested resource was not found.
- **`429 Too Many Requests`**: Rate limit exceeded. Wait before retrying.
- **`5xx Server Error`**: Internal HubSpot error; safely retry the request later.

Example Error Response:
```json
{
  "status": "error",
  "message": "Invalid token",
  "correlationId": "xyz",
  "category": "INVALID_AUTHENTICATION"
}
```

## 8. Available Deal Properties
The following are common standard deal properties available to be fetched via the `properties` parameter:
- `hs_object_id` (Default)
- `dealname` (Deal Name)
- `amount` (Deal Amount)
- `closedate` (Close Date)
- `dealstage` (Deal Stage)
- `pipeline` (Deal Pipeline)
- `hubspot_owner_id` (Deal Owner)
- `createdate` (Create Date)
- `hs_lastmodifieddate` (Last Modified Date)
- `dealtype` (Deal Type: New Business or Existing Business)