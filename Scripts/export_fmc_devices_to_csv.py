#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
export_fmc_devices_to_csv.py

Connects to a Cisco FMC and exports all registered devices (FTDs) to a
timestamped CSV file.

Usage:
    Run this script directly. It will prompt for FMC credentials.
    The CSV file is written to OUTPUT_DIR.

Outputs (created in OUTPUT_DIR):
    - fmc_devices_YYYYMMDD-HHMMSS.csv
      -> name,hostname,model,license_caps

    The 'license_caps' column is a list in the FMC response; it is
    serialized as a semicolon-separated string (e.g. "BASE;THREAT;MALWARE").

Dependencies:
    - utils: shared FMC connection and I/O helpers.
    - fireREST: Firepower Management Center Python client library.

Author:
    Christian Méndez Murillo
"""

from __future__ import annotations

import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List

import utils

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

OUTPUT_DIR: Path = Path(__file__).resolve().parent.parent / "output"
CSV_FIELDS: List[str] = ["name", "hostname", "model", "license_caps"]
LICENSE_SEPARATOR: str = ";"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def export_devices(fmc, ts: str) -> str:
    """
    Export all registered devices to a CSV file.

    The 'license_caps' list is joined into a single string using
    LICENSE_SEPARATOR so it fits in one CSV cell.

    Args:
        fmc: Authenticated FMC client instance.
        ts (str): Timestamp string used in the output filename.

    Returns:
        str: Path to the written CSV file, or an empty string on failure.
    """
    try:
        devices: List = fmc.device.devicerecord.get()
    except Exception as e:
        logger.error("Failed to retrieve devices from FMC: %s", e)
        return ""

    if not devices:
        logger.warning("No devices found in FMC.")
        return ""

    rows: List[Dict] = []
    for d in devices:
        license_caps = d.get("license_caps") or []

        rows.append({
            "name":         d.get("name", ""),
            "hostname":     d.get("hostName", ""),
            "model":        d.get("model", ""),
            "license_caps": LICENSE_SEPARATOR.join(str(cap) for cap in license_caps),
        })

    path = OUTPUT_DIR / f"fmc_devices_{ts}.csv"
    utils.write_csv(str(path), rows, CSV_FIELDS)
    logger.info("Devices exported: %d -> %s", len(rows), path)
    return str(path)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    """
    Connect to FMC and export all registered devices to a CSV file.
    """
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")

    logger.info("Enter credentials for FMC.")
    credentials = utils.prompt_fmc_credentials()
    fmc = utils.fmc_connect(*credentials)

    export_devices(fmc, ts)

    logger.info("CSV generated.")

    fmc.conn.session.close()
    logger.info("FMC session closed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
