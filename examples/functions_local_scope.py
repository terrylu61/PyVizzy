from pyvizzy import FlightStart, log

calls = 0


def bonus(value):
    global calls
    calls += 1
    return value * 2 + 1


def combine(left, right):
    return left * 10 + right


def play_round(limit):
    turn = 0
    score = 0
    while turn < limit:
        turn += 1
        if turn % 2 == 0:
            score += combine(bonus(turn), bonus(1))
        else:
            score += calls + bonus(turn)
    return score


@FlightStart
def main():
    log(play_round(0))
    log(play_round(3))
    log(play_round(6))
