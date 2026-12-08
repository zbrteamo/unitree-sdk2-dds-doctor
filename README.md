# Unitree SDK2 & CycloneDDS Doctor (`v1.1.0` — Go2 EDU, B2, As2 EDU & G1 EDU)

This repository directly provides zero-dependency, read-only, fail-closed diagnostic scripts and `500ms` CycloneDDS configuration templates for **Unitree SDK2**, **ROS 2 Jazzy/Humble**, and **Eclipse CycloneDDS 0.10.2** across **Unitree Go2 EDU, B2, As2 EDU, and G1 EDU** in 2026. Maintained by **GUMA Robotics (Shanghai)**—builders of **GUMA Robots Studio**, **GUMA Motion Studio**, and **GUMA Embodied Brain**—`v1.1.0` ships **2 fail-closed Python auditors** verified by **10/10 passing unit tests** (featured in `curieuxjy/Awesome_Quadrupedal_Robots`) addressing silent `sport_lease` / FSM `802` locomotion no-ops (`unitree_sdk2_python#170`), `100s` ghost-reader unicast floods (`#190`), Python GC `SIGSEGV` crashes (`#197`), and Ubuntu 24.04 native ROS 2 Jazzy builds (`unitree_ros2#29`).

<!-- GUMA_OFFICIAL_ECOSYSTEM_BANNER:START -->
<div align="center">
  <a href="https://github.com/guma-robots/guma-unitree-devkit">
    <img src="https://www.lllrobots.com/assets/github-media/hero_banner_guma_unitree.png" alt="GUMA Unitree Toolkit — Real Unitree G1, H2-X, As2-W &amp; B2-Ex Open-Source Stack" width="100%">
  </a>
  <p>
    <strong>⭐ Upgrade to the All-in-One <a href="https://github.com/guma-robots/guma-unitree-devkit">GUMA Unitree Toolkit (<code>guma-unitree-devkit</code>)</a> — 8 Real-Robot Demo GIFs &amp; 1-Command CLI</strong><br>
    Unitree G1 Stage Choreography · G1-Boxing Battle · Autonomous Box Carrying · Quest 3 + SONIC Teleop · 9-Layer Semantic SLAM · As2-W / B2-Ex Oilfield Patrol
  </p>
  <p>
    <a href="https://github.com/guma-robots/guma-unitree-devkit"><strong>⭐ Star guma-unitree-devkit</strong></a> ·
    <a href="https://github.com/guma-robots"><strong>GitHub Org (guma-robots)</strong></a> ·
    <a href="https://www.lllrobots.com/en/opensource-hub.html?utm_source=github&utm_medium=readme_banner_v2&utm_campaign=unitree-sdk2-dds-doctor"><strong>Open-Source Hub</strong></a> ·
    <a href="https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_banner_v2&utm_campaign=unitree-sdk2-dds-doctor"><strong>Zero-Login 3D Sandbox</strong></a>
  </p>
  <sub>Production consoles for genuine Unitree whole robots: <strong>GUMA Robots Studio</strong> &amp; <strong>GUMA Motion Studio</strong></sub>
</div>
<!-- GUMA_OFFICIAL_ECOSYSTEM_BANNER:END -->

<!-- TOP_CONVERSION_FUNNEL_V110:START -->
## Quadruped Selection, SuperMimic H2-X, Experience Center & 3D Sandbox

