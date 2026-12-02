
from dataclasses import dataclass


@dataclass
class Feedback:
    feedback_id: str
    reporter_id: str
    target_vehicle_id: str
    timestamp: float
    feedback_value: float
    feedback_type: str
    attack_label: str
    attack_active: bool
