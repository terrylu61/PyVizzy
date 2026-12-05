# PyVizzy v0.1 feature coverage.
#
# A single program that touches every feature of the supported Python subset,
# so a one-line compile is a smoke test for the whole compiler:
#
#     python -m pyvizzy compile examples/feature_coverage.py \
#         -o examples/generated/feature_coverage.xml
#
# This file is meant to be *compiled*, not run in ordinary Python: the game
# intrinsics raise RuntimeError outside the compiler. tests/test_feature_coverage.py
# asserts the generated XML contains one block for every feature below.

import numpy as np
from pyvizzy import (
    ActivationGroup,
    ActivateStage,
    Altitude,
    FlightStart,
    Input,
    Orbit,
    Part,
    Performance,
    Planet,
    Set,
    Time,
    display,
    event,
    log,
    telemetry,
    telemetry_start,
    vec,
    wait,
    wait_until,
)

# Module-level declarations. Only number, string, boolean, and empty-list
# literals are allowed here.
counter = 0
ratio = 0.5
craft_name = "Tar"
airborne = False
samples = []


# Custom instructions are plain Python functions.
def add(left, right):
    return left + right


def scale(value, factor):
    return value * factor


def bump():
    # "global" writes the shared module variable instead of a private local.
    global counter
    counter = add(counter, 1)


def report(value):
    log(value)


@FlightStart
def main():
    # --- Control instructions ------------------------------------------------
    Set.Target("Drone Ship")
    Set.Target(craft_name)
    Set.TargetHeading("heading", 90)
    Set.TargetHeading("pitch", 60)
    Set.Input("throttle", 1)
    Set.Input("pitch", 0.25)
    Set.ActivateGroup(7, True)
    Set.ActivateGroup(8, False)
    ActivateStage()
    Set.TimeMode("Normal")
    Set.NavSphere("Prograde")
    Set.NavVector(vec(0, 1, 0))

    # --- Arithmetic, comparisons, booleans -----------------------------------
    total = add(2, 3) * 4 / 2 - 1 + 10 % 3
    power = 2 ** 8
    negative = -(total)
    best = max(total, power)
    growth = np.exp(0)
    log(total)
    log(power)
    log(negative)
    log(best)
    log(growth)
    log(scale(add(1, 2), 10))  # nested custom calls

    # Text equality and inequality lower to length + contains.
    if craft_name == "PyVizzy One":
        log("name matches")
    if craft_name != "Other":
        log("name differs")

    # and / or / not, the full comparison operator set, and elif/else.
    if (airborne or counter >= 0) and not (ratio < 0):
        log("conditions met")
    if counter > -1:
        log("counter is non-negative")
    if counter < 1 and counter <= 1 and counter != 2:
        log("counter is 0")
    elif counter == 1:
        log("counter is 1")
    else:
        log("counter is large")

    # --- Loops, lists, and waits ---------------------------------------------
    bump()                # void custom instruction (uses global)
    report(counter)       # custom instruction that logs a parameter
    while counter < 3:
        counter += 1
    for i in range(3):
        log(i)
    for i in range(1, 6, 2):
        log(i)
    for i in range(5, 0, -1):
        if i == 2:
            break
        log(i)

    samples.clear()
    samples.append(10)
    samples.append(20)
    samples.append(30)
    first = samples.pop(0)
    log(len(samples))
    log(samples[0])
    log(first)
    running = 0
    for value in samples:
        running += value
    log(running)

    # --- Game queries and vector helpers -------------------------------------
    wait(0.5)
    wait_until(ActivationGroup(1))
    wait_until(Performance.Mass < 300)
    height = Altitude.AGL
    elapsed = Time.TimeSinceLaunch
    heading = vec(1, 2, 3)
    x = vec.x(heading)
    y = vec.y(heading)
    z = vec.z(heading)
    dotted = vec.dot(heading, vec(4, 5, 6))
    log(Altitude.AGL)
    log(Part.Mass(1))
    log(Planet.radius(Orbit.Planet))
    log(Part.LocalToPci(0, vec(1, 0, 0)))
    log(x)
    log(y)
    log(z)
    log(dotted)
    log(height)
    log(elapsed)

    # --- NumPy trigonometry --------------------------------------------------
    log(np.sin(0))
    log(np.cos(0))
    log(np.deg2rad(180))
    log(np.arctan2(1, 1))

    # --- NumPy arrays, transpose, and matrix multiplication -------------------
    R = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]])
    np_vector = np.array([1, 2, 3])
    rotated = R @ np_vector
    log(rotated[0])
    log(rotated[1])
    log(rotated[2])
    Rt = R.T
    back = Rt @ rotated
    log(back[0])
    log(back[1])
    log(back[2])

    # --- Display and telemetry -----------------------------------------------
    display("All features ran")
    display(counter, 3)
    telemetry_start()
    telemetry(altitude=Altitude.AGL, throttle=Input.Throttle)


@event("FlightStart")
def second():
    Set.Input("roll", 0)
    log("second thread")
