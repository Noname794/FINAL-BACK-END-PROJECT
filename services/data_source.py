import dlt
import logging
from typing import Dict, List, Any, Iterator, Optional, Callable
from datetime import datetime, timezone
from loki_logger import get_logger, log_business_event, log_security_event
from .hubspot_api_service import HubSpotAPIService

def create_data_source(
    job_config: Dict[str, Any],
    auth_config: Dict[str, Any],
    filters: Dict[str, Any],
    checkpoint_callback: Optional[Callable] = None,
    check_cancel_callback: Optional[Callable] = None,
    check_pause_callback: Optional[Callable] = None,
    resume_from: Optional[Dict[str, Any]] = None,
):
    logger = get_logger(__name__)
    access_token = auth_config.get("accessToken")
    if not access_token:
        raise ValueError("Missing access token")
    api_service = HubSpotAPIService(access_token=access_token)
    if not api_service.validate_credentials():
        raise ValueError("Token validation failed")
    tenant_id = job_config.get("tenantId", "unknown-tenant")
    organization_id = job_config.get("organizationId", tenant_id)

    @dlt.resource(name="hubspot_deals", write_disposition="replace", primary_key="hs_object_id")
    def get_main_data() -> Iterator[Dict[str, Any]]:
        if resume_from:
            after = resume_from.get("cursor")
            page_count = resume_from.get("page_number", 0)
            total_records = resume_from.get("records_processed", 0)
        else:
            after = None
            page_count = 0
            total_records = 0
        checkpoint_interval = 10
        cancel_check_interval = 1
        pause_check_interval = 1
        job_id = filters.get("scan_id", "unknown")
        while page_count < 1000:
            try:
                if page_count % cancel_check_interval == 0 and check_cancel_callback and check_cancel_callback(job_id):
                    if checkpoint_callback:
                        checkpoint_callback(job_id, {
                            "phase": "main_data_cancelled",
                            "records_processed": total_records,
                            "cursor": after,
                            "page_number": page_count
                        })
                    break
                if page_count % pause_check_interval == 0 and check_pause_callback and check_pause_callback(job_id):
                    if checkpoint_callback:
                        checkpoint_callback(job_id, {
                            "phase": "main_data_paused",
                            "records_processed": total_records,
                            "cursor": after,
                            "page_number": page_count
                        })
                    break
                data = api_service.get_deals(limit=100, after=after, properties=filters.get("properties"))
                page_records = 0
                if "results" in data and data["results"]:
                    for record in data["results"]:
                        if check_pause_callback and check_pause_callback(job_id):
                            if checkpoint_callback:
                                checkpoint_callback(job_id, {
                                    "phase": "main_data_paused_mid_page",
                                    "records_processed": total_records + page_records,
                                    "cursor": after,
                                    "page_number": page_count
                                })
                            return
                        props = record.get("properties", {})
                        amount_str = props.get("amount")
                        amount = float(amount_str) if amount_str else None
                        filtered_record = {
                            "hs_object_id": int(record.get("id")),
                            "dealname": props.get("dealname"),
                            "amount": amount,
                            "closedate": props.get("closedate"),
                            "dealstage": props.get("dealstage"),
                            "pipeline": props.get("pipeline"),
                            "createdate": props.get("createdate"),
                            "hs_lastmodifieddate": props.get("hs_lastmodifieddate"),
                            "_extracted_at": datetime.now(timezone.utc).isoformat(),
                            "_scan_id": job_id,
                            "_tenant_id": organization_id,
                            "_source_service": "hubspot_deals",
                        }
                        yield filtered_record
                        page_records += 1
                total_records += page_records
                page_count += 1
                if checkpoint_callback and page_count % checkpoint_interval == 0:
                    next_cursor = data.get("paging", {}).get("next", {}).get("after")
                    checkpoint_callback(job_id, {
                        "phase": "main_data",
                        "records_processed": total_records,
                        "cursor": next_cursor,
                        "page_number": page_count
                    })
                if data.get("paging") and data["paging"].get("next") and data["paging"]["next"].get("after"):
                    after = data["paging"]["next"]["after"]
                else:
                    if checkpoint_callback:
                        checkpoint_callback(job_id, {
                            "phase": "main_data_completed",
                            "records_processed": total_records,
                            "cursor": None,
                            "page_number": page_count
                        })
                    break
            except Exception:
                if checkpoint_callback:
                    checkpoint_callback(job_id, {
                         "phase": "main_data_error",
                         "records_processed": total_records,
                         "cursor": after,
                         "page_number": page_count
                    })
                raise
    return [get_main_data]