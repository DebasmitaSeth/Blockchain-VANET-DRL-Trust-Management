
import math


def calculate_distance(vehicle1, vehicle2):

    dx = vehicle1.x - vehicle2.x
    dy = vehicle1.y - vehicle2.y

    distance = math.sqrt(dx**2 + dy**2)

    return distance


def find_neighbours(vehicles, communication_range):

    for vehicle in vehicles:

        # Clear the previous neighbour list
        vehicle.neighbours = []

        for other_vehicle in vehicles:

            # A vehicle cannot be its own neighbour
            if vehicle.vehicle_id == other_vehicle.vehicle_id:
                continue

            distance = calculate_distance(
                vehicle,
                other_vehicle
            )

            if distance <= communication_range:
                vehicle.neighbours.append(other_vehicle)

    return vehicles
