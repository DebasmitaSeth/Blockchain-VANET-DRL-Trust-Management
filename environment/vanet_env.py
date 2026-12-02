
import random

from environment.vehicle import Vehicle
from environment.mobility import update_vehicle
from environment.communication import find_neighbours
from environment.message import (
    generate_message,
    deliver_message
)
from environment.attack import apply_false_information
from environment.attack import apply_bad_mouthing
from environment.attack import apply_sybil_attack
from environment.csv_logger import CSVLogger
from trust.trust_manager import TrustManager

class VANETEnvironment:

    def __init__(
        self,
        num_vehicles=10,
        communication_range=50.0,
        dt=1.0,
        seed=42,
        malicious_rate=0.2,
        attack_type="false_information",
        sybil_identity_count=3,
        
    ):

        self.num_vehicles = num_vehicles
        self.communication_range = communication_range
        self.dt = dt

        self.time = 0.0
        self.message_counter = 0
        self.malicious_rate = malicious_rate
        self.attack_type = attack_type
        self.sybil_identity_count = sybil_identity_count
        
        
        
        self.rng = random.Random(seed)
        
        self.vehicles = self._create_vehicles()
        self._assign_malicious_vehicles()
        self._assign_sybil_identities()
        
        
        
        self.feedback_counter = 0
        self.feedback_records = []
        
        
        
        find_neighbours(
            self.vehicles,
            self.communication_range
        )
        self.csv_logger = CSVLogger()
        self.trust_manager = TrustManager()
    
    def _create_vehicles(self):

        vehicles = []

        for i in range(self.num_vehicles):

            vehicle = Vehicle(
                vehicle_id=f"V{i + 1}",
                x=self.rng.uniform(0, 500),
                y=self.rng.choice([0, 4, 8]),
                speed=self.rng.uniform(5, 20),
                acceleration=self.rng.uniform(-1, 1)
            )

            vehicles.append(vehicle)

        return vehicles
    
    def step(self):

        # Advance the simulation clock
        self.time += self.dt

        # Update every vehicle's movement
        for vehicle in self.vehicles:
            update_vehicle(vehicle, self.dt)
        for vehicle in self.vehicles:
            self.csv_logger.log_vehicle_state(
            vehicle,
            self.time
            )
            
        # Recalculate neighbours after movement
        find_neighbours(
            self.vehicles,
            self.communication_range
        )

        # Generate and deliver messages
        messages = []

        for sender in self.vehicles:

            if not sender.neighbours:
                continue

            receiver = self.rng.choice(sender.neighbours)
            
            actual_event_type = self.rng.choice(
                [
                    "no_event",
                    "accident",
                    "congestion",
                    "road_hazard"
                ]
            )
            self.message_counter += 1

            message = generate_message(
                message_id=f"M{self.message_counter}",
                sender=sender,
                receiver=receiver,
                timestamp=self.time,
                event_type=actual_event_type,
                actual_event_type=actual_event_type,
                event_location=(receiver.x, receiver.y),
                confidence=round(
                    self.rng.uniform(0.7, 1.0), 2
                )
            )
                
            if sender.is_malicious:

                if self.attack_type == "false_information":
                    apply_false_information(message, self.rng)

                elif self.attack_type == "bad_mouthing":

                    legitimate_neighbours = [
                        vehicle
                        for vehicle in sender.neighbours
                        if not vehicle.is_malicious
                    ]
                
                    if legitimate_neighbours:
                        target = self.rng.choice(
                            legitimate_neighbours
                        )

                        self.feedback_counter += 1

                        feedback = apply_bad_mouthing(
                            attacker=sender,
                            target=target,
                            timestamp=self.time,
                            feedback_id=f"F{self.feedback_counter}"
                        )

                        self.feedback_records.append(feedback)
                        self.csv_logger.log_feedback(feedback)
                elif self.attack_type == "sybil":
                        apply_sybil_attack(
                            message,
                            sender,
                            self.rng
                        )
            delivered = deliver_message(
                message,
                sender,
                receiver
            )

            if delivered:
                messages.append(message)
                self.csv_logger.log_message(message)

                # Update the sender's dynamic trust using observable evidence.
                # Ground-truth and attack labels are deliberately not passed
                # into the trust calculation.
                trust_record = self.trust_manager.update(
                    sender=sender,
                    receiver=receiver,
                    message=message,
                    timestamp=self.time,
                )
                self.csv_logger.log_trust(trust_record, self.time)

        return messages
    
    def display_state(self):

        print(f"\nSimulation time: {self.time:.1f} seconds")

        for vehicle in self.vehicles:

            neighbour_ids = [
                neighbour.vehicle_id
                for neighbour in vehicle.neighbours
            ]

            print(
                f"{vehicle.vehicle_id}: "
                f"position=({vehicle.x:.2f}, {vehicle.y:.2f}), "
                f"speed={vehicle.speed:.2f} m/s, "
                f"neighbours={neighbour_ids}, "
                f"trust={vehicle.trust_score:.3f}, "
                f"trust_components={vehicle.trust_components}"
            )
            
    def _assign_malicious_vehicles(self):
        malicious_count = int(
            self.num_vehicles * self.malicious_rate
    )

        malicious_vehicles = self.rng.sample(
            self.vehicles,
            malicious_count
        )

        for vehicle in self.vehicles:
            vehicle.is_malicious = (
            vehicle in malicious_vehicles
        )


    def _assign_sybil_identities(self):
        for vehicle in self.vehicles:

            if vehicle.is_malicious:
                vehicle.sybil_ids = [vehicle.vehicle_id]

                for i in range(1, self.sybil_identity_count):
                    fake_id = f"{vehicle.vehicle_id}_S{i}"
                    vehicle.sybil_ids.append(fake_id)

