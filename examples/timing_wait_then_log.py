from pyvizzy import FlightStart, log, wait


@FlightStart
def main():
    wait(8)
    log("Timer complete")
