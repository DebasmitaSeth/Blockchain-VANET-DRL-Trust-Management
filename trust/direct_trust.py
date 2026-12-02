"""Direct trust helper, using a Beta-smoothed interaction ratio."""


def calculate_direct_trust(consistent, inconsistent):
    if consistent < 0 or inconsistent < 0:
        raise ValueError("Interaction counts cannot be negative.")
    return (consistent + 1.0) / (consistent + inconsistent + 2.0)
