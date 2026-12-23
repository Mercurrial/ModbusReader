---
seo_title: ModbusReader automation lab with Python macros and a Modbus TCP client
description: Download a ModbusReader project, start a local Modbus TCP simulator and test a Python macro or a SCADA client against a temperature and a writable setpoint.
---

# Programming and integrations

Use ModbusReader to simulate a temperature controller. Its reading stays at 24.6 °C while you change the setpoint. This makes it easy to check whether a client reads the right value and detects a deviation.

[Download bench.mbproj](bench.mbproj){ .md-button .md-button--primary download }

## Start the practice server { #setup }

1. Stop any previous simulator using port 1502. Open the downloaded [project](../../guide/projects.md) (++ctrl+o++) in ModbusReader.
2. Open the [slave simulator](../../guide/slave.md#tcp) (++ctrl+9++). Select **Modbus TCP → This PC only**, port `1502`, device ID `1` and response delay `0` ms.
3. Click **Start**. Check the initial values `Temperature = 24.6` and `Setpoint = 250` in the table. If another program owns the port, choose a free port and change it on the server and all clients.

```text
ModbusReader Python ----+
                        +-- TCP 127.0.0.1:1502 --> ModbusReader Slave (ID 1)
SCADA / HMI ------------+
```

## Choose a task { #paths }

| Task | What to run | Expected result |
| --- | --- | --- |
| [Write a Python macro](macros.md) | The built-in ModbusReader client and macro editor | Five tolerance checks and a report for Excel |
| [Connect an external client](clients.md) | Your system’s Modbus TCP driver | Two tags with different types and a verified write |
| [Detect a SCADA write](macros.md#watch) | Both clients together | Time of detection, previous and new values |

The [introductory lab](../lab.md) serves two words of temperature data. This project adds a third word for the setpoint. To trigger exception 02 here, request **four** words from offset zero.

When finished, restore the setpoint to 250, disconnect the clients and stop the simulator.
