from pyvizzy import FlightStart, log, vec
import numpy as np


def combine(left):
    return np.array(vec(1, 2, left))

@FlightStart
def main():
    log(combine(3))
