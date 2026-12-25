# TankSCADA - one-step tag installer for Ignition
# Author: Mohamed Saad (https://github.com/RTR999)
# Repo: https://github.com/RTR999/IGNITION_SCADA_Pump
#
# HOW TO USE: open the Ignition Designer, go to Tools -> Script Console,
# paste this entire file into the console and press Execute.
#
# It creates the folder [default]TankSCADA/ with all 11 memory/expression
# tags and attaches the full simulation script to the Clock tag's
# "valueChanged" event. Collision policy = overwrite.

SIM_SCRIPT = r"""
if initialChange:
    return

base = "[default]TankSCADA/"

paths = [
    base + "PumpStatus",
    base + "PumpTemp",
    base + "TankTemp",
    base + "TankLevel",
    base + "FanStatus",
    base + "FanOnSetpoint",
    base + "FanOffSetpoint",
    base + "AmbientTemp",
    base + "SimSpeedFactor",
    base + "PumpRuntimeSec",
    base + "FanRuntimeSec"
]

values = system.tag.readBlocking(paths)

pumpOn      = values[0].value
pumpTemp    = values[1].value
tankTemp    = values[2].value
tankLevel   = values[3].value
fanOn       = values[4].value
fanOnSP     = values[5].value
fanOffSP    = values[6].value
ambient     = values[7].value
speed       = values[8].value
pumpRuntime = values[9].value
fanRuntime  = values[10].value

if ambient is None:
    ambient = 25.0
if pumpOn is None:
    pumpOn = False
if fanOn is None:
    fanOn = False
if pumpTemp is None:
    pumpTemp = ambient
if tankTemp is None:
    tankTemp = ambient
if tankLevel is None:
    tankLevel = 0.0
if fanOnSP is None:
    fanOnSP = 90.0
if fanOffSP is None:
    fanOffSP = 30.0
if speed is None or speed <= 0:
    speed = 1.0
if pumpRuntime is None:
    pumpRuntime = 0.0
if fanRuntime is None:
    fanRuntime = 0.0

dt = float(speed)

# Tank level: hold at 100% and stop the pump
fillRate = 1.1
demandRate = 0.35

if tankLevel >= 100.0:
    newTankLevel = 100.0
    newPumpOn = False
else:
    levelDelta = -demandRate
    if pumpOn:
        levelDelta += fillRate

    newTankLevel = tankLevel + levelDelta * dt

    if newTankLevel >= 100.0:
        newTankLevel = 100.0
        newPumpOn = False
    else:
        newPumpOn = pumpOn

    if newTankLevel < 0.0:
        newTankLevel = 0.0

# Pump temperature model; a stopped pump cools down
pumpHeatRate = 0.45
pumpAmbientLoss = 0.01
pumpFanCooling = 0.9

pumpDelta = 0.0
if newPumpOn:
    pumpDelta += pumpHeatRate

pumpDelta -= pumpAmbientLoss * (pumpTemp - ambient)

if fanOn:
    pumpDelta -= pumpFanCooling

newPumpTemp = pumpTemp + pumpDelta * dt
if newPumpTemp < ambient:
    newPumpTemp = ambient

# Tank temperature model
tankPumpTransfer = 0.06
tankAmbientLoss = 0.01
tankFanCooling = 0.35

tankDelta = 0.0
if newPumpOn:
    tankDelta += tankPumpTransfer * (pumpTemp - tankTemp)

tankDelta -= tankAmbientLoss * (tankTemp - ambient)

if fanOn:
    tankDelta -= tankFanCooling

newTankTemp = tankTemp + tankDelta * dt
if newTankTemp < ambient:
    newTankTemp = ambient

# Fan hysteresis: turn on at the high limit and off after cooling
newFanOn = fanOn

if not fanOn and (
    newPumpTemp >= fanOnSP or
    newTankTemp >= fanOnSP
):
    newFanOn = True

offThreshold = max(float(fanOffSP), float(ambient))

if fanOn and (
    newPumpTemp <= offThreshold + 0.2 and
    newTankTemp <= offThreshold + 0.2
):
    newFanOn = False

newPumpRuntime = pumpRuntime + (dt if newPumpOn else 0.0)
newFanRuntime = fanRuntime + (dt if newFanOn else 0.0)

# Write process tags only; do not write to Clock
system.tag.writeBlocking(
    [
        base + "PumpTemp",
        base + "TankTemp",
        base + "FanStatus",
        base + "PumpStatus",
        base + "TankLevel",
        base + "PumpRuntimeSec",
        base + "FanRuntimeSec"
    ],
    [
        newPumpTemp,
        newTankTemp,
        newFanOn,
        newPumpOn,
        newTankLevel,
        newPumpRuntime,
        newFanRuntime
    ]
)
"""

