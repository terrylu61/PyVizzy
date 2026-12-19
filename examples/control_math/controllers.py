"""State-explicit filtering and PID for scalar signals."""

from scalar_math import clamp, lerp

MIN_FILTER_DT = 0


def low_pass(sample, previous, time_constant, dt):
    """Use dt and time_constant in seconds. Initialize previous to the first sample."""
    result = previous
    if dt > MIN_FILTER_DT:
        result = sample
        if time_constant > 0:
            result = lerp(previous, sample, dt / (time_constant + dt))
    return result


def pid_integral(error, previous, dt, lower, upper):
    """Return the next bounded integral of error."""
    result = previous
    if dt > 0:
        result = clamp(previous + error * dt, lower, upper)
    return result


def pid_output(error, previous_error, integral, dt, kp, ki, kd, lower, upper):
    """Use the updated integral and the previous sample's error."""
    derivative = 0
    if dt > 0:
        derivative = (error - previous_error) / dt
    return clamp(kp * error + ki * integral + kd * derivative, lower, upper)
