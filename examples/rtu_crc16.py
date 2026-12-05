#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CRC-16/MODBUS — reference implementation with test vectors.

Polynomial 0xA001 (reflected 0x8005), init 0xFFFF, reflected in and out,
xorout 0x0000. Transmitted low byte first.
"""


def crc16(data: bytes, crc: int = 0xFFFF) -> int:
    """Return the CRC-16/MODBUS of *data* as an integer."""
    for byte in data:
        crc ^= byte
        for _ in range(8):
            if crc & 0x0001:
                crc = (crc >> 1) ^ 0xA001
            else:
                crc >>= 1
    return crc & 0xFFFF


def crc_bytes(data: bytes) -> bytes:
    """Return the two CRC bytes in wire order (low byte first)."""
    c = crc16(data)
    return bytes([c & 0xFF, (c >> 8) & 0xFF])


VECTORS = [
    # (payload, expected CRC as int)
    # The transmitted order is low byte first: int 0x0A84 goes on the wire as "84 0A".
    # Do not read the int as if it were already in wire order.
    (bytes.fromhex("010300000001"), 0x0A84),
    (bytes.fromhex("010300000008"), 0x0C44),
    (bytes.fromhex("01030000000A"), 0xCDC5),
    (bytes.fromhex("1103006B0003"), 0x8776),
    (bytes.fromhex("110100130025"), 0x840E),
    (bytes.fromhex("010300100063"), 0x2604),
]


def selftest() -> bool:
    ok = True
    for payload, expected in VECTORS:
        got = crc16(payload)
        status = "PASS" if got == expected else "FAIL"
        if got != expected:
            ok = False
        print("%s  %-24s crc=0x%04X expected=0x%04X wire=%s"
              % (status, payload.hex(), got, expected, crc_bytes(payload).hex().upper()))
    return ok


if __name__ == "__main__":
    raise SystemExit(0 if selftest() else 1)
