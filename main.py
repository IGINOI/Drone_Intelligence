import argparse
import asyncio
from CODE.NETWORK import select_admin
from CODE.TASK_DECOMPOSITION.distribute_task import distribute_task


async def main(drone_id):
    await asyncio.gather(
        # Network discovery and admin election
        select_admin(drone_id),
        # Task subdivision and distribution among drones
        distribute_task()
    )

    
    


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Drone Intelligence System")
    parser.add_argument("-d", "--drone", type=int, help="Specify the drone ID to run the code on")
    args = parser.parse_args()
    
    
    asyncio.run(main(args.drone))