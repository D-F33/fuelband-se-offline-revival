#!/usr/bin/env python3
"""Read-only FuelBand SE probe over HidUsb with hidapi.

Close Nike+ Connect first, because it may hold the USB device.
This script reads status, RTC, name, serial, protocol version, battery and a
few desktop statistics; it does not write settings.
"""
import time

import hid

VID = 0x11AC
PID = 0x317D
REPORT_SIZE = 64
FEATURE_REPORT_ID = 113


def exchange(dev, command):
    command = bytes(command)
    frame = bytearray(REPORT_SIZE)
    frame[0] = FEATURE_REPORT_ID
    frame[1] = len(command) + 1
    frame[2] = 0xFF
    frame[3 : 3 + len(command)] = command

    sent = dev.send_feature_report(bytes(frame))
    print(f"-> frame={bytes(frame[:3 + len(command)]).hex(' ')} sent={sent}")
    time.sleep(0.12)
    raw = bytes(dev.get_feature_report(FEATURE_REPORT_ID, REPORT_SIZE))
    print(f"<- {raw.hex(' ')}")
    return frame[2], raw


def main():
    dev = hid.device()
    dev.open(VID, PID)
    print(f"open={dev.get_product_string()} serial={dev.get_serial_number_string()}")
    time.sleep(0.1)

    probes = [
        ("state setting 78", (0x0A, 0x01, 78)),
        ("RTC time", (0x09, 0x02)),
        ("RTC date", (0x09, 0x04)),
        ("name setting 97", (0x0A, 0x01, 97)),
        ("serial setting 0", (0x0A, 0x01, 0)),
        ("protocol 0x60", (0x60,)),
        ("status 0x20", (0x20,)),
        ("battery 0x06", (0x06, 0)),
        ("desktop read 0x13 0", (0x13, 0)),
    ]

    for label, cmd in probes:
        print(f"== {label} ==")
        try:
            exchange(dev, cmd)
        except Exception as exc:
            print(f"ERROR: {exc!r}")
        time.sleep(0.2)

    dev.close()


if __name__ == "__main__":
    main()
