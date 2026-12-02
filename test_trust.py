from environment.vehicle import Vehicle
from environment.message import generate_message
from trust.trust_manager import TrustManager


def test_trust_manager_returns_bounded_scores():
    sender = Vehicle("V1", 10, 0, speed=10, acceleration=0)
    receiver = Vehicle("V2", 20, 0, speed=10, acceleration=0)
    manager = TrustManager()

    message = generate_message(
        message_id="M1",
        sender=sender,
        receiver=receiver,
        timestamp=1.0,
        event_type="accident",
        actual_event_type="no_event",
        event_location=(20, 0),
        ground_truth=False,
    )
    record = manager.update(sender, receiver, message)

    assert 0.0 <= record.trust_score <= 1.0
    # Ground-truth is evaluation-only; a first uncorroborated report is neutral.
    assert record.direct_trust == 0.5
    assert 0.0 <= record.direct_trust <= 1.0
    assert 0.0 <= record.behavioural_trust <= 1.0
    assert 0.0 <= record.contextual_trust <= 1.0
    assert 0.0 <= record.historical_trust <= 1.0


if __name__ == "__main__":
    test_trust_manager_returns_bounded_scores()
    print("Trust manager test passed.")
