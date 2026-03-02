import asyncio

from bleak import BleakClient

SWITCHBOT_SERVICE_UUID = "cba20d00-224d-11e6-9fb8-0002a5d5c51b"
TX_CHAR_UUID = "cba20002-224d-11e6-9fb8-0002a5d5c51b"
RX_CHAR_UUID = "cba20003-224d-11e6-9fb8-0002a5d5c51b"

CMD_PRESS = bytes([0x57, 0x01, 0x00])
CMD_ON = bytes([0x57, 0x01, 0x01])
CMD_OFF = bytes([0x57, 0x01, 0x02])


class SwitchBotBot:
    """Control a SwitchBot Bot device over BLE."""

    def __init__(self, address: str) -> None:
        self.address = address

    async def _send_command(self, command: bytes) -> bool:
        """Connect to the device, send a command, and verify the response.

        Returns True if the device acknowledges with status 0x01.
        """
        response_event = asyncio.Event()
        success = False

        def _on_notify(_sender: int, data: bytearray) -> None:
            nonlocal success
            if len(data) >= 1 and data[0] == 0x01:
                success = True
            response_event.set()

        async with BleakClient(self.address) as client:
            await client.start_notify(RX_CHAR_UUID, _on_notify)
            await client.write_gatt_char(TX_CHAR_UUID, command, response=True)
            try:
                await asyncio.wait_for(response_event.wait(), timeout=5.0)
            except TimeoutError:
                pass
            await client.stop_notify(RX_CHAR_UUID)

        return success

    async def press(self) -> bool:
        """Send a press command to the Bot."""
        return await self._send_command(CMD_PRESS)

    async def turn_on(self) -> bool:
        """Send a turn-on command to the Bot."""
        return await self._send_command(CMD_ON)

    async def turn_off(self) -> bool:
        """Send a turn-off command to the Bot."""
        return await self._send_command(CMD_OFF)
