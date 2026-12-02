
class Vehicle:

    def __init__(
        self,
        vehicle_id,
        x,
        y,
        speed=0.0,
        acceleration=0.0,
        trust_score=0.5,
        is_malicious=False
    ):
        self.vehicle_id = vehicle_id

        self.x = x
        self.y = y

        self.speed = speed
        self.acceleration = acceleration

        self.trust_score = trust_score
        self.trust_components = {
            "direct": 0.5,
            "behavioural": 0.5,
            "contextual": 0.5,
            "historical": 0.5,
        }
        self.is_malicious = is_malicious

        self.neighbours = []
        self.message_history = []
        self.sybil_ids = [vehicle_id]
