
def apply_false_information(message, rng):
    """
    Makes a message report an event
    that does not match the actual event.
    """

    possible_events = [
        "no_event",
        "accident",
        "congestion",
        "road_hazard"
    ]

    # Remove the actual event from possible reports
    incorrect_events = [
        event
        for event in possible_events
        if event != message.actual_event_type
    ]

    # Select an incorrect event
    false_event = rng.choice(incorrect_events)

    # Modify the message
    message.event_type = false_event

    # Mark the message as attacked
    message.ground_truth = False
    message.attack_active = True
    message.attack_label = "false_information"

    return message


from environment.feedback import Feedback


def apply_bad_mouthing(
    attacker,
    target,
    timestamp,
    feedback_id
):
    """
    A malicious vehicle gives negative
    feedback about a legitimate vehicle.
    """

    feedback = Feedback(
        feedback_id=feedback_id,
        reporter_id=attacker.vehicle_id,
        target_vehicle_id=target.vehicle_id,
        timestamp=timestamp,
        feedback_value=-1.0,
        feedback_type="negative",
        attack_label="bad_mouthing",
        attack_active=True
    )

    return feedback


def apply_sybil_attack(message, sender, rng):
    """
    Makes one physical vehicle send a message
    using one of its multiple claimed identities.
    """

    claimed_identity = rng.choice(sender.sybil_ids)

    message.sender_id = claimed_identity

    message.physical_source_id = sender.vehicle_id

    message.attack_active = True
    message.attack_label = "sybil"

    return message

