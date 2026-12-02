"""Behavioural trust helper for the synthetic vehicle mobility model."""


def calculate_behavioural_trust(previous_speed, current_speed, acceleration, dt):
    if dt <= 0:
        raise ValueError("dt must be positive.")
    expected_speed = max(0.0, previous_speed + acceleration * dt)
    error = abs(current_speed - expected_speed)
    return max(0.0, min(1.0, 1.0 - error / max(expected_speed, 1.0)))
