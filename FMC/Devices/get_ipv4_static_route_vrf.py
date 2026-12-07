#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
get_ipv4_static_route_vrf.py

Connects to a Cisco FMC and retrieves all IPv4 static routes configured in a
specific VRF (virtual router) of an FTD device, saving the result to a JSON
file.

API endpoint (FMC OAS 7.6.5):
    GET /api/fmc_config/v1/domain/{domainUUID}/devices/devicerecords/
        {containerUUID}/routing/virtualrouters/{virtualrouterUUID}/ipv4staticroutes

Usage:
    Run this script directly. It will prompt for FMC credentials.
    Set FTD_UUID to the UUID of the target FTD device and VRF_UUID to the
    UUID of the virtual router.

Dependencies:
    - utils: shared FMC connection and I/O helpers.
    - fireREST: Firepower Management Center Python client library.

Author:
    Christian Méndez Murillo
"""

from __future__ import annotations

import logging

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

OUTPUT_FILE: str = "../Responses/ftd_ipv4_static_route_vrf.json"
FTD_UUID: str    = "64da6104-4f9b-11f1-9739-dcd1e11b148d"
VRF_UUID: str    = "00000000-0000-0000-0000-000000000000"  # Replace with the VRF UUID


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    """Retrieve IPv4 static routes from a VRF on an FTD device and save to JSON."""
    credentials = utils.prompt_fmc_credentials()
    fmc = utils.fmc_connect(*credentials)

    try:
        response = fmc.device.devicerecord.routing.virtualrouter.ipv4staticroute.get(
            container_uuid=FTD_UUID,
            child_container_uuid=VRF_UUID,
        )
    except Exception:
        logger.exception(
            "Failed to retrieve IPv4 static routes for device '%s', VRF '%s'.",
            FTD_UUID, VRF_UUID,
        )
        raise SystemExit(1)

    if not response:
        logger.warning(
            "No IPv4 static routes found for device '%s', VRF '%s'.",
            FTD_UUID, VRF_UUID,
        )
        raise SystemExit(0)

    utils.save_json_to_file(filename=OUTPUT_FILE, data=response)

    fmc.conn.session.close()
    logger.info("FMC session closed.")


if __name__ == "__main__":
    main()
