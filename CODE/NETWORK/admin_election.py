import json


async def elect_admin(drone_id, check_admin):
    peer_ids = []

    while True:
        # Wait for the network discovery to complete and the check_admin event to be set
        await check_admin.wait()
        check_admin.clear()

        # Start admin election
        with open(f"DATA/TEST/metadata_test_id_{drone_id}.json", "r") as f:
            data = json.load(f)
        
        new_peer_ids = list(data.keys())

        # If new costellation is detected
        if new_peer_ids != peer_ids:
            peer_ids = new_peer_ids

            # Find the drone with the longest remaining life
            id_longer_life = max(peer_ids, key=lambda peer_id: data[peer_id]["affordances"]["dynamic"]["est_remining_min"])
            print(f"ADM > Admin: {id_longer_life}")
            # Elect the drone with the longest remaining life as the admin
            with open(f"DATA/TEST/metadata_test_id_{drone_id}.json", "w") as f:
                data[id_longer_life]["metadata"]["admin"] = True
                
                json.dump(data, f, indent=2)
        
        