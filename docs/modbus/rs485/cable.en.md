---
seo_title: RS-485 cable length vs baud rate for Modbus RTU
description: Check the limits for an 800 m RS-485 run, compare Cat 5 with dedicated bus cable and calculate how lowering the baud rate affects the Modbus RTU poll cycle.
---

# RS-485 cable length and baud rate

Two instruments sit 800 m of cable apart. Both list 115200 baud. Can you use it? A supported port speed tells you what the electronics can generate. Check the reach of the installed link separately.

## When does the 1000 m limit apply? { #limits }

[Serial Line V1.02, §3.4.3](https://www.modbus.org/file/secure/modbusoverserial.pdf#page=27) gives a maximum trunk length of 1000 m without a repeater at up to 9600 baud with AWG 26 or thicker conductors. [Section 3.6](https://www.modbus.org/file/secure/modbusoverserial.pdf#page=32) sets a separate 600 m limit for Category 5. Halve the maximum length for the specific four-wire cable arrangement used for two-wire operation in Figure 22.

The 800 m run exceeds that Cat 5 limit. With dedicated bus cable at 9600 baud, check the following before accepting the run.

- Keep D1 and D0 on the same twisted pair in a shielded cable. Provide a separate [Common](isolation.md) conductor.
- Match cable characteristic impedance to the [terminations](termination.md). Conductor resistance per kilometre is a separate figure used to estimate DC voltage loss under load.
- Check capacitance per metre, attenuation, receiver loading and [stubs](topology.md). A higher baud rate leaves less bit time for the signal to settle on the same cable.

## What does a slower link cost? { #budget }

An FC03 request for two registers uses 8 bytes and the reply uses 9. At 8E1 each character takes 11 bits. Transmission time is `17 × 11 / baud rate`.

| Baud | 17 bytes on the wire | Two minimum t3.5 gaps | Cycle |
| --- | --- | --- | --- |
| 9600 | 19.48 ms | 8.02 ms | 27.50 ms |
| 19200 | 9.74 ms | 4.01 ms | 13.75 ms |

These are lower bounds for continuous polling. At 9600 baud, 20 such transactions take at least 550 ms. Devices may need more time to respond. Try the [poll timing calculator](../../tools/timing.md).

## In ModbusReader { #check }

Use the same serial format on all test nodes. At each agreed speed, compare 100 reads of the same register on the nearest and farthest devices. Count timeouts and CRC failures separately. If slowing down helps, inspect the cable and termination before increasing the timeout.

[RS-485 overview](../rs485.md)
