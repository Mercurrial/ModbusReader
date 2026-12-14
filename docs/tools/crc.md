---
seo_title: Калькулятор CRC Modbus RTU онлайн и разбор кадра Modbus RTU и TCP
description: Калькулятор CRC16 Modbus RTU и декодер пакетов RTU и TCP. Проверьте контрольную сумму, разберите функцию, адреса и исключения, скопируйте готовый кадр.
---

# Калькулятор CRC и разбор кадра

Введите кадр Modbus RTU в шестнадцатеричном виде — **без CRC**, чтобы
посчитать контрольную сумму, или **с CRC**, чтобы проверить её. Ниже
появится расшифровка: адрес прибора, функция, адрес, количество, данные.
Кадр [Modbus TCP](../modbus/tcp.md) с заголовком MBAP инструмент тоже
узнает и разберёт — CRC в нём нет.

<div class="mbt ym-hide-content">
<label for="mbt-mode">Режим</label>
<select id="mbt-mode" class="mbt-input">
<option value="auto">Авто · RTU / TCP</option>
<option value="check">Проверить CRC кадра RTU</option>
<option value="raw">Добавить CRC</option>
</select>
<label for="mbt-crc-in">Кадр (hex)</label>
<input id="mbt-crc-in" class="mbt-input" type="text" value="01 03 00 00 00 02" spellcheck="false" autocomplete="off">
<div aria-live="polite" id="mbt-crc-out" class="mbt-out"></div>
</div>

Пробелы, запятые и `0x` можно ставить как угодно; каждый байт — две цифры.
Кадр и контрольная сумма обрабатываются локально в вашем браузере.

Для пакета с известной CRC выберите **Проверить CRC кадра RTU**. В режиме «Авто» неверная сумма может выглядеть как часть данных или заголовок TCP.

[Собрать запрос](builder.md) · [Пример TCP](crc.md?example=tcp-read) · [Исключение 02](crc.md?example=exception-02) · [Стенд без прибора](../examples/lab.md)

## Как считается CRC Modbus

CRC-16/MODBUS: полином `0xA001` (отражённый `0x8005`), начальное значение
`0xFFFF`, без финального XOR. Два байта CRC добавляются в конец кадра
**младшим байтом вперёд**: для `01 03 00 00 00 02` CRC равен `0x0BC4`, а в
кадре идут байты `C4 0B`.

```python
def crc16_modbus(data: bytes) -> int:
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return crc

frame = bytes.fromhex("010300000002")
crc = crc16_modbus(frame)
packet = frame + bytes([crc & 0xFF, crc >> 8])   # 01 03 00 00 00 02 C4 0B
```

Прибор молча отбрасывает кадр с неверной CRC — поэтому ошибка в одном байте
выглядит как «прибор не отвечает». Структура кадра разобрана в разделе
[Modbus RTU](../modbus/rtu.md), алгоритм CRC с кодом на C, Python и
JavaScript — в [CRC-16 Modbus](../modbus/crc.md), коды функций и
исключений — в [Функции и ошибки](../modbus/functions/index.md).

## В программе

В ModbusReader CRC считать не нужно: [консоль](../guide/console.md)
добавляет её к любому кадру сама, журнал обмена расшифровывает каждый кадр, а
[сниффер](../guide/sniffer.md) помечает кадры с неверной CRC.

Другие инструменты: [конвертер FLOAT и INT32](converter.md) ·
[адреса 40001 ↔ 0x0000](address.md).
