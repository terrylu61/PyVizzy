from pyvizzy import FlightStart, game, log, wait_until


@FlightStart
def main():
    log("Waiting for AG1")
    wait_until(game.read("ActivationGroup", 1))
    log("AG1 ON")
