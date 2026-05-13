"""Tests for data_processor."""

from reporter.data_processor import process_compliance_data


def test_process_compliance_data():
    devices = [
        {"deviceName": "D1", "complianceState": "compliant", "operatingSystem": "Windows", "lastSyncDateTime": "2026-01-20T10:00:00Z", "isEncrypted": True},
        {"deviceName": "D2", "complianceState": "noncompliant", "operatingSystem": "iOS", "lastSyncDateTime": "2026-01-01T10:00:00Z", "isEncrypted": False},
    ]
    policies = [{"displayName": "Policy1", "platform": "windows10"}]
    result = process_compliance_data(devices, policies, days_stale=7)
    assert result["total_devices"] == 2
    assert result["compliant_count"] == 1
    assert result["noncompliant_count"] == 1
    assert result["compliance_percentage"] == 50.0
    assert len(result["stale_devices"]) == 1
