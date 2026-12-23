---
seo_title: Read Modbus holding register 40001 and decode a FLOAT without hardware
description: Run a Modbus TCP lab on localhost with a downloadable project. Read two registers, decode 41C4 CCCD as 24.6 °C and compare exception 02 with a response timeout.
---

# Modbus lab without hardware

Try each example in your browser or open the project in ModbusReader to
reproduce the exchange. Its single FLOAT occupies holding register offsets
0 and 1. The initial temperature is **24.6 °C**.

[Download lab.mbproj](lab.mbproj){ .md-button .md-button--primary download }

## Set up the lab { #setup }

1. Open the downloaded [project](../guide/projects.md). In the
   [slave simulator](../guide/slave.md#tcp) select **Modbus TCP → This PC only**,
   port `1502`, device ID `1` and a response delay of `0` ms.
2. Start the server. In the same app connect as a client to `127.0.0.1:1502`
   with Unit ID `1`. If the port is busy, change it at both ends.
3. Pause periodic polling for manual tests. Open the [console](../guide/console.md)
   and enter commands without an MBAP header or CRC.

## 1. Read holding register 40001 { #read }

[Convert 40001](../tools/address.md?example=holding) ·
[Decode RTU](../tools/crc.md?example=read-two) ·
[Decode TCP](../tools/crc.md?example=tcp-read)

In Modicon notation the leading `4` selects holding registers and number
0001 maps to offset zero. For 30001 the offset stays zero but the function
changes from 03 to 04. Read two words for the FLOAT with `01 03 00 00 00 02`.

```text
RTU    01 03 00 00 00 02 C4 0B
TCP TX 00 01 00 00 00 06 01 03 00 00 00 02
TCP RX 00 01 00 00 00 07 01 03 04 41 C4 CC CD
```

The TCP transaction ID (first two bytes) may differ. The seven-byte header
precedes the request PDU `03 00 00 00 02`. The reply contains function 03,
byte count 04 and two words.

## 2. Recover the temperature { #float }

[Load the register words](../tools/converter.md?example=temperature) ·
[Decode the RTU response](../tools/crc.md?example=temperature)

Compare `41C4 CCCD` in the log with the **Registers → value** table.
ABCD gives 24.6. Select CDAB in the IEEE 754 panel. The words swap, the
sign bit turns on and the value becomes −107613728. Return to ABCD and
compare with the polled temperature. Keep the project codec set to ABCD.

## 3. Compare exception 02 with a timeout { #timeout }

[Decode 01 83 02 C0 F1](../tools/crc.md?example=exception-02) ·
[Diagnose exception 02](../modbus/exceptions/02-illegal-data-address.md)

1. Request three words with `01 03 00 00 00 03`. The third is outside the
   map. Expect `83 02` after MBAP. Reduce the count to two to recover the data.
2. Disconnect the client. Stop the simulator and set its delay to **1500 ms**.
   Start it again and reconnect with a **500 ms** response timeout.
3. Repeat the valid read. Compare the TX and timeout timestamps in the log.
   The server received the request but replied too late. A refused connection
   never establishes a session. A disconnect ends an existing one. Both differ
   from waiting for a response on an open connection.
4. Disconnect and restart the simulator with zero delay.

Next, [add a setpoint, run a macro and connect an external client](automation/index.md) with the second practice project.

[All examples](index.md) · [Modbus Application Protocol V1.1b3, §§6.3, 7](https://www.modbus.org/file/secure/modbusprotocolspecification.pdf#page=15)
