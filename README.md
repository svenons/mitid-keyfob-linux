# MitID chip over Bluetooth on Linux

Use the Danish MitID chip (the key fob with a button, USB cable, NFC and Bluetooth) **over Bluetooth** on a Linux
computer.

MitID supports the chip's Bluetooth only on some platforms, and Linux browsers (Chrome, Firefox) only talk to
security keys plugged in by USB. The chip itself is a standard Bluetooth security key, though. This small bridge
connects to it over Bluetooth and shows it to the browser as a USB security key, so MitID logins work without the
cable.

Unofficial. Not made by or affiliated with MitID or the Danish Agency for Digital Government. It only relays
messages between your browser and your own chip; it doesn't change or read anything inside them.

## How it works

- Linux can create a pretend USB device in software (`/dev/uhid`). The bridge creates one that looks like a
  standard USB security key.
- When the browser sends it a request, the bridge passes it to the chip over Bluetooth LE and sends the chip's
  answer back.
- The chip offers only the older security-key protocol (U2F) over Bluetooth, not FIDO2. MitID works with that.

## Requirements

- Linux with BlueZ and systemd (tested on Ubuntu with BlueZ 5.85).
- Python 3 with `python3-dbus` and `python3-gi` (installed by default on Ubuntu and Fedora desktops):
  `sudo apt install python3-dbus python3-gi`.
- Root, once, to install the service. The bridge runs as root because creating a USB device needs it.
- A udev that tags security keys for the logged-in user (`60-fido-id.rules`, part of systemd). Snap Firefox picks
  up the same tag.

## Pair the chip

The chip asks for a **6-digit passkey** when pairing; it comes with the chip. GNOME's Bluetooth settings may fail
here without asking for it, so pair from a terminal:

```
bluetoothctl
```

Put the chip in pairing mode, then in `bluetoothctl`:

```
scan le
```

Wait a few seconds, then find the chip. It shows with a short code as its name, not "MitID". To check a
candidate, `info <address>` lists `Universal Second Factor` among its services. Then:

```
scan off
pair <address>
```

Type the passkey when asked, then:

```
trust <address>
quit
```

If `pair` says `not available`, the chip left pairing mode: wake it, `scan le` again and `pair` while the scan
runs.

## Install

```
git clone https://github.com/svenons/mitid-keyfob-linux.git
cd mitid-keyfob-linux
./mitid-ble-bridge --ble-test     # press the chip's button; expect "U2F over Bluetooth works"
sudo sh install.sh
python3 usb-test.py               # press the button; expect VERSION (131, b'U2F_V2\x90\x00')
```

`install.sh` copies the bridge to `/usr/local/sbin` and enables the `mitid-ble-bridge` systemd service, so it
starts at boot. The bridge picks the paired device that offers the FIDO service; if you have more than one, set
`FIDO_BLE_ADDR=<address>` in the service (`sudo systemctl edit mitid-ble-bridge`, under `[Service]`:
`Environment=FIDO_BLE_ADDR=...`).

## Use

On a MitID login, choose the chip. If the chip is asleep, press its button to wake it (the bridge keeps trying
for a minute), then press again if MitID asks you to approve.

Other security keys keep working: the browser asks every key and the one you touch wins. While the chip sleeps,
the bridge spends up to a minute trying to reach it, so a MitID login right after another key's login can be a
few seconds slow. Sites that require FIDO2 (passkeys, PIN) won't use the chip over Bluetooth; use its USB cable
for those.

## Troubleshooting and removal

- Logs: `journalctl -u mitid-ble-bridge`
- Self-test of the framing code, no hardware: `./mitid-ble-bridge --selftest`
- Remove: `sudo systemctl disable --now mitid-ble-bridge`, then delete `/usr/local/sbin/mitid-ble-bridge` and
  `/etc/systemd/system/mitid-ble-bridge.service`.

## Licence

MIT, see `LICENSE`.
