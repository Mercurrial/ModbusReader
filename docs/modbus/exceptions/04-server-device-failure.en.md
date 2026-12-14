---
seo_title: Modbus exception 04 Server Device Failure on a read or write
description: Learn what an 83 04 reply means, distinguish an internal failure from a busy server and collect the request and device diagnostics needed to investigate.
---

# Exception 04 — Server Device Failure

The server encountered an unrecoverable error while executing the operation. Older manuals use **Slave Device Failure**. The code alone cannot identify the failed component.

## Reading the reply { #reply }

`01 83 04 40 F3` · RTU · ID 1 · FC03 · 0x04 · CRC `40 F3`

## What to check { #check }

1. Save the timestamp and complete request. Here the failed operation was a [holding register read](../functions/03-read-holding-registers.md). The second PDU byte `04` is the exception code.
2. Match the timestamp to the device fault log. Check whether a documented status register is still readable.
3. After a failed write, verify the resulting state before considering a retry. Repeating a start command may have side effects. Include the model, firmware version and packet pair in a service report.

Compare [06 Busy](06-server-device-busy.md), where the server explicitly signals a temporary condition.

[All exception codes](index.md) · [Functions](../functions/index.md) · [Modbus Application Protocol V1.1b3, `7](https://www.modbus.org/file/secure/modbusprotocolspecification.pdf#page=48)
