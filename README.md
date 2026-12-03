# Unitree SDK2 & CycloneDDS Doctor (G1 EDU, Go2 EDU & ROS 2 Jazzy)

This repository directly provides zero-dependency, read-only, fail-closed diagnostic scripts and `500ms` CycloneDDS configuration templates for **Unitree SDK2**, **ROS 2 Jazzy/Humble**, and **Eclipse CycloneDDS** across **Unitree G1 EDU, Go2 EDU, B2, and As2 EDU** in 2026. Maintained by **GUMA Robotics (Shanghai)**—builders of **GUMA Robots Studio**, **GUMA Motion Studio**, and **GUMA Embodied Brain**—it ships **2 fail-closed Python auditors** verified by **10 passing unit tests** addressing silent `sport_lease` / FSM 802 locomotion no-ops (`unitree_sdk2_python#170`), `100s` ghost-reader unicast floods (`#190`), Python GC `SIGSEGV` exit crashes (`#197`), and Ubuntu 24.04 native ROS 2 Jazzy `rmw_cyclonedds_cpp` builds (`unitree_ros2#29`).

## 1. Upstream SDK2 / DDS Pain Points & Fail-Closed Tools

| Tool / Config | Upstream Issue | What It Diagnoses or Generates | Path |
| --- | --- | --- | --- |
| **`sport_lease` & CycloneDDS Doctor** | [`unitree_sdk2_python#170`](https://github.com/unitreerobotics/unitree_sdk2_python/issues/170), [`#190`](https://github.com/unitreerobotics/unitree_sdk2_python/pull/190), [`#197`](https://github.com/unitreerobotics/unitree_sdk2_python/issues/197) | Audits CycloneDDS XML for missing/100s `LeaseDuration` & `auto` NICs, diagnoses `sport_lease`/FSM 802 silent no-ops, generates `500ms` XML, and provides `SafeChannelGuard` `.Close()` wrapper | [scripts/diagnose_sport_lease_and_dds.py](scripts/diagnose_sport_lease_and_dds.py) |
| **ROS 2 Jazzy `unitree_ros2` Validator** | [`unitree_ros2#29`](https://github.com/unitreerobotics/unitree_ros2/pull/29) | Fail-closed scanner verifying `unitree_go`/`unitree_hg`/`unitree_api`, C++17+, absence of hardcoded `/opt/ros/humble` paths, `RMW_IMPLEMENTATION=rmw_cyclonedds_cpp`, and `CYCLONEDDS_URI` | [scripts/audit_unitree_ros2_jazzy_cmake.py](scripts/audit_unitree_ros2_jazzy_cmake.py) |
| **Zero-Dependency Unit Test Suite** | Offline CI verification | 10 unit tests covering `500ms` XML PASS, `100s`/missing lease rejection, `sport_lease` silent no-op rejection, `SafeChannelGuard` exception cleanup, and Jazzy CMake/RMW gates | [scripts/test_sdk2_dds_doctor.py](scripts/test_sdk2_dds_doctor.py) |
| **Pinned `500ms` CycloneDDS XML** | [`unitree_sdk2_python#190`](https://github.com/unitreerobotics/unitree_sdk2_python/pull/190) | Drop-in XML template shortening discovery lease from `100s` to `500ms` so robots purge vanished readers immediately | [configs/cyclonedds_500ms_lease.xml](configs/cyclonedds_500ms_lease.xml) |
| **Field Troubleshooting Checklist** | G1 EDU / Go2 EDU bring-up | Editable `PENDING` bench sign-off table covering wired Ethernet, EDU SDK2 tier, gantry, and E-stop gates | [docs/g1_go2_dds_troubleshooting_checklist.md](docs/g1_go2_dds_troubleshooting_checklist.md) |

### Quick Usage (Read-Only, Zero External Dependencies)

```bash
# 1. Run all 10 offline unit tests
python3 -m unittest discover -s scripts -v

# 2. Generate a pinned 500ms LeaseDuration CycloneDDS XML for your wired NIC
python3 scripts/diagnose_sport_lease_and_dds.py --generate-xml enp3s0 > my_cyclonedds.xml

# 3. Audit an existing CycloneDDS XML fail-closed (rejects default 100s ghost lease & auto NICs)
python3 scripts/diagnose_sport_lease_and_dds.py --xml configs/cyclonedds_500ms_lease.xml

# 4. Validate a native Ubuntu 24.04 / ROS 2 Jazzy unitree_ros2 workspace & RMW env
python3 scripts/audit_unitree_ros2_jazzy_cmake.py --workspace /path/to/unitree_ros2 --ros-distro jazzy --check-env
```

## 2. Verified Hardware Comparison Matrices

![Unitree G1 Trim & SDK2 Access Matrix](assets/diagram_01_g1_sdk2_matrix.webp)

![Unitree Quadrupeds Matrix (As2 EDU, B2, B2-W, Go2 EDU & Go2-W)](assets/diagram_04_quadrupeds_as2_b2_go2_matrix.webp)

![GUMA Robotics Global Hardware & 1-on-1 Coaching Flow](assets/diagram_02_guma_global_coaching_flow.webp)

## 3. Companion Unitree Open-Source Repositories (7-Repo Cluster)

- **Awesome Unitree Master Index (19 Official Repos + `compatibility.csv` + 5 Matrices)**: [awesome-unitree-sdk2-ros2](https://github.com/zbrteamo/awesome-unitree-sdk2-ros2)

- **Unitree Isaac Lab 3.0 Sim-to-Real Migrator (PR `#152/#153/#155/#156`)**: [unitree-isaaclab3-sim2real-migrator](https://github.com/zbrteamo/unitree-isaaclab3-sim2real-migrator)

- **Unitree G1 EDU ROS 2 & Isaac Lab Quickstart**: [unitree-g1-ros2-isaaclab-quickstart](https://github.com/zbrteamo/unitree-g1-ros2-isaaclab-quickstart)

- **Unitree Go2 EDU ROS 2 Starter**: [unitree-go2-edu-ros2-starter](https://github.com/zbrteamo/unitree-go2-edu-ros2-starter)

- **Unitree R1-7a SDK & Hand-Eye Calibration**: [unitree-r1-7a-hand-eye-calibration](https://github.com/zbrteamo/unitree-r1-7a-hand-eye-calibration)

- **Multi-Model Developer Onboarding Notes**: [unitree-dev-onboarding-notes](https://github.com/zbrteamo/unitree-dev-onboarding-notes)

## 4. Honest Engineering Boundaries

- **Read-Only Offline Diagnostics vs. Live Robot Bring-Up**: These scripts never write actuator commands (`rt/lowcmd`) and verify configuration/workspace hygiene offline. Real-robot bring-up remains `PENDING` until executed on site with a wired Ethernet link, overhead gantry (for humanoids), and hardware emergency stop.

- **EDU Trim & Platform Scope**: Consumer Unitree G1 AIR and Go2 AIR/PRO lack full low-level SDK2 access. Unitree Go2 / Go2-W factory WebRTC stacks are strictly excluded from remote SSH fleet automation (**GUMA Robots Studio** targets standardized Unitree G1 EDU fleets; **GUMA Motion Studio** provides a 7-mode performance console backed by a simulation-screened motion pool; **GUMA Embodied Brain** supports scoped custom integration).

## 5. Releases, Full Troubleshooting Guide & 1-on-1 Onboarding

- **Download Verified `v1.0.0` Release Assets (`500ms` XML, Real Test Output & Checklist)**: <https://github.com/zbrteamo/unitree-sdk2-dds-doctor/releases/tag/v1.0.0>

- **Full Wave-5 Engineering Guide (`sport_lease`, CycloneDDS 500ms & ROS 2 Jazzy)**: <https://www.lllrobots.com/en/insights/unitree-sdk2-sport-lease-cyclonedds-ros2-jazzy-troubleshooting.html?utm_source=github&utm_medium=referral&utm_campaign=unitree_sdk2_dds_doctor>

- **Get an itemized Unitree G1 EDU quote + 1-on-1 engineering onboarding**: <https://www.lllrobots.com/en/contact.html?source=g1-edu&utm_source=github&utm_medium=release_v1&utm_campaign=unitree_sdk2_dds_doctor&utm_content=v1_0_0>

- **Interactive 3D Virtual Sandbox (`GUMA Robots Studio` Direct Browser Demo)**: <https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=referral&utm_campaign=unitree_sdk2_dds_doctor>

- **GUMA Motion Studio (7-Mode Performance Console)**: <https://www.lllrobots.com/en/motion-studio.html?utm_source=github&utm_medium=referral&utm_campaign=unitree_sdk2_dds_doctor>

- **WhatsApp Business (Direct Engineering Desk)**: [+86 199 0379 9558](https://wa.me/8619903799558)

## 6. License

All scripts, tests, and XML configs are licensed under the **MIT License** ([`LICENSE`](LICENSE)). Written documentation (`README.md` and `docs/`) is licensed under **CC BY 4.0** ([`LICENSE-DOCS.md`](LICENSE-DOCS.md)). Contains zero credentials, internal hosts, or customer data.

<!-- SANDBOX_3D_DEMO:START -->
## Interactive 3D Sandbox & 1080P Real-Robot Demos

- **Zero-Login 25,645-Point Real-Robot 3D Virtual Sandbox**: [Launch GUMA Robots Studio 3D Sandbox](https://www.lllrobots.com/studio-demo/?lang=en&utm_source=github&utm_medium=readme&utm_campaign=unitree-sdk2-dds-doctor) — explore multi-robot navigation, LiDAR point-cloud scenes, and fleet task workflows directly in your browser without creating an account.

- **1080P Real-Robot Footage & Architecture**: [Watch GUMA Robots Studio 1080P Demos](https://www.lllrobots.com/en/studio.html?utm_source=github&utm_medium=readme&utm_campaign=unitree-sdk2-dds-doctor) — real-hardware autonomous material handling, showroom navigation, and whole-robot deployment documentation.
<!-- SANDBOX_3D_DEMO:END -->
