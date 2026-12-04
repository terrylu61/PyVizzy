from pyvizzy import FlightStart, log

starts_true = True
starts_false = False


@FlightStart
def main():
    log("Declared True, then False")
    log(starts_true)
    log(starts_false)
