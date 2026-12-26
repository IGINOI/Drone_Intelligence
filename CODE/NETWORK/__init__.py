import asyncio
from .admin_election import elect_admin
from .network_discovery import network_discovery


async def select_admin(drone_id):
    check_admin = asyncio.Event()

    await asyncio.gather(
        # Discover the drones and everything
        network_discovery(
            data_port = 5000 + drone_id, 
            drone_id=drone_id,
            check_admin=check_admin
        ),
        
        # Elect admin between drones in the network
        elect_admin(drone_id, check_admin)
    )
    


__all__ = ["select_admin"]