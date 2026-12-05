from pyvizzy import ActivationGroup, FlightStart, log, wait_until,Set


@FlightStart
def main():
    log("Waiting for AG1")
    wait_until(Set.ActivateGroup(1))
    log("AG1 ON")
