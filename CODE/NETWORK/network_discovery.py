import asyncio
import json
import socket
import time
import uuid

DISCOVERY_PORT = 37020
HEARTBEAT_INTERVAL = 1.5
PEER_TIMEOUT = 6.0

test_path = "DATA/TEST/metadata_test"

###
# TPC connection to exchange drone profiles
###
async def receive_profile(reader, writer, drone_id, records, check_admin):
    try:
        line = await asyncio.wait_for(reader.readline(), timeout=3)
        message = json.loads(line.decode("utf-8"))

        if message.get("type") != "DRONE_INFO":
            raise ValueError("Unexpected TCP message type")

        peer_id = message.get("drone_id")
        record = message.get("record")
        if not isinstance(peer_id, str) or not isinstance(record, dict):
            raise ValueError("Invalid drone profile")

        records[peer_id] = record
        print(f"TCP > RECEIVED profile from: {peer_id}")
        with open(f"{test_path}_{drone_id}.json", "w") as f:
            json.dump(records, f, indent=2)
        check_admin.set()  # Notify the admin election process that a new profile has been received

        
    finally:
        writer.close()
        await writer.wait_closed()

async def send_profile(ip, port, peer_id, drone_id, own_record):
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


###
# UDP beaconing and discovery
###
def make_broadcast_socket() -> socket.socket:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    sock.bind(("", DISCOVERY_PORT))
    sock.setblocking(False)
    return sock


async def beacon_loop(sock: socket.socket, drone_id: str, data_port: int, peers: dict):
    loop = asyncio.get_running_loop()
    while True:
        payload = json.dumps({
            "type": "BEACON",
            "drone_id": drone_id,
            "data_port": data_port,
            "peers": list(peers.keys()),
            "ts": time.time(),
        }).encode("utf-8")
        # Broadcast to local subnet (or use a multicast group like 239.255.42.99)
        await loop.sock_sendto(sock, payload, ("<broadcast>", DISCOVERY_PORT))
        await asyncio.sleep(HEARTBEAT_INTERVAL)


async def listen_loop(sock: socket.socket, drone_id: str, peers: dict, own_record: dict):
    loop = asyncio.get_running_loop()
    while True:
        data, addr = await loop.sock_recvfrom(sock, 4096)
        try:
            msg = json.loads(data.decode("utf-8"))
        except Exception:
            continue

        peer_id = msg.get("drone_id")
        if not peer_id or peer_id == drone_id:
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
            await send_profile(ip, data_port, peer_id, drone_id, own_record)


async def prune_loop(drone_id: str, peers: dict, records: dict, check_admin: asyncio.Event):
    while True:
        now = time.monotonic()
        stale = [pid for pid, info in peers.items() if now - info["last_seen"] > PEER_TIMEOUT]
        for pid in stale:
            del peers[pid]
            print(f"UDP > LOST: {pid}")
            with open(f"{test_path}_{drone_id}.json", "w") as f:
                #remove the lost peer from own_record
                records.pop(pid, None)
                json.dump(records, f, indent=2)
                check_admin.set()  # Notify the admin election process that a peer has been lost
        await asyncio.sleep(1.0)


###
# Main entry point
###
async def network_discovery(data_port: int = 5000, drone_id: str = None, check_admin: asyncio.Event = None):
    # Derive from MAC/hostname in real hardware; uuid4 is fine for local multi-terminal tests
    # drone_id = f"{socket.gethostname()}-{uuid.uuid4().hex[:6]}"
    peers = {}
    sock = make_broadcast_socket()

    # Read the json file and create the record to be sent to other drones when they join the network.
    # re-run the code to update the record with new affordances and metadata.
    
    with open(f"DRONES/TEST/{drone_id}.json", "r") as f:
        own_record = json.load(f)
          # Keep IDs as strings consistently
        
        records = {drone_id: own_record}

    # Insert the own_record into the records dictionary and save it to the json file
    with open(f"{test_path}_{drone_id}.json", "w") as f:
        json.dump(records, f, indent=2)

    server = await asyncio.start_server(
        lambda reader, writer: receive_profile(reader, writer, drone_id, records, check_admin),
        host="0.0.0.0",
        port=data_port,
        limit=64 * 1024,
    )

    async with server:
        await asyncio.gather(
            beacon_loop(sock, drone_id, data_port, peers),
            listen_loop(sock, drone_id, peers, own_record),
            prune_loop(drone_id, peers, records, check_admin),
        )