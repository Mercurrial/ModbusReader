---
seo_title: Калькулятор пауз Modbus RTU t1.5, t3.5 и времени опроса
description: Рассчитайте паузы Modbus RTU, время передачи символа и длительность цикла опроса по скорости порта, формату символа, длине запроса и ответа и задержке прибора.
---

# Время опроса RTU

Длины в байтах включают адрес и CRC. Начальный пример — [чтение двух регистров](../examples/lab.md#read).

<div class="mbt ym-hide-content">
<label for="mbt-baud">Скорость, бод</label>
<input id="mbt-baud" class="mbt-input" type="number" value="9600" autocomplete="off" min="1">
<label for="mbt-bits">Формат порта</label>
<select id="mbt-bits" class="mbt-input">
<option value="11">8E1 / 8O1 / 8N2</option>
<option value="10">8N1</option>
<option value="12">8E2 / 8O2</option>
</select>
<label for="mbt-tx">Запрос, байт</label>
<input id="mbt-tx" class="mbt-input" type="number" value="8" autocomplete="off" min="4" max="256">
<label for="mbt-rx">Ответ, байт</label>
<input id="mbt-rx" class="mbt-input" type="number" value="9" autocomplete="off" min="4" max="256">
<label for="mbt-delay">Дополнительная задержка, мс</label>
<input id="mbt-delay" class="mbt-input" type="number" value="0" autocomplete="off" min="0" step="any">
<div id="mbt-time-out" class="mbt-out" aria-live="polite"></div>
</div>

Цикл от начала запроса до начала следующего равен времени передачи обоих кадров плюс две паузы t3.5 и дополнительная задержка сверх этих пауз. Выше 19200 бод применены [рекомендованные интервалы](../modbus/rtu.md#timing). Повторы и таймауты в оценку не входят.

[Все инструменты](index.md) · [Разбор кадра](crc.md) · [Modbus RTU](../modbus/rtu.md)
