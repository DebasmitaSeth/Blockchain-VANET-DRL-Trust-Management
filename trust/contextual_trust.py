"""Contextual trust helper."""


def calculate_contextual_trust(location_is_plausible, corroboration=None):
    base = 1.0 if location_is_plausible else 0.0
    if corroboration is None:
        return 0.5 * base + 0.25
    return max(0.0, min(1.0, 0.5 * base + 0.5 * corroboration))
