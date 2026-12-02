import random

from environment.vehicle import Vehicle
from environment.message import generate_message
from environment.attack import apply_false_information


rng = random.Random(42)

sender = Vehicle("V1", 10, 0)
receiver = Vehicle("V2", 20, 0)

message = generate_message(
    message_id="M1",
    sender=sender,
    receiver=receiver,
    timestamp=1.0,
    event_type="no_event",
    actual_event_type="no_event",
    event_location=(20, 0)
)

print("Before attack:")
print("Reported event:", message.event_type)
print("Actual event:", message.actual_event_type)

apply_false_information(message, rng)

print("\nAfter attack:")
print("Reported event:", message.event_type)
print("Actual event:", message.actual_event_type)
print("Attack label:", message.attack_label)
print("Ground truth:", message.ground_truth)