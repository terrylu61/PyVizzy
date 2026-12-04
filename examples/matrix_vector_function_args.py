import numpy as np
from pyvizzy import FlightStart, game, log

# 世界坐标系下的一个方向向量（例如：朝东北方向，x=2, y=1, z=0）
world_direction = np.array([2, 1, 0])


def rotation_z(theta):
    c = np.cos(theta)
    s = np.sin(theta)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def transform(matrix, direction):
    return matrix @ direction


@FlightStart  # 装饰器：标记该函数为飞行仿真的入口点
def main():
    # 单位旋转矩阵（旋转 0 度，等于不旋转）
    identity = rotation_z(0)
    # 绕 Z 轴旋转 90 度的旋转矩阵
    rotated = rotation_z(np.deg2rad(90))

    # 用单位矩阵变换：结果应与原向量相同（2, 1, 0）
    first = transform(identity, world_direction)
    # 用 90° 旋转矩阵变换：向量被逆时针旋转 90° 后的结果
    second = transform(rotated, world_direction)

    # 将变换结果以 game.vector（可视化/日志中的向量对象）形式输出到日志
    log(game.vector(first[0], first[1], first[2]))          # 原始方向 (2, 1, 0)
    log(game.vector(second[0], second[1], second[2]))       # 旋转 90° 后的方向 (-1, 2, 0)
    log(game.vector(world_direction[0], world_direction[1], world_direction[2]))  # 原始方向，用于对照