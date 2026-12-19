"""Scalar helpers usable in Python and PyVizzy."""

def clamp(value, lower, upper):
    result = value
    if value < lower:
        result = lower
    elif value > upper:
        result = upper
    return result


def rate_limit(target, previous, max_rate, dt):
    delta = max_rate * dt
    return clamp(target, previous - delta, previous + delta)


def wrap_angle(degrees):
    return ((degrees + 180) % 360 + 360) % 360 - 180


def lerp(start, stop, fraction):
    return start + (stop - start) * fraction


def deadband(value, width):
    result = value
    if -width <= value and value <= width:
        result = 0
    return result
