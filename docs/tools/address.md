---
seo_title: Перевод адресов Modbus 40001 ↔ 0x0000 онлайн — holding, input, coils
description: Перевод адресов Modbus из нотации Modicon 40001, 30001 и 10001 в смещение и обратно. Нумерация с нуля и единицы, hex и dec, функции чтения и записи.
---

# Адреса 40001 ↔ 0x0000

Выберите **Modicon** для обозначений `00001`, `30001` или `40001`. Для адреса с нуля, например десятичного `40001` или `0x0010`, выберите **Смещение** и укажите таблицу. В режиме «Авто» допустимые пяти- и шестизначные обозначения считаются нотацией Modicon.

<div class="mbt ym-hide-content">
<label for="mbt-addr-mode">Формат адреса</label>
<select id="mbt-addr-mode" class="mbt-input">
<option value="auto">Авто</option>
<option value="ref">Modicon</option>
<option value="offset">Смещение</option>
</select>
<label for="mbt-addr-in">Адрес</label>
<div class="mbt-row">
<input id="mbt-addr-in" class="mbt-input" type="text" value="40001" spellcheck="false" autocomplete="off">
<select aria-label="Область" id="mbt-addr-table" class="mbt-input mbt-narrow">
<option value="holding" selected>Holding (4x)</option>
<option value="input">Input (3x)</option>
<option value="coil">Coils (0x)</option>
<option value="discrete">Discrete (1x)</option>
</select>
</div>
<div id="mbt-addr-out" class="mbt-out"></div>
</div>

[Прочитать два регистра на стенде](../examples/lab.md#read) · [Собрать запрос](builder.md)

## Почему 40001 — это адрес 0

В самом кадре Modbus адрес считается **с нуля** и не содержит таблицы:
таблицу задаёт код функции. Нотация Modicon дописывает таблицу первой
цифрой и считает регистры **с единицы**:

| Запись | Таблица | Адрес в кадре |
|---|---|---|
| `00001` | coils | 0 |
| `10001` | discrete inputs | 0 |
| `30001` | input registers | 0 |
| `40001` | holding registers | 0 |
| `40100` | holding registers | 99 |
| `400001` | holding registers (шестизначная запись) | 0 |

Отсюда самая частая ошибка — **сдвиг на единицу**: прибор отвечает, но не тем
значением. Подробно — в разделе [Области и адреса](../modbus/addressing.md).

## В программе

ModbusReader показывает адреса с нуля в hex с приставкой таблицы:
`0x0000` — holding, `IR 0x0000` — input, `CO 0x0000` — coil, `DI 0x0000` —
discrete input. При [импорте карты из Excel](../guide/map-editor.md#import)
формат адреса (с нуля, с единицы или 4x) выбирается явно.

Другие инструменты: [калькулятор CRC](crc.md) ·
[конвертер FLOAT и INT32](converter.md).
