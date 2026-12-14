---
seo_title: Modbus exception 0A Gateway Path Unavailable — routing a Unit ID
description: Decode an 83 0A reply from a Modbus TCP gateway and check its Unit ID mapping, downstream port configuration and available resources before retrying.
---

# Exception 0A — Gateway Path Unavailable

The gateway could not allocate a path to the target. Misconfiguration or resource limits can cause this. The reply does not establish that the request reached the serial bus.

## Reading the reply { #reply }

`00 01 00 00 00 03 11 83 0A` · TCP · Unit ID 17 · FC03 · 0x0A

## What to check { #check }

1. The [MBAP header](../tcp.md) length `00 03` covers the Unit ID and two PDU bytes. Hex `11` is decimal 17.
2. Find 17 in the routing table. Check the assigned port, mode and any downstream address translation.
3. If the route exists, compare the ingress and egress logs. Check concurrency limits and repeat one read under low load.

If the path was available but the target did not answer, see [exception 0B](0b-gateway-target-device-failed-to-respond.md).

[All exception codes](index.md) · [Functions](../functions/index.md) · [Modbus Application Protocol V1.1b3, `7](https://www.modbus.org/file/secure/modbusprotocolspecification.pdf#page=48)
