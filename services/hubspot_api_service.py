import requests
import time
import os
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)

class HubSpotAPIService:
    def __init__(self, access_token: str):
        self.access_token = access_token
        self.base_url = os.getenv("HUBSPOT_API_BASE_URL", "https://api.hubapi.com")
        self.timeout = int(os.getenv("HUBSPOT_API_TIMEOUT", "30"))
        self.rate_limit_calls = int(os.getenv("HUBSPOT_API_RATE_LIMIT", "150"))
        self.calls_in_window = 0
        self.window_start = time.time()
        
    def _enforce_rate_limit(self):
        current_time = time.time()
        if current_time - self.window_start >= 10:
            self.calls_in_window = 0
            self.window_start = current_time
            
        if self.calls_in_window >= self.rate_limit_calls:
            sleep_time = 10 - (current_time - self.window_start)
            if sleep_time > 0:
                time.sleep(sleep_time)
            self.calls_in_window = 0
            self.window_start = time.time()
            
        self.calls_in_window += 1

    def _get_headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }

    def validate_credentials(self) -> bool:
        try:
            url = f"{self.base_url}/crm/v3/objects/deals?limit=1"
            self._enforce_rate_limit()
            response = requests.get(url, headers=self._get_headers(), timeout=self.timeout)
            return response.status_code == 200
        except Exception:
            return False

    def get_deals(self, limit: int = 100, after: str = None, properties: List[str] = None) -> Dict[str, Any]:
        url = f"{self.base_url}/crm/v3/objects/deals"
        params = {"limit": limit}
        if after:
            params["after"] = after
        if not properties:
            properties = ["hs_object_id", "dealname", "amount", "dealstage", "pipeline", "createdate", "hs_lastmodifieddate"]
        params["properties"] = ",".join(properties)
        self._enforce_rate_limit()
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = requests.get(url, headers=self._get_headers(), params=params, timeout=self.timeout)
                if response.status_code == 200:
                    return response.json()
                elif response.status_code == 429:
                    time.sleep((attempt + 1) * 3)
                    continue
                else:
                    raise Exception(f"API Error {response.status_code}")
            except requests.exceptions.Timeout:
                if attempt == max_retries - 1:
                    raise
                time.sleep((attempt + 1) * 2)
        raise Exception("Max retries exceeded")