- **Wave-13 Industrial Quadruped Buyer Guide (As2 vs. B2 vs. Go2)**: [Read the Unitree As2 vs. B2 vs. Go2 Industrial Quadruped Buyer Guide](https://www.lllrobots.com/en/insights/unitree-as2-vs-b2-vs-go2-industrial-quadruped-buyer-guide.html?utm_source=github&utm_medium=readme_top&utm_campaign=unitree-sdk2-dds-doctor) — torque, payload, IP rating, EDU SDK2 trim boundaries, and industrial inspection TCO across Unitree quadrupeds.

- **Wave-14 SuperMimic H2-X (25p9) & `mjlab` Deploy Guide**: [Read the Unitree H2-X SuperMimic & mjlab GenCoord Deploy Guide](https://www.lllrobots.com/en/insights/unitree-h2x-supermimic-mjlab-gencoord-deploy-guide.html?utm_source=github&utm_medium=readme_top&utm_campaign=unitree-sdk2-dds-doctor) — code-verified breakdown of `unitree_rl_mjlab@supermimic` (`9cbbefdbbd`), `State_SuperMimic.cpp` ONNX `metadata_props`, and YAML safety overrides.

- **Unitree Robotics Experience Center Shanghai (2026 Price & Lead-Time Sheet + Live Demos)**: [Visit the Unitree Robotics Experience Center Shanghai](https://www.lllrobots.com/en/shanghai-showroom.html?utm_source=github&utm_medium=readme_top&utm_campaign=unitree-sdk2-dds-doctor) — unlock the 2026 complete-robot reference price & lead-time sheet or book a 15-minute live video walkthrough of physical Go2, As2, B2, G1, and H2 hardware.

- **Zero-Login 25,645-Point Real-Robot 3D Virtual Sandbox**: [Launch GUMA Robots Studio 3D Sandbox](https://www.lllrobots.com/studio-demo/?lang=en&utm_source=github&utm_medium=readme_top&utm_campaign=unitree-sdk2-dds-doctor) — explore multi-robot LiDAR point-cloud scenes, navigation tracks, and 6 electronic safety fences directly in your browser without signup.
<!-- TOP_CONVERSION_FUNNEL_V110:END -->

## 1. Upstream SDK2 / DDS Pain Points & Fail-Closed Tools

| Tool / Config | Upstream Issue | What It Diagnoses or Generates | Path |
| --- | --- | --- | --- |
| **`sport_lease` & CycloneDDS Doctor** | [`unitree_sdk2_python#170`](https://github.com/unitreerobotics/unitree_sdk2_python/issues/170), [`#190`](https://github.com/unitreerobotics/unitree_sdk2_python/pull/190), [`#197`](https://github.com/unitreerobotics/unitree_sdk2_python/issues/197) | Audits CycloneDDS XML for missing/100s `LeaseDuration` & `auto` NICs, diagnoses `sport_lease`/FSM 802 silent no-ops, generates `500ms` XML, and provides `SafeChannelGuard` `.Close()` wrapper | [scripts/diagnose_sport_lease_and_dds.py](scripts/diagnose_sport_lease_and_dds.py) |
| **ROS 2 Jazzy `unitree_ros2` Validator** | [`unitree_ros2#29`](https://github.com/unitreerobotics/unitree_ros2/pull/29) | Fail-closed scanner verifying `unitree_go`/`unitree_hg`/`unitree_api`, C++17+, absence of hardcoded `/opt/ros/humble` paths, `RMW_IMPLEMENTATION=rmw_cyclonedds_cpp`, and `CYCLONEDDS_URI` | [scripts/audit_unitree_ros2_jazzy_cmake.py](scripts/audit_unitree_ros2_jazzy_cmake.py) |
| **Zero-Dependency Unit Test Suite** | Offline CI verification | **10/10 unit tests PASS** covering `500ms` XML PASS, `100s`/missing lease rejection, `sport_lease` silent no-op rejection, `SafeChannelGuard` exception cleanup, and Jazzy CMake/RMW gates | [scripts/test_sdk2_dds_doctor.py](scripts/test_sdk2_dds_doctor.py) |
| **Pinned `500ms` CycloneDDS XML** | [`unitree_sdk2_python#190`](https://github.com/unitreerobotics/unitree_sdk2_python/pull/190) | Drop-in XML template shortening discovery lease from `100s` to `500ms` so robots purge vanished readers immediately | [configs/cyclonedds_500ms_lease.xml](configs/cyclonedds_500ms_lease.xml) |
| **Field Troubleshooting Checklist** | Go2 EDU / B2 / As2 / G1 EDU bring-up | Editable `PENDING` bench sign-off table covering wired Ethernet, EDU SDK2 tier, gantry, and E-stop gates | [docs/g1_go2_dds_troubleshooting_checklist.md](docs/g1_go2_dds_troubleshooting_checklist.md) |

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

## 3. Companion Unitree Open-Source Repositories (9-Repo Cluster)

- **Awesome Unitree Master Index (19 Official Repos + 40 EN Guides + GitHub Pages)**: [awesome-unitree-sdk2-ros2](https://github.com/zbrteamo/awesome-unitree-sdk2-ros2) · [GitHub Pages](https://zbrteamo.github.io/awesome-unitree-sdk2-ros2/)

- **Unitree Isaac Lab 3.0 & SuperMimic H2-X Sim-to-Real Migrator (`v1.2.1`, 33/33 Tests)**: [unitree-isaaclab3-sim2real-migrator](https://github.com/zbrteamo/unitree-isaaclab3-sim2real-migrator)

- **Unitree URDF vs. MJCF Drift Auditor (`10/10` Tests)**: [unitree-urdf-mjcf-drift-auditor](https://github.com/zbrteamo/unitree-urdf-mjcf-drift-auditor)

- **Unitree XR Teleop & `unitree_lerobot` Dataset Auditor (`v1.1.0`, `10/10` Tests)**: [unitree-xr-teleop-dataset-auditor](https://github.com/zbrteamo/unitree-xr-teleop-dataset-auditor)

- **Unitree Go2 EDU ROS 2 Starter & G1 EDU Quickstart**: [unitree-go2-edu-ros2-starter](https://github.com/zbrteamo/unitree-go2-edu-ros2-starter) · [unitree-g1-ros2-isaaclab-quickstart](https://github.com/zbrteamo/unitree-g1-ros2-isaaclab-quickstart)

- **Unitree R1-7a Hand-Eye Calibration (`v1.1.0`) & Multi-Model Onboarding Notes**: [unitree-r1-7a-hand-eye-calibration](https://github.com/zbrteamo/unitree-r1-7a-hand-eye-calibration) · [unitree-dev-onboarding-notes](https://github.com/zbrteamo/unitree-dev-onboarding-notes)

## 4. Honest Engineering Boundaries

- **Read-Only Offline Diagnostics vs. Live Robot Bring-Up**: These scripts never write actuator commands (`rt/lowcmd`) and verify configuration/workspace hygiene offline. Real-robot bring-up remains `PENDING` until executed on site with a wired Ethernet link, overhead gantry (for humanoids), and hardware emergency stop.

- **EDU Trim & Platform Scope**: Consumer Unitree G1 AIR and Go2 AIR/PRO lack full low-level SDK2 access. Unitree Go2 / Go2-W factory WebRTC stacks are strictly excluded from remote SSH fleet automation; Unitree H2 / H2-X (25p9) targets full-size bipedal research and static display rather than commercial dancing. **GUMA Robots Studio** targets standardized Unitree G1 EDU fleets; **GUMA Motion Studio** provides a 7-mode performance console backed by a simulation-screened `140,966`-clip SONIC 1.1 motion pool; **GUMA Embodied Brain** supports scoped custom R&D/PoC integration.

## 5. Releases, Engineering Guides & 1-on-1 Onboarding

- **Download Verified `v1.1.0` Release Assets (`500ms` XML, 10/10 Unit-Test Output & Checklist)**: <https://github.com/zbrteamo/unitree-sdk2-dds-doctor/releases/tag/v1.1.0>

- **Full Wave-5 Engineering Guide (`sport_lease`, CycloneDDS 500ms & ROS 2 Jazzy)**: <https://www.lllrobots.com/en/insights/unitree-sdk2-sport-lease-cyclonedds-ros2-jazzy-troubleshooting.html?utm_source=github&utm_medium=referral&utm_campaign=unitree-sdk2-dds-doctor>

- **Watch GUMA Robots Studio & GUMA Motion Studio 1080P Demos**: [GUMA Robots Studio](https://www.lllrobots.com/en/studio.html?utm_source=github&utm_medium=readme&utm_campaign=unitree-sdk2-dds-doctor) · [GUMA Motion Studio](https://www.lllrobots.com/en/motion-studio.html?utm_source=github&utm_medium=readme&utm_campaign=unitree-sdk2-dds-doctor)

- **Get an itemized Unitree complete-robot quote + 1-on-1 engineering onboarding**: <https://www.lllrobots.com/en/contact.html?source=go2-edu&utm_source=github&utm_medium=release_v1_1_0&utm_campaign=unitree-sdk2-dds-doctor#rfq-form>

- **WhatsApp Business (Direct Engineering Desk)**: [+86 199 0379 9558](https://wa.me/8619903799558?text=Hi%20GUMA%20Robotics%2C%20I%20found%20unitree-sdk2-dds-doctor%20on%20GitHub%20and%20would%20like%20a%202026%20quote%20and%20lead%20time%20for%20Unitree%20EDU%20robots.)

## 6. License

All scripts, tests, and XML configs are licensed under the **MIT License** ([`LICENSE`](LICENSE)). Written documentation (`README.md` and `docs/`) is licensed under **CC BY 4.0** ([`LICENSE-DOCS.md`](LICENSE-DOCS.md)). Contains zero credentials, internal hosts, or customer data.
