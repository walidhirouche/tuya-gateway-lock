# tuyalock

Open a Tuya **Bluetooth** door lock through its **WiFi gateway**, from the cloud.

Some Tuya smart locks are Bluetooth-only. They have no WiFi. They pair with a
Tuya gateway, and the gateway relays cloud commands to the lock over Bluetooth.

The official high-level lock APIs (`door-operate`, `open-door`) return
`2009 not support this device` on these locks. This sends the datapoint the lock
actually listens to instead: `ble_unlock_check`.

## What it does

```
python3 tuyalock.py status     # battery, bolt state
python3 tuyalock.py passcode   # show the 8-digit unlock code stored in the lock
python3 tuyalock.py unlock     # open the lock
python3 tuyalock.py lock       # throw the deadbolt
```

## What you need

Four things, all from your own Tuya account:

- `api_key` and `api_secret` (Tuya IoT cloud project)
- `region` (`eu`, `us`, `cn`, `in`, ...)
- `device_id` of the lock

That is enough. The 8-digit unlock passcode is read from the lock itself
(`tuyalock.py passcode`), so you do not have to find it by hand.

## How to get the credentials

The `api_key`, `api_secret` and `region` come from a free Tuya IoT Platform
cloud project. Set it up once on [iot.tuya.com](https://iot.tuya.com):

1. Create a Cloud project. Its *Access ID* is your `api_key`, its *Access
   Secret* is your `api_secret`, and the data center you pick is your `region`.
2. Link your Tuya / Smart Life app account to the project, so it can see the lock.
3. In the project's **Service API**, subscribe to **Smart Lock Open Service**
   (on top of the default IoT Core and Authorization services). Without it, the
   cloud rejects lock calls with a permission error.

Then find your lock's `device_id`. Leave the device listing to
[tinytuya](https://github.com/jasonacox/tinytuya) — its
"Setup Wizard - Getting Local Keys" guide also covers the project setup above:

```
pip install tinytuya
python3 -m tinytuya wizard
```

Enter the `api_key`, `api_secret` and `region` from your project; your lock's
`id` in the list is the `device_id`.

## Setup

```
pip install tinytuya
cp config.json.example config.json
# edit config.json with your api_key, api_secret, region, device_id
python3 tuyalock.py status
python3 tuyalock.py unlock
```

`passcode` in the config is optional. Leave it blank and the script reads it
from the lock's status.

## Which locks

Works on Tuya Bluetooth locks (category `jtmspro` and similar) that sit behind a
Tuya gateway and expose the `ble_unlock_check` datapoint.

It does **not** work on WiFi-only locks, and the exact frame can differ between
models. **Only tested on my own lock** (product `wls2wjja`). Treat other models
as untested.

## The unlock frame

`ble_unlock_check` value, base64-encoded:

```
ff ff 00 01 | <passcode ascii> | 01 | <4-byte timestamp> | 00 01
```

The passcode is the 8 ASCII digits in the middle. The gateway ignores the
timestamp.

## Prior art

This is not new. The Tuya BLE lock protocol was reverse-engineered by the Home
Assistant community. This is just a small standalone cloud script.

- [tinytuya](https://github.com/jasonacox/tinytuya) — Tuya cloud/local library and the credentials wizard
- [make-all/tuya-local](https://github.com/make-all/tuya-local) — many lock profiles, `ble_unlock_check` / `remote_no_dp_key`
- [phurth/ha-kohree](https://github.com/phurth/ha-kohree) — full Tuya BLE lock protocol write-up

## Security

The credentials and the passcode let anyone open your door. Keep `config.json`
private.

## License

MIT
