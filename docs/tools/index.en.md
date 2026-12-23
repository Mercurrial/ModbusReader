---
seo_title: Online Modbus tools — CRC calculator, FLOAT converter, 40001 addresses
description: Build Modbus RTU requests, verify CRC and LRC, decode TCP packets, convert register addresses and FLOAT values and estimate polling time in your browser.
---

# Online tools

These tools process frames, register values and addresses locally in your browser.

<div class="grid cards" markdown>

-   :material-shield-check:{ .lg .middle } [**CRC calculator and frame decoder**](crc.md)

    ---

    CRC16 Modbus for any frame, checking a ready packet, and a decoding:
    device address, function, registers, exception.

-   :material-swap-horizontal:{ .lg .middle } [**FLOAT and INT32 converter**](converter.md)

    ---

    Value → registers and registers → value in every byte order: ABCD, CDAB,
    BADC, DCBA. FLOAT, DOUBLE, INT16…INT64.

-   :material-map-marker:{ .lg .middle } [**Addresses 40001 ↔ 0x0000**](address.md)

    ---

    Modicon notation, zero-based protocol address, one-based number, hex and
    decimal, read and write functions.

-   :material-code-braces: [**RTU frame builder**](builder.md)

    ---

    Build a read or write request and copy it with its CRC.

-   :material-format-letter-case: [**LRC calculator**](lrc.md)

    ---

    Compute an LRC or verify a complete Modbus ASCII line.

-   :material-timer-outline: [**RTU polling time**](timing.md)

    ---

    Calculate t1.5, t3.5 and the number of polls per second.

</div>

[Try the virtual lab](../examples/lab.md)
