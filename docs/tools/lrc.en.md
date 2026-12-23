---
seo_title: Modbus ASCII LRC calculator and frame checker
description: Calculate the LRC of a Modbus ASCII request from hex bytes or verify a captured line starting with a colon. Copy the corrected message with its CR LF terminator.
---

# LRC calculator

Enter hex bytes **without LRC**. To verify a [Modbus ASCII](../modbus/ascii.md) message, include the leading `:` and the two LRC digits. The final line break is optional.

<div class="mbt ym-hide-content">
<label for="mbt-lrc">Bytes or ASCII line</label>
<input id="mbt-lrc" class="mbt-input" type="text" value="01 03 00 00 00 02" autocomplete="off" spellcheck="false" maxlength="1024">
<div id="mbt-lrc-out" class="mbt-out" aria-live="polite"></div>
</div>

Try `:010300000002FB`. The expected LRC is `FA`. Copy returns the corrected line including the CR LF terminator.

[All tools](index.md) · [Frame decoder](crc.md) · [Modbus RTU](../modbus/rtu.md)
