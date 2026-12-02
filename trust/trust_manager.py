"""
Dynamic multi-factor trust management for the synthetic VANET project.

Important:
- The trust calculation does NOT read message.ground_truth,
  message.actual_event_type, attack_label, or attack_active.
- Those fields are reserved for evaluation/attack bookkeeping.
- Sybil identities are grouped by physical_source_id so a vehicle cannot
  reset its reputation simply by changing its claimed sender ID.
"""

from collections import defaultdict, deque
from dataclasses import dataclass, asdict
import math


@dataclass
class TrustRecord:
    vehicle_id: str
    direct_trust: float = 0.5
    behavioural_trust: float = 0.5
    contextual_trust: float = 0.5
    historical_trust: float = 0.5
    trust_score: float = 0.5
    consistent_interactions: int = 0
    inconsistent_interactions: int = 0


class TrustManager:
    """Maintains direct, behavioural, contextual and historical trust."""

    VALID_EVENTS = {
        "no_event", "accident", "congestion", "road_hazard"
    }

    def __init__(
        self,
        weights=None,
        history_alpha=0.8,
        corroboration_window=5.0,
        location_tolerance=50.0,
    ):
        self.weights = weights or {
            "direct": 0.30,
            "behavioural": 0.25,
            "contextual": 0.25,
            "historical": 0.20,
        }
        if not math.isclose(sum(self.weights.values()), 1.0, abs_tol=1e-9):
            raise ValueError("Trust weights must sum to 1.0.")
        if not 0.0 <= history_alpha <= 1.0:
            raise ValueError("history_alpha must be between 0 and 1.")

        self.history_alpha = history_alpha
        self.corroboration_window = corroboration_window
        self.location_tolerance = location_tolerance

        self.records = {}
        self.report_history = defaultdict(lambda: deque(maxlen=20))
        self.behaviour_history = defaultdict(lambda: deque(maxlen=10))
        self.observations = defaultdict(lambda: deque(maxlen=200))

    @staticmethod
    def _distance(point_a, point_b):
        return math.sqrt(
            (point_a[0] - point_b[0]) ** 2
            + (point_a[1] - point_b[1]) ** 2
        )

    def _record_for(self, vehicle_id):
        if vehicle_id not in self.records:
            self.records[vehicle_id] = TrustRecord(vehicle_id=vehicle_id)
        return self.records[vehicle_id]

    def _find_corroboration(self, receiver, message):
        """Find recent independent reports supporting/refuting this event."""
        current_location = tuple(message.event_location)
        evidence = []

        for old in self.observations[receiver.vehicle_id]:
            if message.timestamp - old["timestamp"] > self.corroboration_window:
                continue
            if old["source_id"] == message.physical_source_id:
                continue
            if self._distance(old["event_location"], current_location) > self.location_tolerance:
                continue
            evidence.append(old["event_type"] == message.event_type)

        if not evidence:
            return None
        return sum(evidence) / len(evidence)

    def _contextual_score(self, receiver, message, corroboration):
        score = 1.0

        # Reject unknown event categories and physically implausible event locations.
        if message.event_type not in self.VALID_EVENTS:
            score -= 0.5

        distance = self._distance(
            tuple(message.event_location),
            (receiver.x, receiver.y),
        )
        if distance > self.location_tolerance:
            score -= 0.5

        # Independent nearby reports are useful contextual evidence.
        # With no corroborating evidence, retain a neutral value rather than
        # treating a new/unobserved event as false.
        if corroboration is None:
            score = 0.5 * score + 0.25
        else:
            score = 0.5 * score + 0.5 * corroboration

        return max(0.0, min(1.0, score))

    def _behavioural_score(self, vehicle_id):
        """Recent consistency of a vehicle's reports, based on independent evidence."""
        outcomes = self.behaviour_history[vehicle_id]
        if not outcomes:
            return 0.5
        return sum(outcomes) / len(outcomes)

    def update(self, sender, receiver, message, timestamp=None):
        """
        Update trust after a message is delivered.

        Returns the sender's TrustRecord. The physical source is used as the
        canonical identity to make Sybil name changes unable to reset trust.
        """
        timestamp = message.timestamp if timestamp is None else timestamp
        vehicle_id = message.physical_source_id or message.sender_id
        record = self._record_for(vehicle_id)

        corroboration = self._find_corroboration(receiver, message)

        # Direct trust is a smoothed ratio of independently corroborated
        # consistent/inconsistent interactions. Unverified reports do not
        # increment either counter.
        if corroboration is not None:
            self.behaviour_history[vehicle_id].append(corroboration)
            if corroboration >= 0.5:
                record.consistent_interactions += 1
            else:
                record.inconsistent_interactions += 1

        c = record.consistent_interactions
        i = record.inconsistent_interactions
        record.direct_trust = (c + 1.0) / (c + i + 2.0)

        record.behavioural_trust = self._behavioural_score(vehicle_id)
        record.contextual_trust = self._contextual_score(
            receiver, message, corroboration
        )

        instantaneous = (
            self.weights["direct"] * record.direct_trust
            + self.weights["behavioural"] * record.behavioural_trust
            + self.weights["contextual"] * record.contextual_trust
        )
        record.historical_trust = (
            self.history_alpha * record.historical_trust
            + (1.0 - self.history_alpha) * instantaneous
        )

        record.trust_score = (
            self.weights["direct"] * record.direct_trust
            + self.weights["behavioural"] * record.behavioural_trust
            + self.weights["contextual"] * record.contextual_trust
            + self.weights["historical"] * record.historical_trust
        )
        record.trust_score = max(0.0, min(1.0, record.trust_score))

        # Keep this message as evidence for later vehicles' contextual checks.
        self.observations[receiver.vehicle_id].append({
            "timestamp": timestamp,
            "source_id": vehicle_id,
            "event_type": message.event_type,
            "event_location": tuple(message.event_location),
        })

        # Expose the current values on the vehicle object for downstream DQN
        # state construction and blockchain reputation updates.
        sender.trust_score = record.trust_score
        sender.trust_components = {
            "direct": record.direct_trust,
            "behavioural": record.behavioural_trust,
            "contextual": record.contextual_trust,
            "historical": record.historical_trust,
        }
        return record

    def get_trust(self, vehicle_id):
        return self._record_for(vehicle_id)

    def get_all_records(self):
        return [asdict(record) for record in self.records.values()]
