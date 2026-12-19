"""Run the same filter and PID functions on two independent demo signals."""

from pyvizzy import FlightStart, log, wait
import controllers as control


@FlightStart
def first_signal():
    filtered = 0
    integral = 0
    previous_error = 1
    for _ in range(5):
        filtered = control.low_pass(1, filtered, 0.5, 0.1)
        error = 1 - filtered
        integral = control.pid_integral(error, integral, 0.1, -2, 2)
        output = control.pid_output(error, previous_error, integral, 0.1, 1, 0.2, 0.1, -1, 1)
        previous_error = error
        log(output)
        wait(0.1)


@FlightStart
def second_signal():
    filtered = 0
    integral = 0
    previous_error = -1
    for _ in range(5):
        filtered = control.low_pass(-1, filtered, 0.5, 0.1)
        error = -1 - filtered
        integral = control.pid_integral(error, integral, 0.1, -2, 2)
        output = control.pid_output(error, previous_error, integral, 0.1, 1, 0.2, 0.1, -1, 1)
        previous_error = error
        log(output)
        wait(0.1)
