---
seo_title: Калькулятор LRC Modbus ASCII с проверкой кадра
description: Рассчитайте LRC для байтов запроса Modbus ASCII или проверьте готовую строку с двоеточием. Получите правильную контрольную сумму и кадр с окончанием CR LF.
---

# Калькулятор LRC

Введите байты **без LRC** в hex. Для проверки готового [Modbus ASCII](../modbus/ascii.md) начните строку с `:` и включите две цифры LRC. Конечный перевод строки можно опустить.

<div class="mbt ym-hide-content">
<label for="mbt-lrc">Байты или строка ASCII</label>
<input id="mbt-lrc" class="mbt-input" type="text" value="01 03 00 00 00 02" autocomplete="off" spellcheck="false" maxlength="1024">
<div id="mbt-lrc-out" class="mbt-out" aria-live="polite"></div>
</div>

Попробуйте `:010300000002FB`. Ожидается `FA`. Кнопка копирует исправленную строку с переводом строки CR LF.

[Все инструменты](index.md) · [Разбор кадра](crc.md) · [Modbus RTU](../modbus/rtu.md)
