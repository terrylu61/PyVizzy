from pyvizzy import ActivationGroup, FlightStart, log, wait_until


@FlightStart
def main():
    log("Waiting for AG1")
    wait_until(ActivationGroup(1))
    log("AG1 ON")
