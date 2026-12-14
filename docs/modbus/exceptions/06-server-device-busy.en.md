---
seo_title: Modbus exception 06 Server Device Busy — when to retry
description: Understand Slave Device Busy responses, tell code 06 apart from Acknowledge and set a bounded retry policy when a Modbus server is processing a long command.
---

# Exception 06 — Server Device Busy

The server is processing a long programming command. **Retry the current request later.** Older manuals use Slave Device Busy. The specification gives no universal retry interval.

## Reading the reply { #reply }

`(FC | 0x80) 06` · PDU

## What to check { #check }

1. Check the byte position. A successful [function 06](../functions/06-write-single-register.md) echoes a register write. The busy code follows a function with bit 7 set.
2. Check the previous command’s execution time in the manual. Wait for a ready indication if available. Pause competing polls.
3. Limit retries and increase the delay between attempts. If the device stays busy beyond its specified time, save the transaction log for diagnosis.

With [05 Acknowledge](05-acknowledge.md) the current operation has already been accepted. Check its status.

[All exception codes](index.md) · [Functions](../functions/index.md) · [Modbus Application Protocol V1.1b3, `7](https://www.modbus.org/file/secure/modbusprotocolspecification.pdf#page=48)
