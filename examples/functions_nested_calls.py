from pyvizzy import FlightStart, log, Set


def add_one(value):
    return value + 1


def log_sum(left, right):
    log(add_one(left) + add_one(right))


@FlightStart
def main():
    log_sum(2, 3) 
