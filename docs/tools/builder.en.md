---
seo_title: Modbus RTU request builder with automatic CRC16
description: Build a Modbus RTU read or write request for coils and registers. Choose a function, address and data, then copy the complete hex frame with CRC16.
---

# RTU frame builder

Choose a function and enter the [zero-based offset](address.md). For 40001 use FC03 and 0. The builder runs locally and sends nothing to a device.

<div class="mbt ym-hide-content">
<label for="mbt-fc">Function</label>
<select id="mbt-fc" class="mbt-input">
<option value="3">03 · Read Holding Registers</option>
<option value="4">04 · Read Input Registers</option>
<option value="1">01 · Read Coils</option>
<option value="2">02 · Read Discrete Inputs</option>
<option value="5">05 · Write Single Coil</option>
<option value="6">06 · Write Single Register</option>
<option value="15">15 · Write Multiple Coils</option>
<option value="16">16 · Write Multiple Registers</option>
</select>
<label for="mbt-unit">Device (1–247)</label>
<input id="mbt-unit" class="mbt-input" type="number" value="1" autocomplete="off" min="1" max="247">
<label for="mbt-offset">Offset (0–65535 / hex)</label>
<input id="mbt-offset" class="mbt-input" type="text" value="0" autocomplete="off">
<label id="mbt-data-label" for="mbt-data">Count</label>
<input id="mbt-data" class="mbt-input" type="text" value="2" autocomplete="off">
<div id="mbt-build-out" class="mbt-out" aria-live="polite"></div>
</div>

Enter FC05 and FC15 bits in ascending address order, with no spaces. Enter FC06 and FC16 register words in hex separated by spaces. Changing the function loads sample data. Test writes on the [simulator](../guide/slave.md). Paste only the Command row into the console.

[All tools](index.md) · [Frame decoder](crc.md) · [Modbus RTU](../modbus/rtu.md)
