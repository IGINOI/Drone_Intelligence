import argparse
import asyncio
import json
from CODE.NETWORK import select_admin
from CODE.TASK_DECOMPOSITION.distribute_task import distribute_task
from CODE.SIMULATION.simulation import setup_drone, run_drone



async def main(drone_id):
    """
    Main function to run the drone simulation.
    Args:
        drone_id (int): The ID of the drone to run the simulation for.
    """
    async with asyncio.TaskGroup() as tg:

        setup_drone(drone_id)

        services = [
            tg.create_task(select_admin(drone_id)),
            tg.create_task(distribute_task()),
        ]

        # Returns when drone battery is empty
        await run_drone(drone_id)

        for task in services:
            task.cancel()

    
    


if __name__ == "__main__":
    """
    Entry point for the drone simulation script.
    """
    parser = argparse.ArgumentParser(description="Drone Intelligence System")
    parser.add_argument("-d", "--drone", type=int, help="Specify the drone ID to run the code on")
    args = parser.parse_args()
    
    
    asyncio.run(main(args.drone))