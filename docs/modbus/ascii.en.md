---
seo_title: Modbus ASCII frame format and LRC calculation with a working example
description: Read a Modbus ASCII line byte by byte, calculate the LRC and compare the same request in RTU. Recognize ASCII in a hex capture and check serial settings.
---

# Modbus ASCII

**Modbus ASCII** represents each byte as two printable hexadecimal digits.
Look for it on legacy controllers and links that introduce gaps between
characters. Check the device manual for the mode and port settings. An
[RS-485](rs485.md) connector alone tells you little about the encoding.

## From bytes to characters { #frame }

Device 1, [function 03](functions/03-read-holding-registers.md), two words from offset 0.

```text
RTU    01 03 00 00 00 02 C4 0B
ASCII  :010300000002FA<CR><LF>
        01 03 0000 0002 FA
        ID FC addr qty  LRC
```

The colon opens the frame. The digits follow without spaces. Byte `01`
travels as characters `0` and `1` (hex `30 31`). The last two characters
are control bytes `0D 0A`. The angle brackets are just labels.

## Why the checksum is FA { #lrc }

1. Sum the **decoded bytes** from the address through the last data byte. Here the sum is 6.
2. Keep the low byte and take its two’s complement. `(-6) & 0xFF = 0xFA`.
3. Add the LRC back. Hex `06 + FA = 100` has a low byte of zero.

[Check the LRC](../tools/lrc.md){ .md-button }

## Spotting a mode mismatch { #serial }

Typical ASCII framing is 7E1 or 7N2 without parity. A gap of up to one
second is normally allowed between characters. [RTU](rtu.md#timing) uses
silent intervals to separate binary frames, eight data bits and a CRC.
If a hex dump starts with `3A 30 31 30 33`, you are seeing the characters
`:0103`. Check the selected mode at both ends.

[Modbus overview](index.md) · [Serial Line V1.02, §2.5.2 and Appendix B](https://www.modbus.org/file/secure/modbusoverserial.pdf#page=16)
