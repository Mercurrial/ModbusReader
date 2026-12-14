---
seo_title: Modbus exception 0B Gateway Target Device Failed to Respond
description: Troubleshoot an 83 0B gateway response by checking Unit ID translation, downstream RTU settings and the difference between gateway and client timeouts.
---

# Exception 0B — Gateway Target Device Failed to Respond

The gateway reports that it received no answer from the target. The TCP client received a valid exception. The wait occurred on the downstream side.

## Reading the reply { #reply }

`00 01 00 00 00 03 11 83 0B` · TCP · Unit ID 17 · FC03 · 0x0B

## What to check { #check }

1. Match Unit ID `11` hex (17 decimal) to the route and translated target address. Correlate timestamps with the serial port log.
2. Compare [baud rate and parity](../rtu.md#serial) at the gateway and device. Look for transmitted requests, CRC failures or silence.
3. Compare deadlines. If the gateway waits 500 ms but the client gives up at 300 ms, even the 0B reply may arrive too late. Include queueing and gateway retries.

For [exception 0A](0a-gateway-path-unavailable.md), check path availability first.

[All exception codes](index.md) · [Functions](../functions/index.md) · [Modbus Application Protocol V1.1b3, `7](https://www.modbus.org/file/secure/modbusprotocolspecification.pdf#page=48)
