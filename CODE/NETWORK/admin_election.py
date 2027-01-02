import asyncio
import json
from CODE.NETWORK.network_discovery import share_info
from CODE.config import PEER_TIMEOUT, BS_ID
from CODE.config import metadata_snapshot_path

async def elect_admin(drone_id: int, check_admin: asyncio.Event):
    """
    Elects the admin and updates the metadata file.
    Args:
        drone_id (int): The ID of the current drone.
        check_admin (asyncio.Event): An event that signals when to check for admin election.
    """
    peer_ids = []

    while True:
        # Wait for the network discovery to complete and the check_admin event to be set
        await check_admin.wait()
        check_admin.clear()

        # Wait to ensure all drones have shared their profiles
        await asyncio.sleep(PEER_TIMEOUT)
        
        # Read peer profiles
        with open(metadata_snapshot_path(drone_id), "r") as f:
            data = json.load(f)
        peer_ids = list(data.keys())

        # Select a drone based on different parameters: battery level, computational capabilities
        elegible_peers = []
        for peer_id in peer_ids:
            if int(peer_id) == BS_ID:
                continue
            if data[peer_id]["affordances"]["static"]["comp_capability"] == True:
                elegible_peers.append(peer_id)

        if not elegible_peers:
            print("ADM > No eligible peers found for admin election.")
            continue

        id_longer_life = max(elegible_peers, key=lambda peer_id: data[peer_id]["affordances"]["dynamic"]["est_remining_min"])
        
        # Elect the drone with the longest remaining life as the admin
        with open(metadata_snapshot_path(drone_id), "w") as f:
            data[id_longer_life]["metadata"]["admin"] = True
            json.dump(data, f, indent=2)
        
        print(f"ADM > Admin: {id_longer_life}")
        
        