"""Write 0, 1, and 2 to the local log."""
from pyvizzy import FlightStart, log


@FlightStart
def main():
    for i in range(5):
        if i == 3:
            break
        log(i)
