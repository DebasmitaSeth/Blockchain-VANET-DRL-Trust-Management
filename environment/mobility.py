
def update_vehicle(vehicle, dt=1.0, max_speed=30.0):

    # Store the current speed
    old_speed = vehicle.speed

    # Calculate the new speed using acceleration
    new_speed = old_speed + vehicle.acceleration * dt

    # Keep speed within valid limits
    new_speed = max(0.0, min(new_speed, max_speed))

    # Calculate distance travelled during this time step
    distance = ((old_speed + new_speed) / 2) * dt

    # Update the vehicle's position along the road
    vehicle.x += distance

    # Store the updated speed
    vehicle.speed = new_speed

    