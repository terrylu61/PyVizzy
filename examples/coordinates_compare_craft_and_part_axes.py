import numpy as np
from pyvizzy import FlightStart, game, log, wait


@FlightStart
def main():
    wait(2)
    for _ in range(5):
        right = game.read("Nav.CraftRight")
        up = game.read("Nav.CraftUp")
        forward = game.read("Nav.CraftDirection")
        north = game.read("Nav.North")
        # Rows project a PCI direction onto the craft's right/up/forward axes.
        R = np.array([[game.x(right), game.y(right), game.z(right)],
                      [game.x(up), game.y(up), game.z(up)],
                      [game.x(forward), game.y(forward), game.z(forward)]])
        n = np.array([game.x(north), game.y(north), game.z(north)])
        local = R @ n
        # Transform two PCI points one north-vector apart, then cancel translation.
        origin = game.read("Part.LocalToPci", 0, game.vector(0, 0, 0))
        tip = game.read("Part.PciToLocal", 0, game.vector(
            game.x(origin) + game.x(north), game.y(origin) + game.y(north),
            game.z(origin) + game.z(north)))
        origin = game.read("Part.PciToLocal", 0, origin)
        log("heading / craft R,U,F / part X,Y,Z")
        log(game.read("Nav.CraftHeading"))
        log(game.vector(local[0], local[1], local[2]))
        log(game.vector(game.x(tip)-game.x(origin), game.y(tip)-game.y(origin),
                        game.z(tip)-game.z(origin)))
        wait(2)
