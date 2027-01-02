import json
import asyncio
from ..config import BATTERY_DRAIN_INTERVAL, BS_ID
from ..config import drone_profile_path


def setup_drone(drone_id):
    """
    Creates a copy of the drone profile in the TEST folder for the simulation.
    Args:
        drone_id (int): The ID of the drone to set up.
    """
    with open(f"DRONES/id_{drone_id}.json", "r") as f:
        data = json.load(f)
    with open(drone_profile_path(drone_id), "w") as f:
        json.dump(data, f, indent=2)


def drone_battery(drone_id):
    """
    Simulates the battery drain of the drone by decrementing the estimated remaining minutes.
    Args:
        drone_id (int): The ID of the drone whose battery is being simulated.
    Returns:
        bool: True if the battery is empty (remaining minutes <= 0), False otherwise.
    """
    with open(drone_profile_path(drone_id), "r") as f:
        data = json.load(f)

    data["affordances"]["dynamic"]["est_remining_min"] -= 1
    
    if data["affordances"]["dynamic"]["est_remining_min"] <= 0:
        print(f"BAT > Shutting down.")
        return True
    else:
        print(f"BAT > {data['affordances']['dynamic']['est_remining_min']} min")
    with open(drone_profile_path(drone_id), "w") as f:
        json.dump(data, f, indent=2)



async def run_drone(drone_id: int):
    """
    Simulates the drone's operation until its battery is empty.
    Args:
        drone_id (int): The ID of the drone to run the simulation for.
    """
    # Loop that simulates drone life
    while True:
        # Simulate battery drain
        if drone_id != BS_ID:
            if drone_battery(drone_id):
                break

        # TODO?: Simulate position
        # TODO?: Simulate velocity
        # TODO?: Simulate altitude
        await asyncio.sleep(BATTERY_DRAIN_INTERVAL)
    
