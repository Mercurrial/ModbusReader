---
seo_title: Modbus diagnostics, file records, mask write and device identification
description: Decode Modbus functions 07, 08, 11, 12, 17, 20–24 and 43/14. Worked PDUs cover line counters, file records, FIFO reads, bit masks and device identity objects.
---

# Diagnostics, files and identification

Examples show PDUs without a device address or checksum. Function numbers
are decimal and the example bytes are hex. Check device support before use.
An unsupported operation may return [01 Illegal Function](../exceptions/01-illegal-function.md).

## Serial line status { #serial }

These functions are defined for [serial links](../rtu.md).

| FC | Request | What to look for |
|---|---|---|
| 07 | `07` | One byte with eight vendor-defined status flags |
| 08 | `08 00 00 12 34` | Subfunction 0000 echoes the data for a loopback check |
| 11 | `0B` | Status and event count, two words. Compare counts across a series of requests |
| 12 | `0C` | Byte count, status, event and message counters, then an event log |
| 17 | `11` | Byte count, server ID, run indicator and additional data |

For example, `07 04` means bit 2 is set. An exception for FC07 would
start with `87`. Other FC08 subfunctions can change port state or clear
counters. Choose 0000 for an echo test.

## File records and FIFO { #records }

- **20 (14 hex)**. In `14 07 06 00 01 00 02 00 01` the length 07 precedes
  reference type 06, file 1, record 2 and a one-word length. The response
  `14 04 03 06 12 34` carries the word `1234`. Lengths 04 and 03 count bytes.
- **21 (15 hex)**. Writing includes the payload. For the same word the PDU
  is `15 09 06 00 01 00 02 00 01 12 34`. Success echoes the request.
  See [exception 08](../exceptions/08-memory-parity-error.md) for consistency errors.
- **24 (18 hex)**. `18 00 10` reads a FIFO at pointer address 16.
  In `18 00 06 00 02 00 0A 00 14` the two-byte length `00 06` covers
  the count of 2 and values 10 and 20. Up to 31 values are allowed.
  Reading leaves the queue intact.

## Holding register operations { #registers }

**22 (16 hex)** applies a bit mask to one register.
`16 00 05 FF FB 00 04` targets offset 5. The formula
`(old & AND) | (OR & ~AND)` keeps bits where the AND mask is one.
Here only bit 2 changes. An initial `0001` becomes `0005`.
A normal response echoes the request.

**23 (17 hex)** combines a write and a read. In `17 00 00 00 02 00 01 00 01 02 00 19`
the read range (0, two words) precedes the write range (1, one word),
byte count and value 25. The server **writes first**. With 7 at offset
zero the expected reply is `17 04 00 07 00 19`.

## 43/14 — Read Device Identification { #identity }

`2B 0E 01 00` requests basic objects starting at zero. The MEI type is 0E.
Objects 00, 01 and 02 describe the vendor, product code and revision.
The conformity level precedes More Follows, Next Object ID and the object
count. Each record contains ID, length and value bytes. For example,
`00 03 41 42 43` gives vendor ABC. If More Follows is `FF`, continue
with the returned Next Object ID.

[All functions](index.md) · [Modbus overview](../index.md) ·
[Application Protocol V1.1b3, §§6.7–6.10, 6.13–6.21](https://www.modbus.org/file/secure/modbusprotocolspecification.pdf#page=20)
