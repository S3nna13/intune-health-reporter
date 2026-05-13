"""HTML report generator using Jinja2."""

import datetime
from pathlib import Path
from typing import Any

from jinja2 import Template


def generate_report(data: dict[str, Any], output_path: str) -> str:
    """Render an HTML compliance report from processed data."""
    template = Template(Path(__file__).parent.parent / "templates" / "report.html").read_text()
    j2 = Template(template)
    html = j2.render(
        generated_at=datetime.datetime.now().isoformat(),
        tenant_name="Your Tenant",
        device_count=data["total_devices"],
        compliance_pct=data["compliance_percentage"],
        noncompliant_count=data["noncompliant_count"],
        stale_count=len(data["stale_devices"]),
        os_breakdown=data["os_breakdown"],
        noncompliant_devices=data["noncompliant_devices"],
        stale_devices=data["stale_devices"],
        encryption_status=data["encryption_status"],
        policy_summary=data["policy_summary"],
    )
    Path(output_path).write_text(html, encoding="utf-8")
    return output_path
