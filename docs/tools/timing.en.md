---
seo_title: Modbus RTU timing calculator for t1.5, t3.5 and polling rate
description: Estimate RTU character time, t1.5 and t3.5 silent intervals and polls per second using baud rate, serial format, request and response lengths and extra device delay.
---

# RTU polling time

Enter byte counts including the device address and CRC. The example [reads two registers](../examples/lab.md#read).

<div class="mbt ym-hide-content">
<label for="mbt-baud">Baud rate</label>
<input id="mbt-baud" class="mbt-input" type="number" value="9600" autocomplete="off" min="1">
<label for="mbt-bits">Serial format</label>
<select id="mbt-bits" class="mbt-input">
<option value="11">8E1 / 8O1 / 8N2</option>
<option value="10">8N1</option>
<option value="12">8E2 / 8O2</option>
</select>
<label for="mbt-tx">Request bytes</label>
<input id="mbt-tx" class="mbt-input" type="number" value="8" autocomplete="off" min="4" max="256">
<label for="mbt-rx">Response bytes</label>
<input id="mbt-rx" class="mbt-input" type="number" value="9" autocomplete="off" min="4" max="256">
<label for="mbt-delay">Extra delay, ms</label>
<input id="mbt-delay" class="mbt-input" type="number" value="0" autocomplete="off" min="0" step="any">
<div id="mbt-time-out" class="mbt-out" aria-live="polite"></div>
</div>

A cycle spans both frames, two t3.5 intervals and any extra delay beyond those gaps. Above 19200 baud the calculator uses the [recommended fixed intervals](../modbus/rtu.md#timing). Retries and timeouts are excluded.

[All tools](index.md) · [Frame decoder](crc.md) · [Modbus RTU](../modbus/rtu.md)
