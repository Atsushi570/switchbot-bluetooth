import json
from pathlib import Path

DEFAULT_CONFIG_PATH = Path("~/.config/switchbot-ble/devices.json").expanduser()


def _ensure_config_dir() -> None:
    DEFAULT_CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)


def load_devices() -> dict[str, str]:
    """Load saved devices. Returns {name: address} dict."""
    if not DEFAULT_CONFIG_PATH.exists():
        return {}
    return json.loads(DEFAULT_CONFIG_PATH.read_text())


def save_device(name: str, address: str) -> None:
    """Save a device with a name."""
    _ensure_config_dir()
    devices = load_devices()
    devices[name] = address
    DEFAULT_CONFIG_PATH.write_text(json.dumps(devices, indent=2) + "\n")


def remove_device(name: str) -> bool:
    """Remove a saved device by name. Returns True if it existed."""
    devices = load_devices()
    if name not in devices:
        return False
    del devices[name]
    _ensure_config_dir()
    DEFAULT_CONFIG_PATH.write_text(json.dumps(devices, indent=2) + "\n")
    return True


def resolve_address(name_or_address: str) -> str:
    """Resolve a device name to its address, or return as-is if not found."""
    devices = load_devices()
    return devices.get(name_or_address, name_or_address)
