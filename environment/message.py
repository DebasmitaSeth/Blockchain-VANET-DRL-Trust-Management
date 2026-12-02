
# from dataclasses import dataclass


# @dataclass
# class Message:

#     message_id: str
#     sender_id: str
#     receiver_id: str
#     timestamp: float

#     sender_position: tuple
#     event_type: str
#     event_location: tuple

#     confidence: float

#     ground_truth: bool
#     attack_label: str

# def generate_message(
#     message_id,
#     sender,
#     receiver,
#     timestamp,
#     event_type,
#     event_location,
#     confidence=1.0,
#     ground_truth=True,
#     attack_label="legitimate"
# ):

#     message = Message(
#         message_id=message_id,
#         sender_id=sender.vehicle_id,
#         receiver_id=receiver.vehicle_id,
#         timestamp=timestamp,
#         sender_position=(sender.x, sender.y),
#         event_type=event_type,
#         event_location=event_location,
#         confidence=confidence,
#         ground_truth=ground_truth,
#         attack_label=attack_label
#     )

#     # Record the generated message
#     sender.message_history.append(message)

#     return message

# # If the receiver isn't in the sender's neighbour list, delivery fails.

# def deliver_message(message, sender, receiver):

#     # Check whether the receiver is within communication range
#     if receiver not in sender.neighbours:
#         return False

#     # Record the received message
#     receiver.message_history.append(message)

#     return True

# ADDING ATTACKS


from dataclasses import dataclass


@dataclass
class Message:
    message_id: str
    sender_id: str
    physical_source_id: str
    receiver_id: str
    timestamp: float

    sender_position: tuple

    # Information reported by the vehicle
    event_type: str
    event_location: tuple

    confidence: float

    # Actual information, used for evaluation
    actual_event_type: str

    # True if the reported event matches the actual event
    ground_truth: bool

    # Attack information
    attack_label: str
    attack_active: bool = False
    
    


def generate_message(
    message_id,
    sender,
    receiver,
    timestamp,
    event_type,
    event_location,
    actual_event_type=None,
    confidence=1.0,
    ground_truth=True,
    attack_label="legitimate",
    attack_active=False,
    
    
    
):
    # If actual event is not supplied,
    # assume the reported event is correct.
    if actual_event_type is None:
        actual_event_type = event_type

    message = Message(
        message_id=message_id,
        sender_id=sender.vehicle_id,
        receiver_id=receiver.vehicle_id,
        timestamp=timestamp,
        sender_position=(sender.x, sender.y),
        event_type=event_type,
        event_location=event_location,
        confidence=confidence,
        actual_event_type=actual_event_type,
        ground_truth=ground_truth,
        attack_label=attack_label,
        attack_active=attack_active,
        physical_source_id=sender.vehicle_id
    )

    sender.message_history.append(message)

    return message


def deliver_message(message, sender, receiver):
    if receiver not in sender.neighbours:
        return False

    receiver.message_history.append(message)

    return True