cfg = [
    {
        "name": "TankSCADA",
        "tagType": "Folder",
        "children": [
            {"name": "PumpStatus", "tagType": "BOOLEAN", "valueSource": "memory", "value": True,
             "documentation": "Pump running feedback. The simulation latches it to False when the tank reaches 100%."},
            {"name": "PumpTemp", "tagType": "FLOAT", "valueSource": "memory", "value": 25.0, "engUnit": "°C",
             "historyEnabled": True,
             "documentation": "Pump body temperature. Heated by the motor while running; cooled by ambient loss and the fan."},
            {"name": "TankTemp", "tagType": "FLOAT", "valueSource": "memory", "value": 25.0, "engUnit": "°C",
             "historyEnabled": True,
             "documentation": "Tank fluid temperature. Receives heat from the pump; cooled by ambient loss and the fan."},
            {"name": "TankLevel", "tagType": "FLOAT", "valueSource": "memory", "value": 0.0, "engUnit": "%",
             "historyEnabled": True,
             "documentation": "Tank level (%). Net fill 0.75 %/s while pumping; latched at 100% once full."},
            {"name": "FanStatus", "tagType": "BOOLEAN", "valueSource": "memory", "value": False,
             "historyEnabled": True,
             "documentation": "Cooling fan running feedback (hysteresis control)."},
            {"name": "FanOnSetpoint", "tagType": "FLOAT", "valueSource": "memory", "value": 60.0,
             "documentation": "Fan ON threshold. Set below the reachable pump temperature (~70 degC at 25 degC ambient)."},
            {"name": "FanOffSetpoint", "tagType": "FLOAT", "valueSource": "memory", "value": 30.0,
             "documentation": "Fan OFF threshold. Fan stops when both temperatures cool to max(this, ambient) + 0.2."},
            {"name": "AmbientTemp", "tagType": "FLOAT", "valueSource": "memory", "value": 25.0,
             "documentation": "Ambient temperature used by the heat-loss terms."},
            {"name": "SimSpeedFactor", "tagType": "FLOAT", "valueSource": "memory", "value": 1.0,
             "documentation": "Simulation speed multiplier. Each tick advances the model by this many seconds. Set to 10 for fast tests."},
            {"name": "PumpRuntimeSec", "tagType": "FLOAT", "valueSource": "memory", "value": 0.0,
             "documentation": "Cumulative pump runtime (simulated seconds)."},
            {"name": "FanRuntimeSec", "tagType": "FLOAT", "valueSource": "memory", "value": 0.0,
             "documentation": "Cumulative fan runtime (simulated seconds)."},
            {"name": "Clock", "tagType": "DateTime", "valueSource": "expression", "expression": "now(1000)",
             "documentation": "One-second heartbeat that drives the simulation. Read-only: never write to this tag.",
             "eventScripts": [{"event": "valueChanged", "script": SIM_SCRIPT.strip()}]}
        ]
    }
]

created = system.tag.configure("[default]", cfg, "o")
print "TankSCADA tags created successfully:", created
