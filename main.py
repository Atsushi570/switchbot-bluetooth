import argparse
import asyncio
import sys

from switchbot_ble.bot import SwitchBotBot
from switchbot_ble.config import load_devices, remove_device, resolve_address, save_device
from switchbot_ble.scanner import print_all_devices, print_all_switchbot_devices, print_devices


async def cmd_scan(args: argparse.Namespace) -> None:
    if args.all:
        await print_all_switchbot_devices(timeout=args.timeout)
    else:
        await print_devices(timeout=args.timeout)


async def cmd_scan_all(args: argparse.Namespace) -> None:
    await print_all_devices(timeout=args.timeout)


def cmd_register(args: argparse.Namespace) -> None:
    save_device(args.name, args.address)
    print(f"Saved '{args.name}' -> {args.address}")


def cmd_remove(args: argparse.Namespace) -> None:
    if remove_device(args.name):
        print(f"Removed '{args.name}'")
    else:
        print(f"Device '{args.name}' not found")
        sys.exit(1)


def cmd_list(args: argparse.Namespace) -> None:
    devices = load_devices()
    if not devices:
        print("No saved devices. Use 'register <name> <address>' to add one.")
        return
    for name, address in devices.items():
        print(f"  {name}: {address}")


async def cmd_press(args: argparse.Namespace) -> None:
    address = resolve_address(args.device)
    bot = SwitchBotBot(address)
    print(f"Sending press command to {address}...")
    ok = await bot.press()
    print("OK" if ok else "Failed")
    sys.exit(0 if ok else 1)


async def cmd_on(args: argparse.Namespace) -> None:
    address = resolve_address(args.device)
    bot = SwitchBotBot(address)
    print(f"Sending turn-on command to {address}...")
    ok = await bot.turn_on()
    print("OK" if ok else "Failed")
    sys.exit(0 if ok else 1)


async def cmd_off(args: argparse.Namespace) -> None:
    address = resolve_address(args.device)
    bot = SwitchBotBot(address)
    print(f"Sending turn-off command to {address}...")
    ok = await bot.turn_off()
    print("OK" if ok else "Failed")
    sys.exit(0 if ok else 1)


def main() -> None:
    parser = argparse.ArgumentParser(description="SwitchBot BLE controller")
    sub = parser.add_subparsers(dest="command", required=True)

    # scan
    scan_p = sub.add_parser("scan", help="Scan for nearby SwitchBot devices")
    scan_p.add_argument("--timeout", type=float, default=5.0, help="Scan duration in seconds")
    scan_p.add_argument("--all", action="store_true", help="Show all SwitchBot devices, not just Bot")
    scan_p.set_defaults(func=cmd_scan)

    # scan-all (debug)
    scan_all_p = sub.add_parser("scan-all", help="Scan ALL BLE devices (debug)")
    scan_all_p.add_argument("--timeout", type=float, default=5.0, help="Scan duration in seconds")
    scan_all_p.set_defaults(func=cmd_scan_all)

    # register
    reg_p = sub.add_parser("register", help="Save a device with a name")
    reg_p.add_argument("name", help="Name for the device (e.g. 'living')")
    reg_p.add_argument("address", help="BLE address from scan")
    reg_p.set_defaults(func=cmd_register)

    # remove
    rm_p = sub.add_parser("remove", help="Remove a saved device")
    rm_p.add_argument("name", help="Name of the device to remove")
    rm_p.set_defaults(func=cmd_remove)

    # list
    list_p = sub.add_parser("list", help="List saved devices")
    list_p.set_defaults(func=cmd_list)

    # press / on / off
    press_p = sub.add_parser("press", help="Press the SwitchBot button")
    press_p.add_argument("device", help="Device name or BLE address")
    press_p.set_defaults(func=cmd_press)

    on_p = sub.add_parser("on", help="Turn on the SwitchBot")
    on_p.add_argument("device", help="Device name or BLE address")
    on_p.set_defaults(func=cmd_on)

    off_p = sub.add_parser("off", help="Turn off the SwitchBot")
    off_p.add_argument("device", help="Device name or BLE address")
    off_p.set_defaults(func=cmd_off)

    args = parser.parse_args()
    func = args.func
    if asyncio.iscoroutinefunction(func):
        asyncio.run(func(args))
    else:
        func(args)


if __name__ == "__main__":
    main()
