#!/usr/bin/env python3
# tuyalock - open a Tuya Bluetooth door lock through its WiFi gateway, from the cloud.
#
# The lock has no WiFi. It pairs with a Tuya gateway over Bluetooth. The gateway
# relays cloud commands to the lock. We just send the right datapoint.
#
# Tested only on my own lock (category jtmspro, product wls2wjja) + a Tuya gateway.
# See README for what you need and how to get it.

import base64
import json
import re
import struct
import sys
import time

import tinytuya

CONFIG = "config.json"
DP = "ble_unlock_check"  # the datapoint that actually opens this lock


def die(msg):
    print(msg)
    sys.exit(1)


def load_config():
    try:
        with open(CONFIG) as f:
            return json.load(f)
    except FileNotFoundError:
        die("No config.json. Copy config.json.example and fill it in.")


def connect(cfg):
    return tinytuya.Cloud(
        apiRegion=cfg["region"],
        apiKey=cfg["api_key"],
        apiSecret=cfg["api_secret"],
    )


def status(c, devid):
    res = c.getstatus(devid).get("result", [])
    return {dp["code"]: dp["value"] for dp in res}


def read_passcode(c, devid):
    # The 8-digit unlock code sits inside the ble_unlock_check datapoint.
    val = status(c, devid).get(DP)
    if not val:
        return None
    m = re.search(rb"\d{8}", base64.b64decode(val))
    return m.group().decode() if m else None


def get_passcode(c, cfg, devid):
    code = cfg.get("passcode") or read_passcode(c, devid)
    if not code:
        die("Could not find the passcode. Unlock once from the Tuya app, then retry.")
    return code


def unlock_value(passcode):
    # ff ff 00 01 | passcode (ascii) | 01 | timestamp (4 bytes) | 00 01
    # The gateway ignores the timestamp, but we send a real one anyway.
    frame = (
        b"\xff\xff\x00\x01"
        + passcode.encode()
        + b"\x01"
        + struct.pack(">I", int(time.time()))
        + b"\x00\x01"
    )
    return base64.b64encode(frame).decode()


def send(c, devid, code, value):
    cmds = {"commands": [{"code": code, "value": value}]}
    # uri='devices/' -> /v1.0/devices/{id}/commands (the path that works for this DP)
    return c.sendcommand(devid, cmds, uri="devices/")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "help"
    cfg = load_config()
    devid = cfg["device_id"]
    c = connect(cfg)

    if cmd == "unlock":
        code = get_passcode(c, cfg, devid)
        r = send(c, devid, DP, unlock_value(code))
        print("unlock sent" if r.get("success") else "failed: %s" % r)

    elif cmd == "lock":
        r = send(c, devid, "manual_lock", True)
        print("lock sent" if r.get("success") else "failed: %s" % r)

    elif cmd == "status":
        s = status(c, devid)
        print("battery:", s.get("battery_state"))
        print("motor  :", s.get("lock_motor_state"), "(true = just opened)")
        print("ble unlocks:", s.get("unlock_ble"))

    elif cmd == "passcode":
        print(get_passcode(c, cfg, devid))

    else:
        print("usage: python3 tuyalock.py [status|passcode|unlock|lock]")


if __name__ == "__main__":
    main()
