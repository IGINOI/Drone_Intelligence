from pathlib import Path



# NETWORK CONFIGURATION CONSTANTS
TCP_DATA_PORT_BASE = 5000
DISCOVERY_PORT = 37020

# TIMING CONSTANTS
BATTERY_DRAIN_INTERVAL = 2
HEARTBEAT_INTERVAL = 1
PEER_TIMEOUT = 3

# BASE STATION
BS_ID = 0


# PATHS CREATION
PROJECT_ROOT = Path(__file__).resolve().parents[1]

DRONES_DIR = PROJECT_ROOT / "DRONES"
DRONE_TEST_DIR = DRONES_DIR / "TEST"
METADATA_TEST_DIR = PROJECT_ROOT / "DATA" / "TEST"

def drone_profile_path(drone_id: int) -> Path:
    return DRONE_TEST_DIR / f"id_{drone_id}.json"

def metadata_snapshot_path(drone_id: str) -> Path:
    return METADATA_TEST_DIR / f"metadata_test_id_{drone_id}.json"