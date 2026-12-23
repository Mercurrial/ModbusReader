---
seo_title: Примеры — макросы и сценарии работы с Modbus RTU
description: Примеры ModbusReader с готовым проектом для работы без прибора, проверкой SCADA, импортом карты из паспорта, макросами на Python и разбором неисправностей RS-485.
---

# Примеры

Начните с [практикума Modbus](lab.md) или откройте [демопроект](../quickstart.md#no-device).

<div class="grid cards" markdown>

-   :material-lan-connect:{ .lg .middle } [**Программирование и интеграции**](automation/index.md)

    ---

    Скачайте проект и два макроса Python. Подключите внешний клиент к эмулятору и проверьте, как меняется уставка.

-   :material-language-python:{ .lg .middle } [**Примеры макросов**](macros.md)

    ---

    Перебор уставок с ожиданием стабилизации, сверка с эталоном, замеры в
    таблицу, ожидание события с таймаутом и чтение по адресу.

-   :material-monitor-dashboard:{ .lg .middle } [**Проверка SCADA эмулятором**](test-scada.md)

    ---

    ModbusReader притворяется прибором: отладка SCADA, панели или ПЛК без
    железа, в том числе на одном компьютере через com0com.

-   :material-file-excel:{ .lg .middle } [**Карта из паспорта прибора**](datasheet-import.md)

    ---

    Таблица регистров из PDF или Excel → карта ModbusReader за пару минут,
    без перепечатки и сдвига адресов на единицу.

-   :material-transit-connection-variant:{ .lg .middle } [**Автоматика на дашборде**](dashboard-automation.md)

    ---

    Таймер → условие → кнопка: включить вентилятор при перегреве без
    единой строчки кода.

-   :material-sine-wave:{ .lg .middle } [**Отладка линии RS-485**](line-debugging.md)

    ---

    Таймауты, ошибки CRC, исключения: как найти причину по статистике,
    журналу и снифферу.

</div>

Есть свой удачный сценарий или макрос? Поделитесь в
[Discussions](https://github.com/Mercurrial/ModbusReader/discussions) — лучшие
попадут сюда.
