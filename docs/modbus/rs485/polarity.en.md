---
seo_title: RS-485 A/B polarity and Modbus D1, D0, D+ and D− labels
description: Match RS-485 terminals using two pinout tables, identify data and power pins and confirm Modbus RTU communication with a read request on a single-device bench.
---

# Match A/B to D1 and D0

Your adapter has A and B terminals. The instrument has D+ and D−. To map them reliably, find the pinout and polarity definition for each connector.

## Labels in the Modbus guide { #labels }

[Serial Line V1.02, §3.3.2](https://www.modbus.org/file/secure/modbusoverserial.pdf#page=22) gives this mapping for a two-wire link.

| Modbus signal | EIA label in the guide | While transmitting a binary one |
| --- | --- | --- |
| D1 | B/B′ | Higher potential |
| D0 | A/A′ | Lower potential |
| Common | C/C′ | Reference conductor |

Some vendors reverse the A/B labels. Check how each manual defines + and −. The idle level depends on [line bias](termination.md#bias), so an idle voltage alone cannot identify unknown pins.

## Example with two manuals { #example }

Suppose the adapter manual explicitly lists `A = D1` and `B = D0`, while the instrument uses the table above. Fill in the middle column for each signal.

```text
adapter        signal        device
 A  ------------ D1 ------------ B
 B  ------------ D0 ------------ A
 SG ----------- Common --------- C
```

The letters cross because of these particular definitions. Build a fresh table for a different pair of devices. Check whether each drawing shows the mating face or the wiring side, the pin numbers and any supply pins. Leave unidentified terminals disconnected. Isolate bench power before rewiring.

## In ModbusReader { #check }

1. Use one adapter and one device on the bench. Check [Common and isolation](isolation.md), two-wire mode and [port settings](../../connect.md).
2. Read one known holding register with FC03 at the documented device address. Avoid broadcast address zero for this check.
3. A reply with the expected address and valid CRC confirms communication, even for exception 02. If nothing replies, check [adapter direction control](adapters.md) and RTU mode. A timeout alone cannot establish reversed polarity.

[RS-485 overview](../rs485.md)
