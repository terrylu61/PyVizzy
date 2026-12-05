import numpy as np
from pyvizzy import FlightStart, Nav, log, wait

def transform(matrix, direction):
    return matrix @ direction


@FlightStart
def main():
    wait(2)
    for _ in range(5):
        right = np.array(Nav.CraftRight)
        up = np.array(Nav.CraftUp)
        forward = np.array(Nav.CraftDirection)
        north = np.array(Nav.North)
        R = np.array([right, up, forward])
        local = transform(R, north)
        world = R.T @ local
        log(local)
        log(world - north)
        wait(2)
