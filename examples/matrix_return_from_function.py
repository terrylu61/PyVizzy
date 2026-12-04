import numpy as np
from pyvizzy import FlightStart, game, log

p = np.array([2, 1, 0])


def rotation_z(theta):
    c = np.cos(theta)
    s = np.sin(theta)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


@FlightStart
def main():
    A = rotation_z(0)
    B = rotation_z(np.deg2rad(90))
    first = A @ p
    second = B @ p
    log(game.vector(first[0], first[1], first[2]))
    log(game.vector(second[0], second[1], second[2]))
