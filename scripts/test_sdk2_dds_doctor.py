#!/usr/bin/env python3
"""Zero-dependency unit test suite (10 tests) for unitree-sdk2-dds-doctor."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from audit_unitree_ros2_jazzy_cmake import audit_jazzy_workspace, main as jazzy_main
from diagnose_sport_lease_and_dds import (
    SafeChannelGuard,
    audit_cyclonedds_xml,
    diagnose_sport_lease_snapshot,
    generate_cyclonedds_500ms_xml,
    main as dds_main,
)


class _DummyChannel:
    def __init__(self) -> None:
        self.close_calls = 0

    def Close(self) -> None:
        self.close_calls += 1


class TestDiagnoseSportLeaseAndDDS(unittest.TestCase):
    def test_generated_500ms_xml_passes_audit(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            xml_path = Path(td) / "cyclonedds_500ms.xml"
            xml_path.write_text(generate_cyclonedds_500ms_xml("enp3s0"), encoding="utf-8")
            res = audit_cyclonedds_xml(xml_path)
            self.assertTrue(res["passed"], res)
            self.assertEqual(res["lease_duration_ms"], 500.0)
            self.assertEqual(res["interfaces"], ["enp3s0"])
            self.assertEqual(dds_main(["--xml", str(xml_path)]), 0)

    def test_missing_lease_duration_fails_closed_pr190(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            xml_path = Path(td) / "default_100s.xml"
            xml_path.write_text(
                '<CycloneDDS><Domain><General><Interfaces><NetworkInterface name="enp3s0"/></Interfaces></General></Domain></CycloneDDS>',
                encoding="utf-8",
            )
            res = audit_cyclonedds_xml(xml_path)
            self.assertFalse(res["passed"])
            self.assertTrue(any("100s" in e or "PR #190" in e for e in res["errors"]))
            self.assertEqual(dds_main(["--xml", str(xml_path)]), 1)

    def test_excessive_100s_lease_and_auto_nic_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            xml_path = Path(td) / "bad_lease.xml"
            xml_path.write_text(
                '<CycloneDDS><Domain><General><Interfaces><NetworkInterface name="auto"/></Interfaces></General>'
                "<Discovery><LeaseDuration>100s</LeaseDuration></Discovery></Domain></CycloneDDS>",
                encoding="utf-8",
            )
            res = audit_cyclonedds_xml(xml_path)
            self.assertFalse(res["passed"])
            self.assertEqual(len(res["errors"]), 2)

    def test_sport_lease_unreachable_silent_noop_fails_closed_issue170(self) -> None:
        snap = {
            "robot_model": "Unitree G1 EDU+ (sw 1.5.3)",
            "fsm_id": 802,
            "sport_lease_reachable": False,
            "set_velocity_rc": 0,
            "commanded_velocity_mps": 0.3,
            "observed_velocity_mps": 0.0,
            "python_version": "3.13.1",
            "close_guard_enabled": False,
        }
        res = diagnose_sport_lease_snapshot(snap)
        self.assertFalse(res["passed"])
        self.assertTrue(any("sport_lease unreachable" in e for e in res["errors"]))
        self.assertTrue(any("Silent locomotion no-op" in e for e in res["errors"]))
        self.assertTrue(any("Python 3.13.1" in e for e in res["errors"]))
        self.assertTrue(any("SIGSEGV" in e for e in res["errors"]))

    def test_healthy_sport_lease_snapshot_passes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            snap_file = Path(td) / "healthy_snap.json"
            snap_file.write_text(
                json.dumps(
                    {
                        "robot_model": "Unitree G1 EDU",
                        "fsm_id": 500,
                        "sport_lease_reachable": True,
                        "set_velocity_rc": 0,
                        "commanded_velocity_mps": 0.0,
                        "observed_velocity_mps": 0.0,
                        "python_version": "3.10.12",
                        "close_guard_enabled": True,
                    }
                ),
                encoding="utf-8",
            )
            self.assertEqual(dds_main(["--snapshot", str(snap_file)]), 0)

    def test_safe_channel_guard_closes_on_normal_and_exception_exit_issue197(self) -> None:
        ch1 = _DummyChannel()
        with SafeChannelGuard(ch1):
            pass
        self.assertEqual(ch1.close_calls, 1)

        ch2 = _DummyChannel()
        with self.assertRaises(RuntimeError):
            with SafeChannelGuard(ch2):
                raise RuntimeError("simulated callback error")
        self.assertEqual(ch2.close_calls, 1)


class TestAuditUnitreeRos2JazzyCmake(unittest.TestCase):
    def _create_min_workspace(self, root: Path, extra_cmake: str = "") -> None:
        for pkg in ("unitree_go", "unitree_hg", "unitree_api"):
            d = root / "cyclonedds_ws/src" / pkg
            d.mkdir(parents=True, exist_ok=True)
            (d / "package.xml").write_text(f"<package><name>{pkg}</name></package>\n", encoding="utf-8")
            (d / "CMakeLists.txt").write_text(
                "cmake_minimum_required(VERSION 3.16)\nset(CMAKE_CXX_STANDARD 17)\n" + extra_cmake,
                encoding="utf-8",
            )

    def test_clean_jazzy_workspace_and_env_passes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._create_min_workspace(root)
            xml_path = root / "cyclonedds.xml"
            xml_path.write_text(generate_cyclonedds_500ms_xml("enp3s0"), encoding="utf-8")
            env = {
                "ROS_DISTRO": "jazzy",
                "RMW_IMPLEMENTATION": "rmw_cyclonedds_cpp",
                "CYCLONEDDS_URI": f"file://{xml_path}",
            }
            res = audit_jazzy_workspace(root, ros_distro="jazzy", env=env, check_env=True)
            self.assertTrue(res["passed"], res)
            self.assertEqual(jazzy_main(["--workspace", str(root), "--ros-distro", "jazzy"]), 0)

    def test_hardcoded_humble_path_and_cpp14_rejected_on_jazzy(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._create_min_workspace(
                root,
                extra_cmake="set(CMAKE_CXX_STANDARD 14)\ninclude_directories(/opt/ros/humble/include)\n",
            )
            res = audit_jazzy_workspace(root, ros_distro="jazzy")
            self.assertFalse(res["passed"])
            self.assertGreaterEqual(len(res["hardcoded_ros_hits"]), 1)
            self.assertGreaterEqual(len(res["cxx_std_hits"]), 1)
            self.assertEqual(jazzy_main(["--workspace", str(root), "--ros-distro", "jazzy"]), 1)

    def test_wrong_rmw_and_missing_cyclonedds_uri_fails_closed(self) -> None:
        env = {
            "ROS_DISTRO": "jazzy",
            "RMW_IMPLEMENTATION": "rmw_fastrtps_cpp",
            "CYCLONEDDS_URI": "",
        }
        res = audit_jazzy_workspace(workspace_root=None, ros_distro="jazzy", env=env, check_env=True)
        self.assertFalse(res["passed"])
        self.assertTrue(any("rmw_cyclonedds_cpp" in e for e in res["errors"]))
        self.assertTrue(any("CYCLONEDDS_URI" in e for e in res["errors"]))

    def test_empty_workspace_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            res = audit_jazzy_workspace(Path(td), ros_distro="jazzy")
            self.assertFalse(res["passed"])
            self.assertTrue(any("No CMakeLists.txt" in e for e in res["errors"]))


if __name__ == "__main__":
    unittest.main()
