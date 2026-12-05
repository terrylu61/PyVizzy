from pyvizzy import FlightStart, Target, log, wait


@FlightStart
def main():
    wait(2)
    log("Probe v2: nonempty / empty / same / different / case")
    log("ABC" != "")
    log("" != "")
    log("ABC" == "ABC")
    log("ABC" == "ABD")
    log("ABC" == "abc")
    while True:
        target_name = Target.Name
        log("Target name / nonempty")
        log(target_name)
        log(target_name != "")
        wait(5)
