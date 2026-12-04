from pyvizzy import FlightStart, game, log, wait

samples = []


@FlightStart
def main():
    samples.clear()
    total = 0
    while len(samples) < 5:
        wait(1)
        samples.append(game.read("Altitude.AGL"))
    log("AGL samples (m)")
    for altitude in samples:
        log(altitude)
        total += altitude
    log("Mean AGL (m)")
    log(total / len(samples))
