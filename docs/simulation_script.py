"""
TankSCADA - Simulation Engine
Clock tag valueChanged event script (executed once per second).

Project author : Mohamed Saad (https://github.com/RTR999)
Repository     : https://github.com/RTR999/IGNITION_SCADA_Pump

This file is a readable copy of the script embedded in the "Clock" tag
(see tags/TankSCADA_Tags.json). Paste it into the Clock tag's
"Value Changed" event script if you create the tags manually.

The script reads the process tags, advances the level / thermal model
by dt = SimSpeedFactor seconds, applies the fan hysteresis logic, and
writes results back with system.tag.writeBlocking(). The Clock tag
itself is read-only and is never written to.
"""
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
