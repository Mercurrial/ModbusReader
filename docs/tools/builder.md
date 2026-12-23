---
seo_title: Конструктор запросов Modbus RTU онлайн с CRC16
description: Соберите кадр Modbus RTU для чтения или записи битов и регистров. Выберите функцию, адрес и данные, получите команду без CRC и полный пакет с контрольной суммой.
---

# Конструктор кадров RTU

Выберите функцию и введите [смещение с нуля](address.md). Для 40001 укажите FC03 и 0. Калькулятор работает локально и ничего не отправляет прибору.

<div class="mbt ym-hide-content">
<label for="mbt-fc">Функция</label>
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
<label for="mbt-unit">Прибор (1–247)</label>
<input id="mbt-unit" class="mbt-input" type="number" value="1" autocomplete="off" min="1" max="247">
<label for="mbt-offset">Смещение (0–65535 / hex)</label>
<input id="mbt-offset" class="mbt-input" type="text" value="0" autocomplete="off">
<label id="mbt-data-label" for="mbt-data">Количество</label>
<input id="mbt-data" class="mbt-input" type="text" value="2" autocomplete="off">
<div id="mbt-build-out" class="mbt-out" aria-live="polite"></div>
</div>

Для FC05 и FC15 введите биты подряд, слева направо по возрастанию адреса. Для FC06 и FC16 введите слова в hex через пробел. При смене функции поле получает учебный пример. Перед проверкой записи выберите [эмулятор](../guide/slave.md). В консоль вставляйте только строку «Команда».

[Все инструменты](index.md) · [Разбор кадра](crc.md) · [Modbus RTU](../modbus/rtu.md)
