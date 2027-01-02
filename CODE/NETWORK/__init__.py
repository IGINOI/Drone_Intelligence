import asyncio
from .admin_election import elect_admin
from .network_discovery import network_discovery
from ..config import TCP_DATA_PORT_BASE

async def select_admin(drone_id: int):
    """
    Entry point for the drone to discover the network and elect an admin.
    Args:
        drone_id (int): The ID of the drone to run the code on.
    """
    check_admin = asyncio.Event()

    await asyncio.gather(
        # Discover the network and the drones in it
        network_discovery(
            data_port = TCP_DATA_PORT_BASE + drone_id, 
            drone_id = drone_id, 
            check_admin = check_admin
        ),
        
        # Elect admin between drones in the network
        elect_admin(drone_id, check_admin)
    )
    


__all__ = ["select_admin"]