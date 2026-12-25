# Copyright & Authorship Statement

<div align="center">

## TankSCADA — Ignition Pump & Thermal Process Simulation

</div>

| | |
|---|---|
| **Project** | TankSCADA — automated Ignition SCADA thermal & fluid-level simulation |
| **Author & Creator** | **Mohamed Saad** |
| **GitHub account** | [@RTR999](https://github.com/RTR999) (https://github.com/RTR999) |
| **Contact** | moamedsaad2004@gmail.com |
| **Official repository** | https://github.com/RTR999/IGNITION_SCADA_Pump |
| **Year of creation** | 2026 |
| **Platform** | Inductive Automation Ignition 8.x (Perspective module) |

---

## Authorship Declaration

I, **Mohamed Saad** (GitHub: **@RTR999**), am the **sole author and creator** of this
project, including:

- the **Ignition Perspective HMI screen** (`TankView`) — tank-level, pump-temperature and
  tank-fluid-temperature gauges, pump/fan status indicators, setpoint entry fields,
  simulation-speed control and the alarm status table;
- the **tag architecture** of the `TankSCADA` folder (process, setpoint, runtime and
  clock tags);
- the **simulation engine** — the one-second Clock-tag `valueChanged` script implementing
  the tank filling model, the pump/tank thermal models, and the fan hysteresis
  cooling control;
- the **project documentation** (engineering report, README, diagrams and this statement).

**Official project description:**

> *An automated Ignition SCADA thermal & fluid-level simulation featuring hysteresis
> cooling control, real-time alarms, and live trend charts.*

Any copy of this work found outside the official repository listed above is unofficial.

---

## Copyright

**© 2026 Mohamed Saad. All rights reserved.**

1. **Personal and educational use** — you may download, copy, run and modify this project
   for personal study, training and non-commercial educational purposes, provided this
   authorship statement is kept intact.
2. **Redistribution** — you may redistribute unmodified copies of the project zip with
   attribution to Mohamed Saad and a link to the official repository.
3. **Restrictions** — you may **not** sell this project, use it commercially, or present
   yourself as its author or co-author without the explicit written permission of the author.
4. **Warranty** — this project is provided **"as is"**, without warranty of any kind.
   It is a simulation for learning and visualization only: it is **not a safety-rated
   control system** and must not be used to control real equipment without engineering review.

---

## Third-Party Notices

- **Ignition®** is a registered trademark of **Inductive Automation**. This project was
  built with the Ignition software platform and requires it in order to run; no Ignition
  software is included in or distributed by this repository. This project is an independent,
  educational work and is not affiliated with, sponsored by, or endorsed by Inductive Automation.
- Scripting within Ignition uses Jython (Python 2.7-compatible syntax) as provided by the platform.

---

*Statement created: 2026 — by the author, Mohamed Saad (@RTR999).*
