"""Historical trust exponential moving average."""


def update_historical_trust(previous_trust, current_trust, alpha=0.8):
    if not 0.0 <= alpha <= 1.0:
        raise ValueError("alpha must be between 0 and 1.")
    return alpha * previous_trust + (1.0 - alpha) * current_trust
