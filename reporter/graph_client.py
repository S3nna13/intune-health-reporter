"""Microsoft Graph API client for Intune data."""

import logging
from typing import Any

import httpx
from msal import ConfidentialClientApplication

from .config import settings

logger = logging.getLogger(__name__)

AUTHORITY = f"https://login.microsoftonline.com/{settings.TENANT_ID}"
SCOPES = ["https://graph.microsoft.com/.default"]


class GraphClient:
    """Authenticated Graph API client with retry logic."""

    def __init__(self) -> None:
        self.app = ConfidentialClientApplication(
            settings.CLIENT_ID,
            authority=AUTHORITY,
            client_credential=settings.CLIENT_SECRET,
        )
        self.token: str | None = None
        self._authenticate()

    def _authenticate(self) -> None:
        result = self.app.acquire_token_for_client(SCOPES)
        if "access_token" not in result:
            raise RuntimeError(f"Auth failed: {result.get('error_description')}")
        self.token = result["access_token"]
        logger.info("Authenticated to Microsoft Graph")

    def _request(self, url: str) -> list[dict[str, Any]]:
        headers = {"Authorization": f"Bearer {self.token}"}
        results: list[dict[str, Any]] = []
        retries = 3
        while url and retries > 0:
            try:
                resp = httpx.get(url, headers=headers, timeout=30)
                if resp.status_code == 401:
                    self._authenticate()
                    headers["Authorization"] = f"Bearer {self.token}"
                    continue
                if resp.status_code == 429:
                    retry_after = int(resp.headers.get("Retry-After", 5))
                    logger.warning("Throttled, waiting %ss", retry_after)
                    import time

                    time.sleep(retry_after)
                    retries -= 1
                    continue
                resp.raise_for_status()
                data = resp.json()
                results.extend(data.get("value", []))
                url = data.get("@odata.nextLink")
            except httpx.HTTPStatusError as e:
                logger.error("HTTP error %s: %s", e.response.status_code, e)
                retries -= 1
                if retries == 0:
                    raise
        return results

    def get_managed_devices(self) -> list[dict[str, Any]]:
        url = "https://graph.microsoft.com/v1.0/deviceManagement/managedDevices"
        return self._request(url)

    def get_compliance_policies(self) -> list[dict[str, Any]]:
        url = "https://graph.microsoft.com/v1.0/deviceManagement/deviceCompliancePolicies"
        return self._request(url)

    def get_device_compliance_status(self, device_id: str) -> list[dict[str, Any]]:
        url = f"https://graph.microsoft.com/v1.0/deviceManagement/managedDevices/{device_id}/deviceCompliancePolicyStates"
        return self._request(url)

    def get_noncompliant_details(self) -> list[dict[str, Any]]:
        url = "https://graph.microsoft.com/v1.0/deviceManagement/managedDevices?$filter=complianceState eq 'noncompliant'"
        return self._request(url)
