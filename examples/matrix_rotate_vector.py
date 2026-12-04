import numpy as np
from pyvizzy import FlightStart, log

R = np.array([[0, -1, 0],
              [1,  0, 0],
              [0,  0, 1]])
p = np.array([2, 1, 0])


@FlightStart
def main():
    rotated = R @ p
    log(rotated[0])
