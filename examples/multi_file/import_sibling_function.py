from pyvizzy import FlightStart, log
from arithmetic import twice


@FlightStart
def main():
    log(twice(6))
