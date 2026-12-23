---
seo_title: ModbusReader Python macros for setpoint checks and change detection
description: Run two Python macros in ModbusReader to check five readings, detect a setpoint change from an external client and export the results to CSV or Excel.
---

# Check a setpoint with Python macros

Start the [practice server](index.md#setup). On the ModbusReader connection card, verify Modbus TCP, `127.0.0.1:1502` and Unit ID 1. Press ++f5++. The app now runs both ends of the connection. Macros use the client side.

Go to **Macros** (++ctrl+m++). Paste one script or use **Open** to load the download. Review the code before running it. Both scripts only read registers and use commands provided by the [built-in macro engine](../../guide/macros.md).

## Take five samples and check the tolerance { #check }

[Download check.py](macros/check.py){ .md-button download }

```python
for i in range(1, 6):
    t = read("Temperature")
    raw = read("Setpoint")
    target = round(raw * 0.1, 1)
    record(sample=i, time=timestamp(), temperature=round(t, 1),
           setpoint=target, status="OK" if abs(t - target) <= 0.5 else "CHECK")
    if i < 5:
        wait(0.2)
```

Click **Run**. Expect five rows. The temperature arrives as a float, while `read("Setpoint")` returns the integer 250. Apply the profile multiplier once in the script. At 24.6 °C measured and 25.0 °C requested, the difference is 0.4 °C. All five rows should show `OK` for a tolerance of ±0.5 °C.

The 0.2 s wait starts after both reads. Background polling may run between them. Export the table to CSV or XLSX before the next run to keep the report.

## Detect a change from another client { #watch }

[Download watch.py](macros/watch.py){ .md-button download }

```python
initial = read("Setpoint")
for i in range(30):
    wait(0.5)
    current = read("Setpoint")
    if current != initial:
        record(time=timestamp(), event="CHANGE", before=initial, after=current)
        break
else:
    record(time=timestamp(), event="UNCHANGED", before=initial, after=initial)
```

1. Prepare a [write in the external client](clients.md#write) or open the emulator table. Start with `Setpoint` at 250.
2. Run the second macro. A couple of seconds later write 260. For a single-app test, double-click the value in the emulator table to edit it.
3. Expect one `CHANGE` row with 250 → 260. Run the first script again. At 26.0 °C it should report `CHECK`.
4. Restore 250 and run the watcher without making a change. It reports `UNCHANGED` after 30 checks, about 15 seconds plus communication time.

A change that reverses between samples may go unnoticed. Inspect the emulator log to identify the request that changed the setpoint.

## If a script stops { #errors }

Check the project map for the names `Temperature` and `Setpoint`. If the connection drops, export the rows collected so far and inspect the log. Resolve the [timeout](../../troubleshooting.md#timeout) before restarting. See [more macro examples](../macros.md) for other tasks.
