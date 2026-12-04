"""Write 1, 2, and 3 to the local log at one-second intervals."""
from pyvizzy import FlightStart, log, wait


@FlightStart
def main():
    counter = 0
    while counter < 3:
        wait(1)
        counter += 1
        log(counter)
