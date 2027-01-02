import asyncio
import json
import socket
import time
import uuid

from ..config import DISCOVERY_PORT, HEARTBEAT_INTERVAL, PEER_TIMEOUT
from ..config import drone_profile_path, metadata_snapshot_path



###
# SET UP files for networking
###
def set_up_files(drone_id):
    # Read drone affordances
    with open(drone_profile_path(drone_id), "r") as f:
        my_record = json.load(f)        
        records = {drone_id: my_record}

    # Copy drone affordance to metadata snapshot
    with open(metadata_snapshot_path(drone_id), "w") as f:
        json.dump(records, f, indent=2)

    return records



###
# TPC connection to exchange drone profiles
###
async def receive_profile(reader, writer, drone_id, peers, records, check_admin):
    """
    Receives a drone profile from a peer and updates the records.
    Args:
        reader (asyncio.StreamReader): The stream reader for the TCP connection.
        writer (asyncio.StreamWriter): The stream writer for the TCP connection.
        drone_id (str): The unique identifier for the current drone.
        peers (dict): A dictionary of discovered peers.
        records (dict): A dictionary of drone profiles.
        check_admin (asyncio.Event): An event that signals when to check for admin election.
    """
    try:
        line = await asyncio.wait_for(reader.readline(), timeout=3)
        message = json.loads(line.decode("utf-8"))

        if message.get("type") != "DRONE_INFO":
            raise ValueError("Unexpected TCP message type")

        peer_id = message.get("drone_id")
        record = message.get("record")
        if not isinstance(peer_id, int) or not isinstance(record, dict):
            raise ValueError("Invalid drone profile")

        new_peer = peer_id not in records

        record["metadata"]["myself"] = False
        records[peer_id] = record
        print(f"TCP > RECEIVED profile from: {peer_id}")
        with open(metadata_snapshot_path(drone_id), "w") as f:
            json.dump(records, f, indent=2)

        # If peer_id is new, notify the admin election process
        if new_peer:
            # Send to everyone, apart from the new one, the new profile
            peers_to_notify = {pid: info for pid, info in peers.items() if pid != peer_id}
            await elect_new_admin(peers_to_notify, drone_id, records, check_admin)

        
    finally:
        writer.close()
        await writer.wait_closed()

async def send_profile(ip, port, peer_id, drone_id, own_record):
    """
    Sends the drone profile to a peer over TCP.
    Args:
        ip (str): The IP address of the peer.
        port (int): The TCP port of the peer.
        peer_id (str): The unique identifier for the peer drone.
        drone_id (str): The unique identifier for the current drone.
        own_record (dict): The current drone's profile to send.
    """
    _, writer = await asyncio.wait_for(
        asyncio.open_connection(ip, port),
        timeout=3,
    )
    try:
        message = {
            "type": "DRONE_INFO",
            "drone_id": drone_id,
            "record": own_record,
        }
        writer.write((json.dumps(message) + "\n").encode("utf-8"))
        print(f"TCP > SENT profile to: {peer_id}")
        await writer.drain()
    finally:
        writer.close()
        await writer.wait_closed()

async def share_info(peers, drone_id, records):
    """
    Shares the current drone's profile with all discovered peers.
    Args:
        peers (dict): A dictionary of discovered peers.
        drone_id (str): The unique identifier for the current drone.
        records (dict): A dictionary of drone profiles.
    """
    # Read updated own_record 
    with open(drone_profile_path(drone_id), "r") as f:
        own_record = json.load(f)
    records[drone_id] = own_record
    with open(metadata_snapshot_path(drone_id), "w") as f:
        json.dump(records, f, indent=2)
    # Since a new peer id discovered we need to send our information to everybody again
    for pid, info in peers.items():
        try:
            await send_profile(info["ip"], info["port"], pid, drone_id, own_record)
        except (ConnectionError, TimeoutError, OSError) as e:
            print(f"TCP > ERROR sending profile to {pid}: {e}")

async def elect_new_admin(peers, drone_id, records, check_admin):
    """
    Shares the profile drone with the others and notifies the admin election process
    Args:
        peers (dict): A dictionary of discovered peers.
        drone_id (str): The unique identifier for the current drone.
        records (dict): A dictionary of drone profiles.
        check_admin (asyncio.Event): An event to signal the admin election process.
    """
    # Read peer profiles
    await share_info(peers, drone_id, records)
    # Notify the admin election process that a peer has been lost
    check_admin.set()



