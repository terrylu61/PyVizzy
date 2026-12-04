import numpy as np
from pyvizzy import FlightStart, game, log, wait

def transform(matrix, direction):
    return matrix @ direction


@FlightStart
def main():
    wait(2)
    for _ in range(5):
        right = np.array(game.read("Nav.CraftRight"))
        up = np.array(game.read("Nav.CraftUp"))
        forward = np.array(game.read("Nav.CraftDirection"))
        north = np.array(game.read("Nav.North"))
        R = np.array([[right[0], right[1], right[2]],
                      [up[0], up[1], up[2]],
                      [forward[0], forward[1], forward[2]]])
        local = transform(R, north)
        world = R.T @ local
        log(game.vector(local[0], local[1], local[2]))
        log(game.vector(world[0]-north[0], world[1]-north[1], world[2]-north[2]))
        wait(2)
