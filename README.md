# intune-health-reporter

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A CLI tool that queries Microsoft Graph API for Intune device compliance data and generates professional HTML reports.

## Prerequisites

- Azure AD app registration with these permissions:
  - `DeviceManagementManagedDevices.Read.All`
  - `DeviceManagementConfiguration.Read.All`
- Client credentials (Tenant ID, Client ID, Client Secret)

## Setup

1. Register an app in Azure AD
2. Grant the required permissions and admin consent
3. Copy `.env.example` to `.env` and fill in your credentials

## Usage

```bash
# Generate HTML report
python -m reporter

# JSON output
python -m reporter --format json --output report.json

# Email delivery
python -m reporter --email admin@company.com

# Custom stale threshold
python -m reporter --days-stale 60
```

## Docker

```bash
docker compose up
```

## Sample Output

The HTML report includes:
- Summary cards (total devices, compliance %, non-compliant, stale)
- Compliance by OS table
- Non-compliant devices table
- Stale devices table
- Encryption status summary

## License

MIT License — see [LICENSE](LICENSE)
