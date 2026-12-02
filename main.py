from environment.vanet_env import VANETEnvironment


def run_simulation():
    env = VANETEnvironment(
        num_vehicles=10,
        communication_range=50,
        dt=1.0,
        seed=42,
        malicious_rate=0.2,
        attack_type="false_information",
        sybil_identity_count=3,
    )

    print("Initial environment:")
    env.display_state()

    for step_number in range(3):
        messages = env.step()
        print(f"\n--- Simulation step {step_number + 1} ---")
        print(f"Messages delivered: {len(messages)}")

        for message in messages:
            physical_id = message.physical_source_id
            record = env.trust_manager.get_trust(physical_id)
            print(
                f"{message.message_id}: "
                f"claimed_sender={message.sender_id}, "
                f"physical_source={physical_id}, "
                f"receiver={message.receiver_id}, "
                f"reported_event={message.event_type}, "
                f"trust={record.trust_score:.3f}"
            )

        print("\nVehicle trust scores:")
        for vehicle in env.vehicles:
            print(
                f"{vehicle.vehicle_id}: {vehicle.trust_score:.3f} "
                f"(direct={vehicle.trust_components['direct']:.3f}, "
                f"behavioural={vehicle.trust_components['behavioural']:.3f}, "
                f"contextual={vehicle.trust_components['contextual']:.3f}, "
                f"historical={vehicle.trust_components['historical']:.3f})"
            )

    print("\nTrust history saved to outputs/trust_scores.csv")


if __name__ == "__main__":
    run_simulation()
