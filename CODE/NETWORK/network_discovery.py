import asyncio
import json
import socket
import time
import uuid

DISCOVERY_PORT = 37020
HEARTBEAT_INTERVAL = 1.5
PEER_TIMEOUT = 6.0


def make_broadcast_socket() -> socket.socket:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    sock.bind(("", DISCOVERY_PORT))
    sock.setblocking(False)
    return sock


async def beacon_loop(sock: socket.socket, node_id: str, data_port: int, peers: dict):
    loop = asyncio.get_running_loop()
    while True:
        payload = json.dumps({
            "type": "BEACON",
            "node_id": node_id,
            "data_port": data_port,
            "peers": list(peers.keys()),
            "ts": time.time(),
        }).encode("utf-8")
        # Broadcast to local subnet (or use a multicast group like 239.255.42.99)
        await loop.sock_sendto(sock, payload, ("<broadcast>", DISCOVERY_PORT))
        await asyncio.sleep(HEARTBEAT_INTERVAL)


async def listen_loop(sock: socket.socket, node_id: str, peers: dict):
    loop = asyncio.get_running_loop()
    while True:
        data, addr = await loop.sock_recvfrom(sock, 4096)
        try:
            msg = json.loads(data.decode("utf-8"))
        except Exception:
            continue

        peer_id = msg.get("node_id")
        if not peer_id or peer_id == node_id:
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
            print(f"[{node_id}] JOINED peer {peer_id} at {ip}:{data_port}")


async def prune_loop(node_id: str, peers: dict):
    while True:
        now = time.monotonic()
        stale = [pid for pid, info in peers.items() if now - info["last_seen"] > PEER_TIMEOUT]
        for pid in stale:
            del peers[pid]
            print(f"[{node_id}] LOST peer {pid}")
        await asyncio.sleep(1.0)



async def network_discovery(data_port: int = 5000, node_id: int = None):
    # Derive from MAC/hostname in real hardware; uuid4 is fine for local multi-terminal tests
    #node_id = f"{socket.gethostname()}-{uuid.uuid4().hex[:6]}"
    peers = {}
    sock = make_broadcast_socket()

    print(f"[{node_id}] Starting discovery on UDP/{DISCOVERY_PORT}")
    await asyncio.gather(
        beacon_loop(sock, node_id, data_port, peers),
        listen_loop(sock, node_id, peers),
        prune_loop(node_id, peers),
    )