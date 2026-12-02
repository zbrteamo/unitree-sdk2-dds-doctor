#!/usr/bin/env python3
"""Read-only, fail-closed CycloneDDS & sport_lease doctor for Unitree SDK2.

Addresses three high-frequency field failures in unitreerobotics/unitree_sdk2_python:
  1. Issue #170 (G1 EDU+ sw 1.5.3): LocoClient.SetVelocity / SetFsmId returning rc=0
     silently when `sport_lease` is unreachable or FSM 802 lacks an active control lease.
  2. PR #190 (Go2 / B2 / As2 / G1): Default CycloneDDS discovery lease (100 s) causing
     the robot to unicast-flood vanished readers after process exit or container restart.
     Audits XML configs fail-closed and generates a pinned 500 ms LeaseDuration XML.
  3. Issue #197: Python GC SIGSEGV at interpreter teardown when ChannelPublisher or
     ChannelSubscriber is garbage-collected without calling Close(). Provides a reusable
     SafeChannelGuard context manager guaranteeing Close() in __exit__.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

DURATION_RE = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*(ns|us|ms|s|min|h)\s*$", re.IGNORECASE)
UNIT_TO_MS = {
    "ns": 1e-6,
    "us": 1e-3,
    "ms": 1.0,
    "s": 1000.0,
    "min": 60_000.0,
    "h": 3_600_000.0,
}


class SafeChannelGuard:
    """Context manager ensuring CycloneDDS ChannelPublisher/ChannelSubscriber.Close() runs.

    Prevents intermittent SIGSEGV during Python interpreter finalization
    (see unitreerobotics/unitree_sdk2_python#197).
    """

    def __init__(self, channel: Any) -> None:
        self._channel = channel
        self.closed = False

    def __enter__(self) -> Any:
        return self._channel

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> bool:
        if not self.closed and self._channel is not None:
            close_fn = getattr(self._channel, "Close", None)
            if callable(close_fn):
                close_fn()
                self.closed = True
        return False


def parse_duration_ms(raw: str) -> Optional[float]:
    txt = (raw or "").strip().lower()
    if txt in ("inf", "infinity"):
        return float("inf")
    m = DURATION_RE.match(txt)
    if not m:
        return None
    val = float(m.group(1))
    unit = m.group(2).lower()
    return val * UNIT_TO_MS[unit]


def generate_cyclonedds_500ms_xml(interface_name: str = "enp3s0") -> str:
    iface = (interface_name or "").strip()
    if not iface or iface.lower() in ("auto", "any", "*"):
        raise ValueError("interface_name must be an explicit wired NIC name (e.g., enp3s0 or eth0), not 'auto'")
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<CycloneDDS xmlns="https://cdds.io/config">
  <Domain id="any">
    <General>
      <Interfaces>
        <NetworkInterface name="{iface}" priority="default" multicast="default" />
      </Interfaces>
      <AllowMulticast>default</AllowMulticast>
    </General>
    <Discovery>
      <!-- Shortened from CycloneDDS 100s default per unitree_sdk2_python PR #190 -->
      <LeaseDuration>500ms</LeaseDuration>
    </Discovery>
  </Domain>
</CycloneDDS>
"""


def _strip_ns(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def audit_cyclonedds_xml(xml_path: Path, max_lease_ms: float = 1000.0) -> Dict[str, Any]:
    errors: List[str] = []
    warnings: List[str] = []
    interfaces: List[str] = []
    lease_raw: Optional[str] = None
    lease_ms: Optional[float] = None

    if not xml_path.exists() or not xml_path.is_file():
        return {
            "file": str(xml_path),
            "passed": False,
            "errors": [f"CycloneDDS XML file not found: {xml_path}"],
            "warnings": [],
            "interfaces": [],
            "lease_duration_raw": None,
            "lease_duration_ms": None,
        }

    try:
        tree = ET.parse(xml_path)
        root = tree.getroot()
    except Exception as exc:
        return {
            "file": str(xml_path),
            "passed": False,
            "errors": [f"Invalid XML syntax in {xml_path}: {exc}"],
            "warnings": [],
            "interfaces": [],
            "lease_duration_raw": None,
            "lease_duration_ms": None,
        }

    if _strip_ns(root.tag) != "CycloneDDS":
        errors.append(f"Unexpected XML root element <{_strip_ns(root.tag)}>; expected <CycloneDDS>")

    for elem in root.iter():
        tag = _strip_ns(elem.tag)
        if tag == "NetworkInterface":
            name = (elem.attrib.get("name") or elem.attrib.get("address") or "").strip()
            if name:
                interfaces.append(name)
        elif tag == "NetworkInterfaceAddress":
            txt = (elem.text or "").strip()
            if txt:
                interfaces.append(txt)
        elif tag == "LeaseDuration":
            lease_raw = (elem.text or "").strip()

    if not interfaces:
        errors.append(
            "No explicit <NetworkInterface name='...'/> found; CycloneDDS may bind to Wi-Fi or Docker bridge instead of wired robot Ethernet"
        )
    else:
        for iface in interfaces:
            if iface.lower() in ("auto", "any", "lo", "wlan0", "docker0"):
                errors.append(
                    f"Unsafe/ambiguous NetworkInterface '{iface}' configured; pin the exact wired Ethernet NIC facing 192.168.123.x"
                )

    if lease_raw is None:
        errors.append(
            "Missing <Discovery><LeaseDuration> (defaults to 100s ghost lease; robot keeps unicast-writing to dead readers — see unitree_sdk2_python PR #190). Set 500ms."
        )
    else:
        lease_ms = parse_duration_ms(lease_raw)
        if lease_ms is None:
            errors.append(f"Unparseable LeaseDuration='{lease_raw}' (expected e.g. '500ms')")
        elif lease_ms <= 0 or lease_ms > max_lease_ms:
            errors.append(
                f"LeaseDuration={lease_raw} ({lease_ms} ms) exceeds fail-closed limit {max_lease_ms} ms "
                f"(recommended: 500ms per unitree_sdk2_python PR #190)"
            )

    return {
        "file": str(xml_path),
        "interfaces": interfaces,
        "lease_duration_raw": lease_raw,
        "lease_duration_ms": lease_ms,
        "max_lease_ms": max_lease_ms,
        "passed": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
    }


def diagnose_sport_lease_snapshot(snapshot: Dict[str, Any]) -> Dict[str, Any]:
    """Fail-closed diagnostic on a read-only G1/Go2 sport_lease & runtime telemetry snapshot."""
    errors: List[str] = []
    warnings: List[str] = []
    required = ("robot_model", "sport_lease_reachable", "fsm_id")
    for k in required:
        if k not in snapshot:
            errors.append(f"Missing required snapshot field '{k}'")

    if snapshot.get("status") == "PENDING":
        errors.append("Snapshot status is PENDING; record observed bench telemetry before clearing pre-flight")

    if snapshot.get("sport_lease_reachable") is False:
        errors.append(
            "sport_lease unreachable: high-level LocoClient.SetVelocity/SetFsmId may return rc=0 silently without moving the robot "
            "(see unitree_sdk2_python#170 for G1 EDU+ sw 1.5.3)"
        )

    fsm_id = snapshot.get("fsm_id")
    set_vel_rc = snapshot.get("set_velocity_rc")
    obs_vel = snapshot.get("observed_velocity_mps")
    if set_vel_rc == 0 and obs_vel is not None and abs(float(obs_vel)) < 1e-3 and snapshot.get("commanded_velocity_mps", 0.0) != 0.0:
        errors.append(
            f"Silent locomotion no-op detected (fsm_id={fsm_id}, set_velocity_rc=0, commanded!=0, observed_velocity_mps={obs_vel}); "
            "verify sport_lease ownership and robot motion service firmware (unitree_sdk2_python#170)"
        )

    py_ver = str(snapshot.get("python_version") or "")
    if py_ver.startswith("3.13") or py_ver.startswith("3.14"):
        errors.append(
            f"Python {py_ver} hits upstream cyclonedds build/compatibility issues (unitree_sdk2_python#29); pin Python 3.10-3.12"
        )

    if snapshot.get("close_guard_enabled") is False:
        errors.append(
            "close_guard_enabled=false: dropping ChannelPublisher/ChannelSubscriber without Close() risks GC SIGSEGV (unitree_sdk2_python#197)"
        )

    return {
        "robot_model": snapshot.get("robot_model"),
        "fsm_id": fsm_id,
        "sport_lease_reachable": snapshot.get("sport_lease_reachable"),
        "passed": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Read-only, fail-closed Unitree SDK2 sport_lease & CycloneDDS 500ms lease doctor."
    )
    parser.add_argument("--xml", help="Path to cyclonedds.xml to audit fail-closed")
    parser.add_argument(
        "--max-lease-ms",
        type=float,
        default=1000.0,
        help="Maximum allowed Discovery LeaseDuration in ms (default: 1000.0)",
    )
    parser.add_argument(
        "--snapshot",
        help="Optional JSON file with observed sport_lease / FSM / Python version snapshot",
    )
    parser.add_argument(
        "--generate-xml",
        metavar="NIC",
        help="Print a ready-to-use 500ms LeaseDuration CycloneDDS XML pinned to wired NIC (e.g., enp3s0)",
    )
    args = parser.parse_args(argv)

    if args.generate_xml:
        print(generate_cyclonedds_500ms_xml(args.generate_xml).rstrip())
        return 0

    if not args.xml and not args.snapshot:
        parser.error("Provide at least one of --xml, --snapshot, or --generate-xml")

    report: Dict[str, Any] = {"overall_passed": True}
    if args.xml:
        xml_res = audit_cyclonedds_xml(Path(args.xml), max_lease_ms=args.max_lease_ms)
        report["cyclonedds_xml_audit"] = xml_res
        if not xml_res["passed"]:
            report["overall_passed"] = False

    if args.snapshot:
        snap_path = Path(args.snapshot)
        if not snap_path.exists():
            report["sport_lease_audit"] = {"passed": False, "errors": [f"Snapshot file not found: {snap_path}"]}
            report["overall_passed"] = False
        else:
            snap_data = json.loads(snap_path.read_text(encoding="utf-8"))
            snap_res = diagnose_sport_lease_snapshot(snap_data)
            report["sport_lease_audit"] = snap_res
            if not snap_res["passed"]:
                report["overall_passed"] = False

    print(json.dumps(report, indent=2))
    return 0 if report["overall_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
