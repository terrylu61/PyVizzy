import numpy as np
from pyvizzy import FlightStart, log

p = np.array([2, 1, 0])


@FlightStart
def main():
    for angle in range(0, 181, 90):
        theta = np.deg2rad(angle)
        c = np.cos(theta)
        s = np.sin(theta)
        R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        rotated = R @ p
        log(angle)
        log(rotated[0])
        log(rotated[1])
        log(rotated[2])
