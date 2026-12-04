from pyvizzy import FlightStart, game, log, wait

samples = []


@FlightStart
def main():
    total = 0
    samples.clear()
    while True:
        wait(1)
        if len(samples) == 5:
            total -= samples[0]
            samples.pop(0)
        altitude = game.read("Altitude.AGL")
        samples.append(altitude)
        total += altitude
        if len(samples) == 5:
            log("Mean AGL (last 5, m)")
            log(total / 5)
