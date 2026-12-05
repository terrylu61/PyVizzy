import numpy as np
from pyvizzy import FlightStart, Nav, Part, log, vec, wait


@FlightStart
def main():
    wait(2)
    for _ in range(5):
        right = Nav.CraftRight
        up = Nav.CraftUp
        forward = Nav.CraftDirection
        north = Nav.North
        # Rows project a PCI direction onto the craft's right/up/forward axes.
        R = np.array([right, up, forward])
        n = np.array(north)
        local = R @ n
        # Transform two PCI points one north-vector apart, then cancel translation.
        origin = Part.LocalToPci(0, vec(0, 0, 0))
        tip = Part.PciToLocal(0, origin + north)
        origin = Part.PciToLocal(0, origin)
        log("heading / craft R,U,F / part X,Y,Z")
        log(Nav.CraftHeading)
        log(local)
        log(tip - origin)
        wait(2)
