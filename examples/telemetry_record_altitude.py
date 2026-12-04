from pyvizzy import game, FlightStart, wait, telemetry_start, telemetry


@FlightStart
def main():
    telemetry_start()
    while True:
        wait(1)
        telemetry(time_s=game.time_since_launch, altitude_agl_m=game.altitude_agl)
