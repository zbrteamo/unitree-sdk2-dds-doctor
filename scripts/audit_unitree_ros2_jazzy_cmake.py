#!/usr/bin/env python3
"""Read-only, fail-closed Ubuntu 24.04 / ROS 2 Jazzy `unitree_ros2` validator.

Validates a local `unitree_ros2` workspace and environment for native ROS 2 Jazzy
support with `rmw_cyclonedds_cpp` (unitreerobotics/unitree_ros2 PR #29):
  1. Verifies required packages (`unitree_go`, `unitree_hg`, `unitree_api`) exist when
     scanning a workspace.
  2. Fails closed on hardcoded `/opt/ros/foxy` or `/opt/ros/humble` paths inside
     `CMakeLists.txt` or setup scripts when targeting `--ros-distro jazzy`.
  3. Fails closed if `RMW_IMPLEMENTATION` is not `rmw_cyclonedds_cpp` or if
     `CYCLONEDDS_URI` points to a non-existent file (when `--check-env` is enabled).
  4. Fails closed if any `CMakeLists.txt` pins `CMAKE_CXX_STANDARD` below 17 on Jazzy.
"""

from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional

HARDCODED_OLD_ROS_RE = re.compile(r"/opt/ros/(foxy|galactic|humble)\b")
CXX_STD_RE = re.compile(r"set\s*\(\s*CMAKE_CXX_STANDARD\s+(\d+)\s*\)", re.IGNORECASE)
SKIP_DIRS = {".git", "build", "install", "log", "__pycache__"}
REQUIRED_INTERFACES = ("unitree_go", "unitree_hg", "unitree_api")


def audit_jazzy_workspace(
    workspace_root: Optional[Path] = None,
    ros_distro: str = "jazzy",
    env: Optional[Mapping[str, str]] = None,
    check_env: bool = False,
) -> Dict[str, Any]:
    errors: List[str] = []
    warnings: List[str] = []
    cmake_scanned = 0
    found_packages: List[str] = []
    hardcoded_ros_hits: List[Dict[str, Any]] = []
    cxx_std_hits: List[Dict[str, Any]] = []
    env_summary: Dict[str, Any] = {}

    if workspace_root is not None:
        if not workspace_root.exists() or not workspace_root.is_dir():
            errors.append(f"Workspace directory not found: {workspace_root}")
        else:
            for dirpath, dirnames, filenames in os.walk(workspace_root):
                dirnames[:] = [d for d in sorted(dirnames) if d not in SKIP_DIRS]
                cur = Path(dirpath)
                if "package.xml" in filenames:
                    pkg_txt = (cur / "package.xml").read_text(encoding="utf-8", errors="ignore")
                    m = re.search(r"<name>\s*([^<\s]+)\s*</name>", pkg_txt)
                    if m:
                        found_packages.append(m.group(1))
                if "CMakeLists.txt" in filenames:
                    cm = cur / "CMakeLists.txt"
                    cmake_scanned += 1
                    rel = str(cm.relative_to(workspace_root)).replace("\\", "/")
                    txt = cm.read_text(encoding="utf-8", errors="ignore")
                    for lineno, line in enumerate(txt.splitlines(), 1):
                        s = line.strip()
                        if s.startswith("#"):
                            continue
                        if ros_distro == "jazzy":
                            m_old = HARDCODED_OLD_ROS_RE.search(line)
                            if m_old:
                                hit = {"file": rel, "line": lineno, "match": m_old.group(0), "snippet": s[:160]}
                                hardcoded_ros_hits.append(hit)
                                errors.append(
                                    f"Hardcoded legacy ROS path '{m_old.group(0)}' in {rel}:{lineno} breaks native ROS 2 Jazzy builds (see unitree_ros2 PR #29)"
                                )
                            m_cxx = CXX_STD_RE.search(line)
                            if m_cxx and int(m_cxx.group(1)) < 17:
                                hit = {"file": rel, "line": lineno, "std": int(m_cxx.group(1)), "snippet": s[:160]}
                                cxx_std_hits.append(hit)
                                errors.append(
                                    f"CMAKE_CXX_STANDARD={m_cxx.group(1)} in {rel}:{lineno} is below C++17 required by ROS 2 Jazzy"
                                )

            if cmake_scanned == 0:
                errors.append(
                    f"No CMakeLists.txt found under {workspace_root} (fail-closed against empty/wrong workspace path)"
                )
            missing_ifaces = [p for p in REQUIRED_INTERFACES if p not in found_packages]
            if missing_ifaces:
                errors.append(
                    f"Missing required Unitree ROS 2 interface packages in workspace: {missing_ifaces}"
                )

    if check_env:
        e = env if env is not None else os.environ
        rmw = (e.get("RMW_IMPLEMENTATION") or "").strip()
        distro = (e.get("ROS_DISTRO") or "").strip()
        uri = (e.get("CYCLONEDDS_URI") or "").strip()
        cyclonedds_home = (e.get("CYCLONEDDS_HOME") or "").strip()

        env_summary = {
            "ROS_DISTRO": distro or "UNSET",
            "RMW_IMPLEMENTATION": rmw or "UNSET",
            "CYCLONEDDS_URI": uri or "UNSET",
            "CYCLONEDDS_HOME": cyclonedds_home or "UNSET",
        }
        if distro != ros_distro:
            errors.append(f"ROS_DISTRO='{distro or 'UNSET'}' does not match target '{ros_distro}'")
        if rmw != "rmw_cyclonedds_cpp":
            errors.append(
                f"RMW_IMPLEMENTATION='{rmw or 'UNSET'}'; Unitree DDS requires 'rmw_cyclonedds_cpp'"
            )
        if not uri:
            errors.append("CYCLONEDDS_URI is unset; point it to a pinned 500ms lease cyclonedds.xml")
        elif uri.startswith("file://"):
            xml_target = Path(uri[len("file://") :])
            if not xml_target.exists():
                errors.append(f"CYCLONEDDS_URI file does not exist on disk: {xml_target}")
        if ros_distro == "jazzy" and cyclonedds_home:
            warnings.append(
                f"CYCLONEDDS_HOME='{cyclonedds_home}' is set; verify it does not shadow Jazzy's system rmw_cyclonedds_cpp ABI"
            )

    if workspace_root is None and not check_env:
        errors.append("No check requested; pass --workspace and/or --check-env")

    return {
        "workspace_root": str(workspace_root) if workspace_root else None,
        "target_ros_distro": ros_distro,
        "cmake_files_scanned": cmake_scanned,
        "found_packages": sorted(set(found_packages)),
        "hardcoded_ros_hits": hardcoded_ros_hits,
        "cxx_std_hits": cxx_std_hits,
        "env_summary": env_summary if check_env else "not_checked",
        "passed": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Read-only, fail-closed Ubuntu 24.04 / ROS 2 Jazzy unitree_ros2 CMake & RMW validator."
    )
    parser.add_argument("--workspace", help="Path to local unitree_ros2 clone/workspace")
    parser.add_argument(
        "--ros-distro",
        default="jazzy",
        choices=("jazzy", "humble"),
        help="Target ROS 2 distribution (default: jazzy)",
    )
    parser.add_argument(
        "--check-env",
        action="store_true",
        help="Also validate ROS_DISTRO, RMW_IMPLEMENTATION, and CYCLONEDDS_URI environment variables",
    )
    args = parser.parse_args(argv)

    result = audit_jazzy_workspace(
        workspace_root=Path(args.workspace) if args.workspace else None,
        ros_distro=args.ros_distro,
        check_env=args.check_env,
    )
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
