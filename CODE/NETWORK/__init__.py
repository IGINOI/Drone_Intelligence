import asyncio
from .admin_election import elect_admin
from .network_discovery import network_discovery


def select_admin(drone_id):
    # Discover the drones and everything
    asyncio.run(network_discovery(data_port=5000+drone_id, drone_id=drone_id))
    
    # TODO: select the admin node
    elect_admin()


__all__ = ["select_admin"]