
import csv
import os
from dataclasses import asdict, is_dataclass


class CSVLogger:
    def __init__(self, output_dir="outputs"):
        self.output_dir = output_dir

        os.makedirs(self.output_dir, exist_ok=True)

        self.messages_file = os.path.join(
            self.output_dir, "messages.csv"
        )

        self.feedback_file = os.path.join(
            self.output_dir, "feedback.csv"
        )

        self.vehicle_states_file = os.path.join(
            self.output_dir, "vehicle_states.csv"
        )

        self.trust_file = os.path.join(
            self.output_dir, "trust_scores.csv"
        )

        # Create fresh CSV files with headers
        self._create_file(
            self.messages_file,
            [
                "timestamp",
                "message_id",
                "sender_id",
                "physical_source_id",
                "receiver_id",
                "event_type",
                "actual_event_type",
                "ground_truth",
                "attack_label",
                "attack_active",
                "confidence",
            ],
        )

        self._create_file(
            self.feedback_file,
            [
                "feedback_id",
                "reporter_id",
                "target_vehicle_id",
                "timestamp",
                "feedback_value",
                "feedback_type",
                "attack_label",
                "attack_active",
            ],
        )

        self._create_file(
            self.trust_file,
            [
                "timestamp", "vehicle_id", "direct_trust",
                "behavioural_trust", "contextual_trust",
                "historical_trust", "trust_score",
                "consistent_interactions", "inconsistent_interactions",
            ],
        )

        self._create_file(
            self.vehicle_states_file,
            [
                "timestamp",
                "vehicle_id",
                "x",
                "y",
                "speed",
                "acceleration",
                "is_malicious",
            ],
        )

    def _create_file(self, filepath, fieldnames):
        with open(filepath, "w", newline="") as file:
            writer = csv.DictWriter(
                file, fieldnames=fieldnames
            )
            writer.writeheader()

    def _append_row(self, filepath, row):
        with open(filepath, "a", newline="") as file:
            writer = csv.DictWriter(
                file, fieldnames=row.keys()
            )
            writer.writerow(row)

    def log_message(self, message):
        if is_dataclass(message):
            message = asdict(message)

        self._append_row(
            self.messages_file,
            {
                "timestamp": message.get("timestamp"),
                "message_id": message.get("message_id"),
                "sender_id": message.get("sender_id"),
                "physical_source_id": message.get(
                    "physical_source_id"
                ),
                "receiver_id": message.get("receiver_id"),
                "event_type": message.get("event_type"),
                "actual_event_type": message.get(
                    "actual_event_type"
                ),
                "ground_truth": message.get("ground_truth"),
                "attack_label": message.get("attack_label"),
                "attack_active": message.get("attack_active"),
                "confidence": message.get("confidence"),
            },
        )

    def log_feedback(self, feedback):
        if is_dataclass(feedback):
            feedback = asdict(feedback)

        self._append_row(
            self.feedback_file,
            {
                "feedback_id": feedback.get("feedback_id"),
                "reporter_id": feedback.get("reporter_id"),
                "target_vehicle_id": feedback.get(
                    "target_vehicle_id"
                ),
                "timestamp": feedback.get("timestamp"),
                "feedback_value": feedback.get("feedback_value"),
                "feedback_type": feedback.get("feedback_type"),
                "attack_label": feedback.get("attack_label"),
                "attack_active": feedback.get("attack_active"),
            },
        )

    def log_vehicle_state(self, vehicle, timestamp):
        self._append_row(
            self.vehicle_states_file,
            {
                "timestamp": timestamp,
                "vehicle_id": vehicle.vehicle_id,
                "x": vehicle.x,
                "y": vehicle.y,
                "speed": vehicle.speed,
                "acceleration": vehicle.acceleration,
                "is_malicious": vehicle.is_malicious,
            },
        )


    def log_trust(self, trust_record, timestamp):
        """Append one dynamic trust observation to trust_scores.csv."""
        if is_dataclass(trust_record):
            trust_record = asdict(trust_record)

        self._append_row(
            self.trust_file,
            {
                "timestamp": timestamp,
                "vehicle_id": trust_record.get("vehicle_id"),
                "direct_trust": trust_record.get("direct_trust"),
                "behavioural_trust": trust_record.get("behavioural_trust"),
                "contextual_trust": trust_record.get("contextual_trust"),
                "historical_trust": trust_record.get("historical_trust"),
                "trust_score": trust_record.get("trust_score"),
                "consistent_interactions": trust_record.get(
                    "consistent_interactions"
                ),
                "inconsistent_interactions": trust_record.get(
                    "inconsistent_interactions"
                ),
            },
        )
