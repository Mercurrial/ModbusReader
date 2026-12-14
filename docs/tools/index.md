---
seo_title: Онлайн-инструменты Modbus — калькулятор CRC, конвертер FLOAT, адреса 40001
description: Инструменты Modbus в браузере. Соберите запрос RTU, проверьте CRC и LRC, разберите кадр TCP, переведите адреса и значения FLOAT, рассчитайте время опроса.
---

# Онлайн-инструменты

Инструменты обрабатывают кадры, значения регистров и адреса локально в вашем браузере.

<div class="grid cards" markdown>

-   :material-shield-check:{ .lg .middle } [**Калькулятор CRC и разбор кадра**](crc.md)

    ---

    CRC16 Modbus для любого кадра, проверка готового пакета и расшифровка:
    адрес прибора, функция, регистры, исключение.

-   :material-swap-horizontal:{ .lg .middle } [**Конвертер FLOAT и INT32**](converter.md)

    ---

    Значение → регистры и регистры → значение во всех порядках байт: ABCD,
    CDAB, BADC, DCBA. FLOAT, DOUBLE, INT16…INT64.

-   :material-map-marker:{ .lg .middle } [**Адреса 40001 ↔ 0x0000**](address.md)

    ---

    Нотация Modicon, адрес протокола с нуля, номер с единицы, hex и dec,
    функции чтения и записи.

-   :material-code-braces: [**Конструктор кадра RTU**](builder.md)

    ---

    Соберите запрос чтения или записи и скопируйте пакет с CRC.

-   :material-format-letter-case: [**Калькулятор LRC**](lrc.md)

    ---

    Рассчитайте LRC или проверьте готовую строку Modbus ASCII.

-   :material-timer-outline: [**Время опроса RTU**](timing.md)

    ---

    Узнайте паузы t1.5, t3.5 и оцените число опросов в секунду.

</div>

[Практикум без прибора](../examples/lab.md)
