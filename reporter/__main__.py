"""CLI entry point for intune-health-reporter."""

import argparse
import json
import logging
import sys

from .data_processor import process_compliance_data
from .email_sender import send_report
from .graph_client import GraphClient
from .report_generator import generate_report

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger(__name__)


def main() -> int:
    parser = argparse.ArgumentParser(description="Intune Health Reporter")
    parser.add_argument("--output", default="./compliance-report.html", help="Report output path")
    parser.add_argument("--email", help="Recipient email address")
    parser.add_argument("--days-stale", type=int, default=30, help="Stale device threshold")
    parser.add_argument("--format", choices=["html", "json"], default="html", help="Output format")
    parser.add_argument("--quiet", action="store_true", help="Suppress console output")
    args = parser.parse_args()

    if not args.quiet:
        logger.info("Connecting to Graph API...")
    client = GraphClient()

    if not args.quiet:
        logger.info("Fetching managed devices...")
    devices = client.get_managed_devices()
    if not args.quiet:
        logger.info("Fetched %d devices", len(devices))

    if not args.quiet:
        logger.info("Fetching compliance policies...")
    policies = client.get_compliance_policies()

    if not args.quiet:
        logger.info("Processing data...")
    data = process_compliance_data(devices, policies, days_stale=args.days_stale)
    if not args.quiet:
        logger.info("Found %d noncompliant devices", data["noncompliant_count"])
        logger.info("Found %d stale devices", len(data["stale_devices"]))

    if args.format == "json":
        Path(args.output).write_text(json.dumps(data, indent=2, default=str))
    else:
        generate_report(data, args.output)

    if not args.quiet:
        logger.info("Report generated at %s", args.output)

    if args.email:
        send_report(args.email, "Intune Compliance Report", args.output)

    return 0


if __name__ == "__main__":
    sys.exit(main())
