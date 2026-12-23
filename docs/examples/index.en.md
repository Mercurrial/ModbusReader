---
seo_title: Examples — macros and Modbus RTU scenarios
description: Explore ModbusReader examples with a downloadable lab project, SCADA testing, register map import, Python macros, dashboard automation and RS-485 troubleshooting.
---

# Examples

Start with the [Modbus lab](lab.md) or try the [demo project](../quickstart.md#no-device).

<div class="grid cards" markdown>

-   :material-lan-connect:{ .lg .middle } [**Programming and integrations**](automation/index.md)

    ---

    Download a project and two Python macros. Connect an external client to the simulator and verify setpoint changes.

-   :material-language-python:{ .lg .middle } [**Macro examples**](macros.md)

    ---

    A setpoint sweep waiting for stabilisation, checking against a reference,
    readings into a table, waiting for an event with a timeout and reading by address.

-   :material-monitor-dashboard:{ .lg .middle } [**Testing a SCADA with the emulator**](test-scada.md)

    ---

    ModbusReader pretends to be the device: debug a SCADA, HMI or PLC with no
    hardware, even on one PC with com0com.

-   :material-file-excel:{ .lg .middle } [**A map from a datasheet**](datasheet-import.md)

    ---

    A register table from a PDF or Excel → a ModbusReader map in a couple of
    minutes, no retyping, no off-by-one.

-   :material-transit-connection-variant:{ .lg .middle } [**Dashboard automation**](dashboard-automation.md)

    ---

    Timer → gate → button: turn the fan on when it overheats, without a line
    of code.

-   :material-sine-wave:{ .lg .middle } [**Debugging an RS-485 line**](line-debugging.md)

    ---

    Timeouts, CRC errors, exceptions: finding the cause with the statistics,
    the log and the sniffer.

</div>

Have a good scenario or macro of your own? Share it in
[Discussions](https://github.com/Mercurrial/ModbusReader/discussions) — the
best ones end up here.
