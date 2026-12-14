---
seo_title: Modbus exception 05 Acknowledge and programming command completion
description: Find out why a Modbus server returns Acknowledge for a long programming command, how to check progress and when resending the request could run it twice.
---

# Exception 05 — Acknowledge

The server **accepted the programming command** and is still working. This interim reply prevents a client timeout. The final outcome is still unknown.

## Reading the reply { #reply }

`(FC | 0x80) 05` · PDU

## What to check { #check }

1. Clear the high bit of the first PDU byte to recover the original function. [FC05](../functions/05-write-single-coil.md) at the start of a normal PDU writes a coil. Here `05` is the second byte.
2. Look up the completion procedure in the device manual. The specification calls this Poll Program Complete. There is no universal ready register.
3. Wait for the documented interval, query status and verify the outcome. Replaying the original command could start it twice.

If a previous command is keeping the server busy, see [06 Busy](06-server-device-busy.md).

[All exception codes](index.md) · [Functions](../functions/index.md) · [Modbus Application Protocol V1.1b3, `7](https://www.modbus.org/file/secure/modbusprotocolspecification.pdf#page=48)
