#在开始飞行前，先在 Juno 里安装并启用这两个 mod：
#1. [Juno Harmony](https://www.simplerockets.com/Mods/View/234638/Juno-Harmony)：socket mod 的必需依赖。
#2. [Sockets service for Vizzy](https://www.simplerockets.com/Mods/View/298478/Sockets-service-for-Vizzy)：提供游戏内的 socket block，用来把采样发送给 PyVizzy 的 CSV 录制器。

from pyvizzy import game, FlightStart, wait, telemetry_start, telemetry


@FlightStart
def main():
    telemetry_start()
    while True:
        wait(1)
        telemetry(time_s=game.time_since_launch, altitude_agl_m=game.altitude_agl)
