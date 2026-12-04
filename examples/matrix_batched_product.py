import numpy as np
from pyvizzy import FlightStart, log

matrices = np.array([[[1, 0, 0, 1], [0, 1, 0, 1]],
                     [[2, 0, 0, 0], [0, 2, 0, 0]]])
point = np.array([3, 4, 5, 1])


@FlightStart
def main():
    projected = matrices @ point
    log(projected[0, 0])  # 4
    log(projected[0, 1])  # 5
    log(projected[1, 0])  # 6
    log(projected[1, 1])  # 8
