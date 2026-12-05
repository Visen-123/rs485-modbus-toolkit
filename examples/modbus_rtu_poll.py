#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Minimal Modbus RTU master — no external dependencies beyond pyserial.

Usage:
    python modbus_rtu_poll.py COM3 9600 1 --fc 4 --start 0 --count 8

Reads holding or input registers from one slave and prints the raw values.
Deliberately small: this is the reference we hand to an integrator who is
debugging a bus, not a library. Every step is visible.
"""

import argparse
import struct
import sys
import time

try:
    import serial
except ImportError:
    sys.stderr.write("pyserial required: pip install pyserial\n")
    raise SystemExit(2)

from rtu_crc16 import crc_bytes


def build_read(slave: int, fc: int, start: int, count: int) -> bytes:
    """Build a read request. fc must be 1, 2, 3 or 4."""
    if fc not in (1, 2, 3, 4):
        raise ValueError("fc must be 1, 2, 3 or 4")
    pdu = struct.pack(">BBHH", slave, fc, start, count)
    return pdu + crc_bytes(pdu)


def char_time(baud: int) -> float:
    """Time for one 11-bit character at this baud rate, in seconds."""
    return 11.0 / baud


def read_response(port: serial.Serial, baud: int, fc: int, count: int) -> bytes:
    """Read one response frame, tolerating intra-frame gaps under 3.5 char."""
    gap = 3.5 * char_time(baud)
    buf = b""
    deadline = time.time() + 2.0
    while time.time() < deadline:
        chunk = port.read(1)
        if chunk:
            buf += chunk
        elif buf:
            # silent gap long enough to mark end of frame
            time.sleep(gap)
            if not port.in_waiting:
                break
    return buf


def parse(slave: int, fc: int, count: int, resp: bytes):
    if len(resp) < 4:
        return None, "short frame (%d bytes)" % len(resp)
    if resp[0] != slave:
        return None, "wrong slave in response: 0x%02X" % resp[0]
    if resp[1] == (fc | 0x80):
        code = resp[2] if len(resp) > 2 else 0
        return None, "exception 0x%02X (%s)" % (code, EXCEPTIONS.get(code, "unknown"))
    if resp[1] != fc:
        return None, "wrong function code in response: 0x%02X" % resp[1]

    body = resp[:-2]
    if crc_bytes(body) != resp[-2:]:
        return None, "CRC mismatch: computed %s, in frame %s" % (
            crc_bytes(body).hex(" ").upper(), resp[-2:].hex(" ").upper())

    bc = resp[2]
    data = resp[3:3 + bc]
    if fc in (3, 4):
        if bc != count * 2:
            return None, "byte count %d, expected %d" % (bc, count * 2)
        regs = [struct.unpack(">H", data[i:i + 2])[0] for i in range(0, len(data), 2)]
        return regs, None
    bits = []
    for i in range(count):
        bits.append((data[i // 8] >> (i % 8)) & 1)
    return bits, None


EXCEPTIONS = {
    0x01: "illegal function",
    0x02: "illegal data address",
    0x03: "illegal data value",
    0x04: "slave device failure",
    0x05: "acknowledge",
    0x06: "slave device busy",
    0x0A: "gateway path unavailable",
    0x0B: "gateway target no response",
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("port")
    ap.add_argument("baud", type=int)
    ap.add_argument("slave", type=int)
    ap.add_argument("--fc", type=int, default=4)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--count", type=int, default=8)
    ap.add_argument("--parity", default="N")
    ap.add_argument("--timeout", type=float, default=1.0)
    args = ap.parse_args()

    req = build_read(args.slave, args.fc, args.start, args.count)
    print("TX  " + req.hex(" ").upper())

    with serial.Serial(args.port, args.baud, bytesize=8, parity=args.parity,
                       stopbits=1, timeout=args.timeout) as port:
        port.reset_input_buffer()
        port.write(req)
        port.flush()
        resp = read_response(port, args.baud, args.fc, args.count)

    print("RX  " + (resp.hex(" ").upper() if resp else "(nothing)"))

    values, err = parse(args.slave, args.fc, args.start, args.count, resp)
    if err:
        print("ERR " + err)
        return 1

    if args.fc in (3, 4):
        for i, v in enumerate(values):
            print("  reg %d = %d (0x%04X)" % (args.start + i, v, v))
    else:
        for i, b in enumerate(values):
            print("  coil %d = %d" % (args.start + i, b))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
