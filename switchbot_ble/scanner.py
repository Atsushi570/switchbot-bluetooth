import asyncio

from bleak import BleakScanner
from bleak.backends.device import BLEDevice
from bleak.backends.scanner import AdvertisementData

SWITCHBOT_SVC_UUID = "cba20d00-224d-11e6-9fb8-0002a5d5c51b"
SWITCHBOT_AD_SVC_UUID = "0000fd3d-0000-1000-8000-00805f9b34fb"
SWITCHBOT_COMPANY_ID = 0x0969

# Device type byte (Byte 0, bit[6:0] of service data)
DEVICE_TYPE_BOT = 0x48  # 'H' — WoHand (Bot)

DEVICE_TYPE_NAMES = {
    0x48: "Bot",
    0x54: "Meter",
    0x63: "Curtain",
    0x73: "MotionSensor",
    0x64: "ContactSensor",
    0x75: "ColorBulb",
    0x76: "Humidifier",
    0x78: "PlugMini",
}


def _get_switchbot_service_data(adv: AdvertisementData) -> bytes | None:
    """Extract SwitchBot service data from advertisement."""
    if not adv.service_data:
        return None
    # Try the advertisement service UUID first (commonly seen on macOS)
    data = adv.service_data.get(SWITCHBOT_AD_SVC_UUID)
    if data is not None:
        return data
    # Fall back to the main SwitchBot service UUID
    return adv.service_data.get(SWITCHBOT_SVC_UUID)


def _get_device_type(adv: AdvertisementData) -> int | None:
    """Get the SwitchBot device type from service data byte 0, bit[6:0]."""
    svc_data = _get_switchbot_service_data(adv)
    if svc_data and len(svc_data) >= 1:
        return svc_data[0] & 0x7F
    return None


def _get_device_type_name(adv: AdvertisementData) -> str:
    """Get human-readable device type name."""
    dev_type = _get_device_type(adv)
    if dev_type is None:
        return "Unknown"
    return DEVICE_TYPE_NAMES.get(dev_type, f"0x{dev_type:02x}")


def _is_switchbot(adv: AdvertisementData) -> bool:
    """Check if a discovered device is any SwitchBot device."""
    if _get_switchbot_service_data(adv) is not None:
        return True
    if adv.manufacturer_data and SWITCHBOT_COMPANY_ID in adv.manufacturer_data:
        return True
    svc_uuids = adv.service_uuids or []
    if SWITCHBOT_SVC_UUID in svc_uuids or SWITCHBOT_AD_SVC_UUID in svc_uuids:
        return True
    return False


def _is_switchbot_bot(adv: AdvertisementData) -> bool:
    """Check if a discovered device is specifically a SwitchBot Bot."""
    return _get_device_type(adv) == DEVICE_TYPE_BOT


async def scan_devices(
    timeout: float = 5.0, bot_only: bool = True
) -> list[tuple[BLEDevice, AdvertisementData]]:
    """Scan for nearby SwitchBot devices via BLE.

    Args:
        timeout: Scan duration in seconds.
        bot_only: If True, only return Bot devices. If False, return all SwitchBot devices.

    Returns a list of (BLEDevice, AdvertisementData) tuples.
    """
    found: dict[str, tuple[BLEDevice, AdvertisementData]] = {}

    def _detection_callback(device: BLEDevice, adv: AdvertisementData) -> None:
        if not _is_switchbot(adv):
            return
        if bot_only and not _is_switchbot_bot(adv):
            return
        found[device.address] = (device, adv)

    scanner = BleakScanner(detection_callback=_detection_callback)
    await scanner.start()
    await asyncio.sleep(timeout)
    await scanner.stop()
    return list(found.values())


async def scan_all_devices(
    timeout: float = 5.0,
) -> list[tuple[BLEDevice, AdvertisementData]]:
    """Scan for ALL nearby BLE devices (for debugging)."""
    found: dict[str, tuple[BLEDevice, AdvertisementData]] = {}

    def _detection_callback(device: BLEDevice, adv: AdvertisementData) -> None:
        found[device.address] = (device, adv)

    scanner = BleakScanner(detection_callback=_detection_callback)
    await scanner.start()
    await asyncio.sleep(timeout)
    await scanner.stop()
    return list(found.values())


def _format_device(device: BLEDevice, adv: AdvertisementData, verbose: bool = False) -> str:
    """Format a device for display."""
    lines = []
    name = device.name or adv.local_name or "Unknown"
    dev_type = _get_device_type_name(adv)
    lines.append(f"  Name:    {name}")
    lines.append(f"  Address: {device.address}")
    lines.append(f"  RSSI:    {adv.rssi}")
    lines.append(f"  Type:    {dev_type}")
    if verbose:
        if adv.service_uuids:
            lines.append(f"  UUIDs:   {adv.service_uuids}")
        if adv.service_data:
            svc = {k: v.hex() for k, v in adv.service_data.items()}
            lines.append(f"  SvcData: {svc}")
        if adv.manufacturer_data:
            mfr = {f"0x{k:04x}": v.hex() for k, v in adv.manufacturer_data.items()}
            lines.append(f"  MfrData: {mfr}")
    return "\n".join(lines)


async def print_devices(timeout: float = 5.0) -> None:
    """Scan and print discovered SwitchBot Bot devices."""
    print(f"Scanning for SwitchBot Bot devices ({timeout}s)...")
    results = await scan_devices(timeout=timeout, bot_only=True)
    if not results:
        print("No SwitchBot Bot devices found.")
        print("Hint: run 'scan-all' to see all BLE devices, or 'scan --all' for all SwitchBot devices.")
        return
    print(f"Found {len(results)} Bot device(s):\n")
    for device, adv in results:
        print(_format_device(device, adv))
        print()


async def print_all_switchbot_devices(timeout: float = 5.0) -> None:
    """Scan and print ALL SwitchBot devices (not just Bot)."""
    print(f"Scanning for all SwitchBot devices ({timeout}s)...")
    results = await scan_devices(timeout=timeout, bot_only=False)
    if not results:
        print("No SwitchBot devices found.")
        return
    print(f"Found {len(results)} SwitchBot device(s):\n")
    for device, adv in results:
        print(_format_device(device, adv, verbose=True))
        print()


async def print_all_devices(timeout: float = 5.0) -> None:
    """Scan and print ALL BLE devices (for debugging)."""
    print(f"Scanning ALL BLE devices ({timeout}s)...")
    results = await scan_all_devices(timeout=timeout)
    if not results:
        print("No BLE devices found.")
        return
    print(f"Found {len(results)} device(s):\n")
    for device, adv in results:
        print(_format_device(device, adv, verbose=True))
        print()
