---
seo_title: Modbus function codes and exception codes — 01, 02, 03, 04, 06, 16
description: Look up Modbus function codes for reading and writing bits and registers. Compare RTU and TCP requests and decode an Illegal Data Address exception reply.
---

# Function and exception codes

## Function codes

The first byte of the PDU selects the operation. In RTU it follows the device address. In TCP it follows the seven-byte MBAP header. Both requests read two holding registers from offset zero.

```text
RTU  01                   [03 00 00 00 02] C4 0B
TCP  00 01 00 00 00 06 01 [03 00 00 00 02]
                           ^ FC03
```

| Code | Hex | Function | Table |
|:---:|:---:|---|---|
| 1 | `01` | [Read Coils](01-read-coils.md) | Coils |
| 2 | `02` | [Read Discrete Inputs](02-read-discrete-inputs.md) | Discrete inputs |
| 3 | `03` | [Read Holding Registers](03-read-holding-registers.md) | Holding |
| 4 | `04` | [Read Input Registers](04-read-input-registers.md) | Input |
| 5 | `05` | [Write Single Coil](05-write-single-coil.md) | Coils |
| 6 | `06` | [Write Single Register](06-write-single-register.md) | Holding |
| 15 | `0F` | [Write Multiple Coils](15-write-multiple-coils.md) | Coils |
| 16 | `10` | [Write Multiple Registers](16-write-multiple-registers.md) | Holding |
| 7, 8, 11, 12, 17 | `07`–`08`, `0B`–`0C`, `11` | [Serial diagnostics & ID](advanced.md#serial) | — |
| 20, 21, 24 | `14`, `15`, `18` | [File records & FIFO](advanced.md#records) | — |
| 22, 23 | `16`, `17` | [Mask Write, Read/Write Multiple Registers](advanced.md#registers) | Holding |
| 43/14 | `2B/0E` | [Read Device Identification](advanced.md#identity) | — |

Function 05 writes `FF 00` to turn a coil on and `00 00` to turn it off.

### Which functions ModbusReader uses

| Mode | Functions |
|---|---|
| Polling (master) | read — 01, 02, 03, 04; write — 05 (coils) and 06 (registers) |
| [Emulator](../../guide/slave.md) | answers 01, 02, 03, 04, 05, 06, 15, 16; anything else gets exception 01 |
| [Sniffer](../../guide/sniffer.md) | decodes 01–06, 08, 15, 16, 22, 23; shows the rest as bytes |
| [Console](../../guide/console.md) | any frame you type |

!!! note "Writing 32-bit values"
    The master writes FLOAT, LONG and other multi-register values **one
    word at a time with function 06**, one after another with a pause in
    between. Most devices accept this. If your device only accepts such
    values as a whole with function 16, send the frame from the
    [console](../../guide/console.md), for example:
    `01 10 00 02 00 02 04 41 C8 00 00` — write FLOAT 25.0 to registers
    0x0002–0x0003 of device 1 (the console adds the CRC).

## Exceptions { #exceptions }

A reply of `01 83 02 C0 F1` indicates that device 1 rejected the FC03 address range. See the [exception code reference](../exceptions/index.md) or [decode the frame](../../tools/crc.md?example=exception-02).

### Where ModbusReader shows exceptions

- In the transaction log — an error line with the decoded frame.
- In the line statistics (bottom right) — the **Modbus exceptions** counter.
- In the [scanner](../../guide/scanner.md) a device that answered with an
  exception is marked **Alive (exception)**: it is on the line, it just did
  not serve register 0.
- In the [sniffer](../../guide/sniffer.md) exception frames are highlighted.

## No answer and CRC errors

Not every problem is an exception:

| What you see | Cause |
|---|---|
| **Timeout** — no answer | Wrong port, baud rate, parity or device address; A/B swapped; device off |
| **CRC error** — answer corrupted | Noise, no common ground or terminator, wrong parity, two masters on the line |
| **Exception** — device refused | The address, function or value does not fit |

Every case is covered in [Troubleshooting](../../troubleshooting.md).
