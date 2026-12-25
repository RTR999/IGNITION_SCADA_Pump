<div align="center">

# TankSCADA — Ignition Pump & Thermal Process Simulation

**An automated Ignition SCADA thermal & fluid-level simulation featuring hysteresis cooling control, real-time alarms, and live trend charts.**

![Platform](https://img.shields.io/badge/Platform-Ignition_8.1%2B_8.3-tested-2C3E50)
![Module](https://img.shields.io/badge/Module-Perspective-168BFF)
![Scripting](https://img.shields.io/badge/Scripting-Python_(Jython)-3776AB?logo=python&logoColor=white)
![Author](https://img.shields.io/badge/Author-Mohamed_Saad-27AE60)
![License](https://img.shields.io/badge/License-All_Rights_Reserved-E74C3C)

<a href="https://github.com/RTR999/IGNITION_SCADA_Pump/archive/refs/heads/main.zip">
  <img alt="Download project zip" src="https://img.shields.io/badge/Download-Ignition_Project_ZIP-168BFF?style=for-the-badge&logo=github&logoColor=white" />
</a>

**[⬇ Download Project ZIP](https://github.com/RTR999/IGNITION_SCADA_Pump/archive/refs/heads/main.zip)**
· **[Browse repository files](https://github.com/RTR999/IGNITION_SCADA_Pump)**

<br/>

### What you will see at runtime — the TankView screen

![Runtime simulation preview — the TankView HMI screen in Ignition: tank level and temperature gauges, PUMP / FAN status boxes, fan ON/OFF setpoint fields, simulation speed control and the live alarm bar](https://z-cdn-media.chatglm.cn/files/4a79210c-aadd-4f6d-941e-91c147860686.png?auth_key=1898218549-fb2c5e38d0584460b6612446f2c79267-0-6d79169655b7c7c73dde6d1893658ca4)

*The **TankView** screen (page `/tank`) as shown in the Ignition Designer: three live gauges — **Tank Level (%)**, **Pump Temperature (°C)** and **Tank Fluid Temperature (°C)** — the blue **PUMP** and gray **FAN** status boxes, the pump start/stop toggle, the **Fan ON above (°C)** / **Fan OFF below (°C)** setpoint fields, the **Simulation speed (×)** control, live tag values in the Tag Browser, and the **alarm bar** ("1 ACTIVE") at the bottom.*

</div>

---

## Table of Contents

1. [Overview](#1-overview)
2. [How the System Works](#2-how-the-system-works)
3. [Process Architecture](#3-process-architecture)
4. [Simulation Model & Parameters](#4-simulation-model--parameters)
5. [The HMI Screen (TankView)](#5-the-hmi-screen-tankview)
6. [Import & Installation in Ignition (Step by Step)](#6-import--installation-in-ignition-step-by-step)
7. [First-Run Test Procedure](#7-first-run-test-procedure)
8. [Alarms & Trend Charts](#8-alarms--trend-charts)
9. [Repository Structure](#9-repository-structure)
10. [Documentation](#10-documentation)
11. [Author & Copyright](#11-author--copyright)

---

## 1. Overview

This project is a **self-contained educational SCADA application** built with
[Inductive Automation Ignition](https://inductiveautomation.com/) (Perspective module).
It simulates a realistic industrial process — a **tank being filled by a pump**, with
**motor and fluid thermal behaviour**, and a **cooling fan governed by hysteresis control** —
entirely in software, so no PLC or field hardware is required.

Automatic process sequence:

| Phase | Behaviour |
|---|---|
| **Filling** | The pump runs and the tank level rises by a net **0.75 %/s** (1.10 %/s fill − 0.35 %/s demand). |
| **Full / latch** | At **100 %** the level is latched, the pump is switched off, and the level is intentionally held at 100 %. |
| **Cooling** | Pump and tank temperatures decay toward ambient through heat-loss terms. |
| **Fan control** | When either temperature reaches `FanOnSetpoint`, the fan starts; it stops once both temperatures cool to the off-threshold (hysteresis, no chattering). |

> The model is for **learning and visualization**. It is not a safety-rated control system
> and must not be used to control real equipment without engineering review.

## 2. How the System Works

The whole simulation is driven by one mechanism:

1. A **`Clock` tag** in the `[default]` tag provider is an *expression* tag using
   `now(1000)` — it updates **once per second**.
2. The Clock tag carries a **`valueChanged` event script** (the simulation engine, see
   [`docs/simulation_script.py`](docs/simulation_script.py)). Every clock tick it:
   - reads all 11 process/config tags with `system.tag.readBlocking()`;
   - advances the level and thermal model by `dt = SimSpeedFactor` simulated seconds;
   - applies the **fan hysteresis** logic;
   - writes the 7 resulting process tags back with `system.tag.writeBlocking()`.
3. The **Perspective view** (`TankView`) is bound to these tags with live tag bindings,
   so gauges, status boxes and the alarm table update in real time.

Design rules enforced in the script:

- `initialChange` is ignored, so the engine only reacts to real clock ticks.
- The **Clock tag is never written to** — the write list contains process tags only.
- Once the tank is full, the pump **stays off** (no automatic restart) and the level is held at 100 %.
- All numeric inputs are guarded against `None` with safe defaults.

## 3. Process Architecture

![Process & control architecture](docs/assets/process-diagram.svg)

## 4. Simulation Model & Parameters

All rates are per simulated second (`dt = SimSpeedFactor`).

### Level model

```text
levelDelta = -demandRate (+ fillRate if pump running)
fillRate    = 1.10 %/s
demandRate  = 0.35 %/s
net fill    = 0.75 %/s  →  tank reaches 100 % in ≈ 133 s of pumping
```

### Pump thermal model

```text
ΔPumpTemp = pumpHeatRate·(if running) − pumpAmbientLoss·(PumpTemp − Ambient)
            − pumpFanCooling·(if fan on)
pumpHeatRate    = 0.45 °C/s
pumpAmbientLoss = 0.01 × (T − T_ambient)
pumpFanCooling  = 0.90 °C/s
floor: PumpTemp ≥ AmbientTemp
```

### Tank thermal model

```text
ΔTankTemp = tankPumpTransfer·(PumpTemp − TankTemp)·(if running)
            − tankAmbientLoss·(TankTemp − Ambient) − tankFanCooling·(if fan on)
tankPumpTransfer = 0.06
tankAmbientLoss  = 0.01 × (T − T_ambient)
tankFanCooling   = 0.35 °C/s
floor: TankTemp ≥ AmbientTemp
```

### Fan hysteresis controller

| Event | Condition |
|---|---|
| **Fan ON** | `not fanOn` **and** (`PumpTemp ≥ FanOnSetpoint` **or** `TankTemp ≥ FanOnSetpoint`) |
| **Fan OFF** | `fanOn` **and** both temperatures ≤ `max(FanOffSetpoint, AmbientTemp) + 0.2 °C` |

The two thresholds create a **deadband**, so the fan does not chatter around a single
setpoint. `max(FanOffSetpoint, AmbientTemp)` prevents an unreachable off-condition when
the off setpoint is set below ambient.

### Illustrative pump-temperature rise (fan off, 25 °C ambient, speed ×1)

| Simulated time | Pump temperature (approx.) |
|---:|---:|
| 0 s | 25.0 °C |
| 30 s | 36.7 °C |
| 60 s | 45.3 °C |
| 90 s | 51.6 °C |
| 120 s | 56.3 °C |
| 180 s | 62.7 °C |
| 300 s | 67.9 °C |

> **Important tuning note:** with the current coefficients the pump temperature approaches
> about **70 °C** if the pump stays on. A `FanOnSetpoint` of 90 °C can therefore **never** be
> reached. To demonstrate automatic fan operation, either set `FanOnSetpoint` below the
> reachable temperature (for example **60 °C**, the default in `tags/TankSCADA_Tags.json`)
> or increase `pumpHeatRate` / reduce the loss coefficients.

## 5. The HMI Screen (TankView)

The Perspective view `TankView` (available at page **`/tank`**) contains:

| Component | Type | Binding |
|---|---|---|
| Tank Level gauge | `ia.chart.gauge` | `[default]TankSCADA/TankLevel` |
| Pump Temperature gauge | `ia.chart.gauge` | `[default]TankSCADA/PumpTemp` |
| Tank Fluid Temperature gauge | `ia.chart.gauge` | `[default]TankSCADA/TankTemp` |
| PUMP status box | label, color expression | `PumpStatus` (blue = running, gray = stopped) |
| FAN status box | label, color expression | `FanStatus` (blue = running, gray = stopped) |
| Pump Start / Stop toggle | `ia.input.toggle-switch` | *static (not yet bound)* |
| Fan ON / Fan OFF fields | `ia.input.numeric-entry-field` | *static (not yet bound)* |
| Simulation speed field | `ia.input.numeric-entry-field` | `[default]TankSCADA/SimSpeedFactor` |
| Pump runtime (s) | label | *static (not yet bound)* |
| Alarm Status Table | `ia.display.alarmstatustable` | gateway alarm source |

> **Tip:** the pump toggle, the two fan-setpoint fields and the runtime label are currently
> standalone controls. To make them live, bind them (bidirectional) to
> `PumpStatus`, `FanOnSetpoint`, `FanOffSetpoint` and `PumpRuntimeSec` respectively
> (right-click the property → *Create Binding* → *Tag*, and for input components select
> write-back on change).

A full screenshot of this screen as it appears in the Ignition Designer is shown at the top of this page.

## 6. Import & Installation in Ignition (Step by Step)

The project is a standard **Ignition project export**: `project.json` at the root plus the
resource folders (`ignition/`, `com.inductiveautomation.perspective/`), importable directly
via the Designer — no unzipping or renaming needed when you use the properly structured zip.

### Requirements

- Ignition Gateway **8.1 or 8.3** with the **Perspective** module (developed on 8.3.10).
- Ignition **Designer** (free with the standard gateway license / trial).

### Step 1 — Download the project zip

Click the **Download Project ZIP** button at the top of this page (direct link:
[archive/refs/heads/main.zip](https://github.com/RTR999/IGNITION_SCADA_Pump/archive/refs/heads/main.zip)).
GitHub packages the whole repository, wrapping the files inside one folder named
`IGNITION_SCADA_Pump-main/`.

**Prepare the zip for Ignition (30 seconds):** Ignition expects `project.json` at the
*root* of the zip, so after unzipping, go **inside** the `IGNITION_SCADA_Pump-main`
folder and re-zip its *contents* (not the folder itself) — i.e. `project.json`,
`ignition/` and `com.inductiveautomation.perspective/` must sit at the zip root.

- **Windows:** select those items → right-click → *Send to → Compressed (zipped) folder*.
- **macOS / Linux:** `cd IGNITION_SCADA_Pump-main && zip -r ../TankSCADA_IGNITION.zip project.json ignition com.inductiveautomation.perspective`

Name the result `MohamedSaad_TANKSCADA_IGNITION.zip` if you like — the file name does not
matter to Ignition. Keep the zip as-is afterwards; Ignition imports the `.zip` directly.

### Step 2 — Create an empty target project in the Designer

1. Open your Gateway homepage (`http://localhost:8088` by default) and launch the **Designer**.
2. On the project-selection screen choose **Create new project** (any name, e.g. `TankSCADA`),
   leave the defaults, and open it. *(The Designer's `File > Import` merges resources into the
   project that is currently open, so an empty target project is the cleanest way.)*

### Step 3 — Import the zip

1. In the Designer menu select **File → Import**.
2. In the dialog, browse to `MohamedSaad_TANKSCADA_IGNITION.zip` and click **Open**.
3. All resources are selected by default (Perspective view `TankView`, page config
   `/tank`, session properties, project lifecycle scripts). Leave them selected and click **Import**.
4. If any conflicts appear, choose **Overwrite All** (in a fresh project there are none).
5. **Save** the project (`Ctrl + S`) — the first save publishes it to the Gateway.

### Step 4 — Install the tags (required!)

The project's bindings point at the folder `[default]TankSCADA/...` in the default tag
provider. This repository ships **ready-made tag installers** — pick one of these options:

**Option A (recommended — one step, everything included): Script Console**

1. Open [`tags/create_tags.py`](tags/create_tags.py) and copy its entire content.
2. In the Designer, open **Tools → Script Console**, paste the content and press **Execute**.
3. The console confirms success — the folder `TankSCADA` is created with all 12 tags,
   and the full simulation script is attached to the `Clock` tag's `valueChanged` event.

**Option B (file import): Tag Browser**

1. Download [`tags/TankSCADA_Tags.json`](tags/TankSCADA_Tags.json).
2. In the **Tag Browser**, right-click the root of the **default** provider (or select no folder — you will be asked to import at the root) and choose **Import Tags → Direct** (on Ignition < 8.1.15 simply **Import Tags**).
3. Select the `.json` file, set the **Collision Policy** to **Overwrite**, click **Open**.
4. The file import creates the tags but **not** the script: open the `Clock` tag →
   **Scripting → Value Changed** and paste the script from
   [`docs/simulation_script.py`](docs/simulation_script.py), then OK and save.

**Option C:** if you have the original companion tag export, import it instead — it contains
the same tag set.

| Tag | Type | Value source | Initial value | Notes |
|---|---|---|---:|---|
| `PumpStatus` | BOOL | memory | `true` | latched to `false` at 100 % level |
| `PumpTemp` | FLOAT | memory | `25.0 °C` | history enabled |
| `TankTemp` | FLOAT | memory | `25.0 °C` | history enabled |
| `TankLevel` | FLOAT | memory | `0.0 %` | history enabled |
| `FanStatus` | BOOL | memory | `false` | history enabled |
| `FanOnSetpoint` | FLOAT | memory | `60.0 °C` | reachable demo setpoint |
| `FanOffSetpoint` | FLOAT | memory | `30.0 °C` | hysteresis off threshold |
| `AmbientTemp` | FLOAT | memory | `25.0 °C` | heat-loss reference |
| `SimSpeedFactor` | FLOAT | memory | `1.0` | dt multiplier per tick |
| `PumpRuntimeSec` | FLOAT | memory | `0.0` | cumulative runtime |
| `FanRuntimeSec` | FLOAT | memory | `0.0` | cumulative runtime |
| `Clock` | DateTime | expression `now(1000)` | — | **simulation heartbeat — carries the `valueChanged` script (installed automatically by Option A), never write to it** |

The `Clock` tag ships **with the full simulation script already attached** when installed
through Option A. If you create the tags manually instead, copy the script from
[`docs/simulation_script.py`](docs/simulation_script.py) into the Clock tag's
*Value Changed* event.

### Step 5 — Open the running screen

1. Save and publish the project.
2. Browse to **`http://<your-gateway-host>:8088/tank`**
   (e.g. `http://localhost:8088/tank`). If you have several Perspective projects, pick this
   project from the chooser first, then open the `/tank` page.
3. The gauges will start following the tags immediately.

## 7. First-Run Test Procedure

Recommended settings for a quick, visible verification (from the project report):

1. Set **`SimSpeedFactor = 10`** — each 1-second tick now advances the model by 10 simulated seconds.
2. Confirm **`PumpStatus = true`** and **`TankLevel < 100`**.
3. Watch on the `/tank` page:
   - `TankLevel` rises by ≈ 7.5 % per real second (0.75 %/s × 10);
   - `PumpTemp` climbs toward the mid-50s/60s °C;
   - at **100 %** the level latches, **PUMP** turns gray and stays off;
   - when a temperature reaches `FanOnSetpoint` (60 °C), **FAN** turns blue and the
     temperatures fall; below `FanOffSetpoint + 0.2 °C` the fan stops (hysteresis);
   - `PumpRuntimeSec` / `FanRuntimeSec` accumulate while the corresponding device runs.
4. After testing, return `SimSpeedFactor` to `1` to observe the real-time behaviour.

Always test with `SimSpeedFactor = 1` before increasing the simulation speed.

## 8. Alarms & Trend Charts

**Alarms.** The view includes an `Alarm Status Table`. To populate it with live alarms:

1. In the Tag Browser double-click `TankSCADA/PumpTemp` → **Alarms** tab.
2. Add a *Level* alarm, e.g. **name** `PumpTempHigh`, **mode** *Above*, **setpoint** `65`,
   priority *Medium*.
3. Repeat for `TankTemp` (e.g. *Above* `55`) and `TankLevel` (*Above* `98`) if desired.
4. Save — active alarms appear in the table on the `/tank` page in real time.

**Live trend charts.** The process tags are created with **tag history enabled**. To chart them:

1. Ensure the **Tag Historian** module is active on your gateway.
2. Drag `PumpTemp`, `TankTemp` and `TankLevel` from the Tag Browser onto a new Perspective
   view and drop them into a **Power Chart** component.
3. Run the simulation — the trends draw live, and history is stored for later review.

## 9. Repository Structure

```text
IGNITION_SCADA_Pump/
├── project.json                                          ← Ignition project export root
├── ignition/                                             ← project lifecycle scripts
│   ├── startup/      onStartup.py + resource.json
│   ├── shutdown/     onShutdown.py + resource.json
│   └── update/       onUpdate.py + resource.json
├── com.inductiveautomation.perspective/
│   ├── session-props/                                    ← session properties (locale, timezone)
│   ├── page-config/                                      ← maps page /tank → TankView
│   └── views/TankView/view.json                          ← the HMI screen
├── tags/
│   ├── create_tags.py                                    ← one-step installer for the Script Console
│   └── TankSCADA_Tags.json                               ← tag import file for the Tag Browser
├── docs/
│   ├── simulation_script.py                              ← readable copy of the Clock tag script
│   └── assets/process-diagram.svg                        ← architecture diagram
├── README.md
└── COPYRIGHT.md                                          ← authorship & copyright statement
```

The **Download Project ZIP** button at the top of this page packages everything above in
one click (GitHub source archive).

## 10. Documentation

The full engineering write-up for this project (abstract, introduction, method,
simulation-script walkthrough with all three code parts, thermal-rise tables, charts and
references) is available in the author's report:
**"Mohamed Saad Ignition Report"** — *TankSCADA · Thermal & Fluid-Level Process Simulation*.

References used by the project:

1. Inductive Automation — *Ignition User Manual: Tag Event Scripts* — docs.inductiveautomation.com/docs/8.1/platform/tags/tag-event-scripts
2. Inductive Automation — *Ignition User Manual: Reading and Writing to Tags* — docs.inductiveautomation.com/docs/8.1/platform/scripting/scripting-examples/reading-and-writing-to-tags
3. Inductive Automation — *Ignition User Manual: `now()` Expression Function* — docs.inductiveautomation.com/docs/8.1/appendix/expression-functions/date-and-time/now

## 11. Author & Copyright

| | |
|---|---|
| **Author & Creator** | **Mohamed Saad** |
| **GitHub** | [@RTR999](https://github.com/RTR999) |
| **Repository** | [RTR999/IGNITION_SCADA_Pump](https://github.com/RTR999/IGNITION_SCADA_Pump) |
| **Year** | 2026 |
| **Rights** | © 2026 Mohamed Saad — all rights reserved, see [COPYRIGHT.md](COPYRIGHT.md) |

> **Disclaimer:** this is a simulation for learning and visualization only. It is not a
> safety-rated control system and must not be used to control real equipment without
> engineering review. Ignition® is a trademark of Inductive Automation; this project is an
> independent, educational work and is not affiliated with or endorsed by Inductive Automation.
