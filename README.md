# switchbot-bluetooth

MacBook から SwitchBot Bot を Bluetooth (BLE) で直接操作する CLI ツール。Hub 不要。

## セットアップ

```bash
uv sync
```

Python 3.10+ / [uv](https://docs.astral.sh/uv/) が必要。

## 使い方

### デバイスを探す

```bash
uv run python main.py scan
```

### デバイスを登録する

スキャンで見つけたアドレスに名前を付けて保存（`~/.config/switchbot-ble/devices.json`）。

```bash
uv run python main.py register living <address>
```

### 操作する

```bash
uv run python main.py press living   # ボタン押下
uv run python main.py on living      # オン
uv run python main.py off living     # オフ
```

名前の代わりにアドレスを直接指定することもできる。

### その他

```bash
uv run python main.py list           # 登録済みデバイス一覧
uv run python main.py remove living  # 登録解除
uv run python main.py scan --all     # Bot以外のSwitchBotデバイスも表示
uv run python main.py scan-all       # 全BLEデバイスを表示（デバッグ用）
```
