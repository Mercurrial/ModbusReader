---
seo_title: Modbus exception 08 Memory Parity Error on file records
description: Decode a 94 08 response, locate the affected file record and distinguish a server memory consistency error from serial port parity or a damaged RTU frame.
---

# Exception 08 — Memory Parity Error

The server detected inconsistent data in its extended file area. This code applies to Read File Record (20) and Write File Record (21) with reference type 6.

## Reading the reply { #reply }

`01 94 08 4F 06` · RTU · ID 1 · FC20 (0x14) · 0x08 · CRC `4F 06`

## What to check { #check }

1. Clearing bit 7 of `94` leaves `14` hex, or 20 decimal. For function 21 the exception function would be `95`.
2. Record the file number, starting record and length. Retry a read once and compare it with a known good record.
3. If the error persists, save the log and consult the device service procedure. Avoid overwriting the record as a test.

[Serial parity](../rtu.md#serial) and [CRC](../crc.md) concern frame transmission. Changing 8E1 to 8N1 cannot restore a file.

[All exception codes](index.md) · [Functions](../functions/index.md) · [Modbus Application Protocol V1.1b3, §7](https://www.modbus.org/file/secure/modbusprotocolspecification.pdf#page=48)
