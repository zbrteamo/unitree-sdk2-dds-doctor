# Unitree G1 EDU & Go2 EDU SDK2 / CycloneDDS Troubleshooting Checklist (v1.0.0)

> **Fail-Closed Policy**: Every physical hardware item starts as `PENDING`. Run read-only diagnostics before issuing any high-level locomotion (`LocoClient`) or low-level (`rt/lowcmd`) commands.

## 1. Upstream Issues Diagnosed by This Toolkit

| Upstream Issue / PR | Affected Hardware | Symptom | Verified Mitigation |
| --- | --- | --- | --- |
| [`unitree_sdk2_python#170`](https://github.com/unitreerobotics/unitree_sdk2_python/issues/170) | Unitree G1 EDU+ (`sw 1.5.3`) | `LocoClient.SetVelocity` / `SetFsmId` return `0` silently while robot ignores motion; `sport_lease` unreachable (FSM 802) | Capture read-only state snapshot, verify `sport_lease` availability & firmware state with `diagnose_sport_lease_and_dds.py` |
| [`unitree_sdk2_python#190`](https://github.com/unitreerobotics/unitree_sdk2_python/pull/190) | G1 EDU, Go2 EDU, B2, As2 EDU | Default `100s` CycloneDDS discovery lease keeps robot unicast-flooding dead readers after crash or container restart | Pin `<Discovery><LeaseDuration>500ms</LeaseDuration></Discovery>` and wired NIC via `cyclonedds_500ms_lease.xml` |
| [`unitree_sdk2_python#197`](https://github.com/unitreerobotics/unitree_sdk2_python/issues/197) | All `unitree_sdk2_python` hosts | Intermittent `SIGSEGV` at interpreter exit when CycloneDDS GC tears down unclosed publishers/subscribers | Wrap every `ChannelPublisher`/`ChannelSubscriber` in `SafeChannelGuard` (`try / finally: .Close()`) |
| [`unitree_ros2#29`](https://github.com/unitreerobotics/unitree_ros2/pull/29) | Ubuntu 24.04 + ROS 2 Jazzy hosts | Native Jazzy build fails on legacy `/opt/ros/humble` paths, `< C++17`, or wrong `RMW_IMPLEMENTATION` | Run `audit_unitree_ros2_jazzy_cmake.py --workspace <path> --ros-distro jazzy --check-env` |

## 2. Field Pre-Flight Checklist (`PENDING`)

- [ ] (`PENDING`) **EDU Trim & SDK2 Tier Confirmed**: Written Purchase Order confirms Unitree G1 EDU or Go2 EDU (consumer G1 AIR and Go2 AIR/PRO do not unlock full low-level SDK2).
- [ ] (`PENDING`) **Wired NIC & 500ms Lease Verified**: `python3 scripts/diagnose_sport_lease_and_dds.py --xml configs/cyclonedds_500ms_lease.xml` exited `0` using your exact wired Ethernet interface facing `192.168.123.x`.
- [ ] (`PENDING`) **Python & `.Close()` Guard Verified**: Python `3.10–3.12` active (avoid Python 3.13 `#29`) and all subscribers/publishers wrapped in `SafeChannelGuard`.
- [ ] (`PENDING`) **ROS 2 Jazzy / Humble RMW Verified**: `RMW_IMPLEMENTATION=rmw_cyclonedds_cpp`, `CYCLONEDDS_URI` points to an existing XML file, and `audit_unitree_ros2_jazzy_cmake.py` exited `0`.
- [ ] (`PENDING`) **Physical Safety Verified**: Load-rated gantry/overhead harness engaged (humanoids), physical E-stop tested, and read-only telemetry cadence confirmed before any motion command.

## 3. Honest Boundaries & Direct Engineering Support

- Unitree Go2 / Go2-W factory WebRTC stacks remain strictly excluded from remote SSH fleet automation (**GUMA Robots Studio** targets standardized Unitree G1 EDU fleets).
- **Full Wave-5 Deep Guide**: <https://www.lllrobots.com/en/insights/unitree-sdk2-sport-lease-cyclonedds-ros2-jazzy-troubleshooting.html?utm_source=github&utm_medium=release_v1&utm_campaign=unitree_sdk2_dds_doctor&utm_content=v1_0_0>
- **Get an itemized Unitree G1 EDU quote + 1-on-1 engineering onboarding**: <https://www.lllrobots.com/en/contact.html?source=g1-edu&utm_source=github&utm_medium=release_v1&utm_campaign=unitree_sdk2_dds_doctor&utm_content=v1_0_0>
- **WhatsApp Business**: [+86 199 0379 9558](https://wa.me/8619903799558)
