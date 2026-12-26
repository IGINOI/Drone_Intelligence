import argparse
import asyncio
import json
from CODE.NETWORK import select_admin
from CODE.TASK_DECOMPOSITION.distribute_task import distribute_task
from CODE.SIMULATION.simulation import run_drone



async def main(drone_id):
    
    async with asyncio.TaskGroup() as tg:
        services = [
            tg.create_task(select_admin(f"id_{drone_id}")),
            tg.create_task(distribute_task()),
        ]

        await run_drone(f"id_{drone_id}")  # Returns when the simulated battery is empty

        for task in services:
            task.cancel()

    
    


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Drone Intelligence System")
    parser.add_argument("-d", "--drone", type=int, help="Specify the drone ID to run the code on")
    args = parser.parse_args()
    
    
    asyncio.run(main(args.drone))