###
# UDP beaconing and discovery
###
def make_broadcast_socket() -> socket.socket:
    """
    Creates a UDP socket for broadcasting and receiving discovery messages.
    Returns:
        socket.socket: A configured UDP socket for broadcasting and receiving.
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    sock.bind(("", DISCOVERY_PORT))
    sock.setblocking(False)
    return sock


async def beacon_loop(sock: socket.socket, drone_id: str, data_port: int, peers: dict):
    """
    Periodically broadcasts a beacon message to announce the drone's presence.
    Args:
        sock (socket.socket): The UDP socket for broadcasting.
        drone_id (str): The unique identifier for the current drone.
        data_port (int): The TCP port for receiving profiles from peers.
        peers (dict): A dictionary of discovered peers.
    """
    loop = asyncio.get_running_loop()
    while True:
        payload = json.dumps({
            "type": "BEACON",
            "drone_id": drone_id,
            "data_port": data_port,
        }).encode("utf-8")
        # Broadcast to local subnet (or use a multicast group like 239.255.42.99)
        await loop.sock_sendto(sock, payload, ("<broadcast>", DISCOVERY_PORT))
        await asyncio.sleep(HEARTBEAT_INTERVAL)


async def listen_loop(sock: socket.socket, drone_id: str, peers: dict, records: dict):
    """
    Listens for incoming beacon messages and updates the list of discovered peers.
    Args:
        sock (socket.socket): The UDP socket for receiving beacon messages.
        drone_id (str): The unique identifier for the current drone.
        peers (dict): A dictionary of discovered peers.
        records (dict): A dictionary of drone profiles.
    """
    loop = asyncio.get_running_loop()
    while True:
        data, addr = await loop.sock_recvfrom(sock, 4096)
        msg = json.loads(data.decode("utf-8"))

        if msg.get("type") != "BEACON":
            continue

        peer_id = msg.get("drone_id")
        if peer_id == drone_id:
            continue

        ip = addr[0]
        data_port = msg.get("data_port")
        is_new = peer_id not in peers

        peers[peer_id] = {
            "ip": ip,
            "port": data_port,
            "last_seen": time.monotonic(),
        }

        if is_new:
            print(f"UDP > DISCOVERED: {peer_id}")
            with open(drone_profile_path(drone_id), "r") as f:
                my_record = json.load(f)
            
            await send_profile(ip, data_port, peer_id, drone_id, my_record)


async def prune_loop(drone_id: str, peers: dict, records: dict, check_admin: asyncio.Event):
    """
    Periodically checks for stale peers and removes them from the list of discovered peers.
    Args:
        drone_id (str): The unique identifier for the current drone.
        peers (dict): A dictionary of discovered peers.
        records (dict): A dictionary of drone profiles.
        check_admin (asyncio.Event): An event to signal the admin election process.
    """
    while True:
        now = time.monotonic()
        stale = [pid for pid, info in peers.items() if now - info["last_seen"] > PEER_TIMEOUT]
        for pid in stale:
            del peers[pid]
            print(f"UDP > LOST: {pid}")
            with open(metadata_snapshot_path(drone_id), "w") as f:
                #remove the lost peer from own_record
                records.pop(pid, None)
                json.dump(records, f, indent=2)
            await elect_new_admin(peers, drone_id, records, check_admin)
        await asyncio.sleep(HEARTBEAT_INTERVAL)


###
# Main entry point
###
async def network_discovery(data_port: int = 5000, drone_id: str = None, check_admin: asyncio.Event = None):
    """
    Discovers the network of drones and manages the exchange of drone profiles.
    Args:
        data_port (int): The TCP port for receiving profiles from peers.
        drone_id (str): The unique identifier for the current drone.
        check_admin (asyncio.Event): An event that signals when to check for admin election.
    """
    # Derive from MAC/hostname in real hardware; uuid4 is fine for local multi-terminal tests
    # drone_id = f"{socket.gethostname()}-{uuid.uuid4().hex[:6]}"
    sock = make_broadcast_socket()
    peers = {}
        
    
    # Create a record of drones' metadata/affordances
    records = set_up_files(drone_id)


    # Start the TCP server to receive profiles from peers
    server = await asyncio.start_server(
        lambda reader, writer: receive_profile(reader, writer, drone_id, peers, records, check_admin),
        host="0.0.0.0",
        port=data_port,
        limit=64 * 1024,
    )
     # Start beaconing, listening, and pruning loops concurrently
    async with server:
        await asyncio.gather(
            beacon_loop(sock, drone_id, data_port, peers),
            listen_loop(sock, drone_id, peers, records),
            prune_loop(drone_id, peers, records, check_admin),
        )