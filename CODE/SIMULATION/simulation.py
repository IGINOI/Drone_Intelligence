import json
import asyncio


def drone_battery(drone_id):
    with open(f"DRONES/TEST/{drone_id}.json", "r") as f:
        data = json.load(f)

    data["affordances"]["dynamic"]["est_remining_min"] -= 1
    
    if data["affordances"]["dynamic"]["est_remining_min"] <= 0:
        print(f"BAT > Shutting down.")
        return True
    else:
        print(f"BAT > {data['affordances']['dynamic']['est_remining_min']} min")
    with open(f"DRONES/TEST/{drone_id}.json", "w") as f:
        json.dump(data, f, indent=2)



async def run_drone(drone_id):
    # On the first run, copy the initial metadata to the test directory
    
    with open(f"DRONES/{drone_id}.json", "r") as f:
        data = json.load(f)
    with open(f"DRONES/TEST/{drone_id}.json", "w") as f:
        json.dump(data, f, indent=2)
    
    # Loop that simulates drone life
    while True:
        # Simulater battery drain
        if drone_battery(drone_id):
            return

        # TODO?: Simulate position
        # TODO?: Simulate velocity
        await asyncio.sleep(2)  # Simulate battery drain every minute
    
