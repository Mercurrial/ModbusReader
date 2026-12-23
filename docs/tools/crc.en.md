---
seo_title: Modbus RTU CRC calculator online and Modbus RTU/TCP frame decoder
description: Calculate or verify a Modbus RTU CRC16, decode RTU and TCP packets and copy a complete hex frame. Inspect function codes, register addresses and exceptions.
---

# CRC calculator and frame decoder

Type a Modbus RTU frame in hex — **without the CRC** to compute the
checksum, or **with it** to check it. The decoding appears below: device
address, function, address, count, data. A [Modbus TCP](../modbus/tcp.md)
frame with an MBAP header is recognised and decoded too — it carries no CRC.

<div class="mbt ym-hide-content">
<label for="mbt-mode">Mode</label>
<select id="mbt-mode" class="mbt-input">
<option value="auto">Auto · RTU / TCP</option>
<option value="check">Verify RTU CRC</option>
<option value="raw">Append CRC</option>
</select>
<label for="mbt-crc-in">Frame (hex)</label>
<input id="mbt-crc-in" class="mbt-input" type="text" value="01 03 00 00 00 02" spellcheck="false" autocomplete="off">
<div aria-live="polite" id="mbt-crc-out" class="mbt-out"></div>
</div>

Spaces, commas and `0x` are all fine; every byte is two digits. The frame and checksum
are processed locally in your browser.

Choose **Verify RTU CRC** for packets known to include a checksum. Auto mode may interpret a damaged CRC as payload or part of a TCP header.

[Build a request](builder.md) · [TCP example](crc.md?example=tcp-read) · [Exception 02](crc.md?example=exception-02) · [Virtual lab](../examples/lab.md)

## How the Modbus CRC is computed

CRC-16/MODBUS: polynomial `0xA001` (`0x8005` reflected), initial value
`0xFFFF`, no final XOR. The two CRC bytes go at the end of the frame **low
byte first**: for `01 03 00 00 00 02` the CRC is `0x0BC4`, and the frame
carries the bytes `C4 0B`.

```python
def crc16_modbus(data: bytes) -> int:
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return crc

frame = bytes.fromhex("010300000002")
crc = crc16_modbus(frame)
packet = frame + bytes([crc & 0xFF, crc >> 8])   # 01 03 00 00 00 02 C4 0B
```

A device silently drops a frame with a bad CRC — so one wrong byte looks
like "the device does not answer". The frame structure is in
[Modbus RTU](../modbus/rtu.md), the CRC algorithm with code in C, Python
and JavaScript in [Modbus CRC-16](../modbus/crc.md), function and
exception codes in [Functions and errors](../modbus/functions/index.md).

## In the app

In ModbusReader you never compute a CRC by hand: the
[console](../guide/console.md) appends it to any frame, the transaction log
decodes every frame, and the [sniffer](../guide/sniffer.md) flags frames with
a bad CRC.

Other tools: [FLOAT and INT32 converter](converter.md) ·
[addresses 40001 ↔ 0x0000](address.md).
