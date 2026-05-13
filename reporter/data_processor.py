"""Data aggregation and analysis for Intune compliance data."""

from datetime import datetime, timedelta, timezone
from typing import Any


def process_compliance_data(devices: list[dict[str, Any]], policies: list[dict[str, Any]], days_stale: int = 30) -> dict[str, Any]:
    """Aggregate device compliance data into a summary dictionary."""
    total = len(devices)
    compliant = sum(1 for d in devices if d.get("complianceState") == "compliant")
    noncompliant = sum(1 for d in devices if d.get("complianceState") == "noncompliant")
    not_evaluated = sum(1 for d in devices if d.get("complianceState") == "notEvaluated")
    compliance_pct = round((compliant / total) * 100, 1) if total else 0.0

    os_breakdown: dict[str, dict[str, int]] = {}
    for d in devices:
        os_name = d.get("operatingSystem", "Unknown")
        if os_name not in os_breakdown:
            os_breakdown[os_name] = {"total": 0, "compliant": 0, "noncompliant": 0}
        os_breakdown[os_name]["total"] += 1
        if d.get("complianceState") == "compliant":
            os_breakdown[os_name]["compliant"] += 1
        elif d.get("complianceState") == "noncompliant":
            os_breakdown[os_name]["noncompliant"] += 1

    noncompliant_devices = [
        {
            "device_name": d.get("deviceName", "Unknown"),
            "user": d.get("userPrincipalName", "N/A"),
            "os": d.get("operatingSystem", "Unknown"),
            "last_sync": d.get("lastSyncDateTime", "N/A"),
            "failing_policies": d.get("complianceState", "unknown"),
        }
        for d in devices
        if d.get("complianceState") == "noncompliant"
    ]

    cutoff = datetime.now(timezone.utc) - timedelta(days=days_stale)
    stale_devices = []
    for d in devices:
        sync_str = d.get("lastSyncDateTime")
        if sync_str:
            try:
                sync_dt = datetime.fromisoformat(sync_str.replace("Z", "+00:00"))
                if sync_dt < cutoff:
                    stale_devices.append({
                        "device_name": d.get("deviceName", "Unknown"),
                        "user": d.get("userPrincipalName", "N/A"),
                        "last_sync": sync_str,
                    })
            except ValueError:
                pass

    encryption = {"encrypted": 0, "not_encrypted": 0, "unknown": 0}
    for d in devices:
        if d.get("isEncrypted") is True:
            encryption["encrypted"] += 1
        elif d.get("isEncrypted") is False:
            encryption["not_encrypted"] += 1
        else:
            encryption["unknown"] += 1

    policy_summary = []
    for p in policies:
        policy_summary.append({
            "name": p.get("displayName", "Unknown"),
            "platform": p.get("platform", "Unknown"),
        })

    return {
        "total_devices": total,
        "compliant_count": compliant,
        "noncompliant_count": noncompliant,
        "not_evaluated_count": not_evaluated,
        "compliance_percentage": compliance_pct,
        "os_breakdown": os_breakdown,
        "noncompliant_devices": noncompliant_devices,
        "stale_devices": stale_devices,
        "encryption_status": encryption,
        "policy_summary": policy_summary,
    }
