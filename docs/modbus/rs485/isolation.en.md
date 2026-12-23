---
seo_title: RS-485 grounding, shield connections, isolation and surge protection
description: Distinguish signal common, cable shield and protective earth on an RS-485 link. Check the isolation barrier and compare ESD, burst and surge ratings for a field port.
---

# Grounding and isolation between cabinets

A pair of devices works on the bench but drops out when a motor starts in another cabinet. Draw both ends of the link, including supplies, shields and chassis connections. Correct pair polarity still leaves a question about voltage relative to each receiver's local reference.

## Three different circuits { #common }

| Label | Purpose | Check |
| --- | --- | --- |
| Common, C, SG | Signal reference | Connection to supply return and side of isolation barrier |
| Shield, SH | Cable screen | Chassis termination in the site design |
| PE | Protective earth | Required equipment bonding |

The receiver detects `VD1 − VD0`. The average `(VD1 + VD0) / 2` relative to its Common is the common-mode voltage. With 2 V and 1 V on the pair, the difference is 1 V. Shift both by 10 V and the difference stays the same while the average rises from 1.5 V to 11.5 V. Compare that with the receiver's operating range.

The [Modbus guide, §3.4.4](https://www.modbus.org/file/secure/modbusoverserial.pdf#page=27) calls for bonding Common to protective ground, preferably at one point for the entire bus. For the shield, [§3.6](https://www.modbus.org/file/secure/modbusoverserial.pdf#page=32) specifies grounding one end of each cable. Check the site design, existing bonds and equipment instructions. Never lift PE to troubleshoot noise. Leave cabinet wiring to qualified personnel with power isolated.

## Trace the isolation barrier { #barrier }

```text
PC / USB       | isolation |       bus
UART ----------| signals   |---- transceiver ---- D1 / D0
supply --------| DC/DC     |---- bus supply ----- Common
```

Check the signal path and the bus-side power supply. A shared return can bypass the barrier. Common in this diagram belongs to the field side. Check both the continuous working voltage and the insulation test rating. See [Analog Devices AN-727](https://www.analog.com/en/resources/app-notes/an-727.html).

## Transients and surge protection { #surge }

For outdoor runs, check which tests cover the actual line port. Electrostatic discharge (IEC 61000-4-2), fast transient bursts (-4-4) and surge (-4-5) have separate tests. Compare levels, coupling method and performance criteria. A single kV figure on a label leaves these details open. Cable entry protection and bonding depend on the site and route. See [AN-1161](https://www.analog.com/en/resources/app-notes/an-1161.html).

## In ModbusReader { #check }

Correlate [communication errors](../../examples/line-debugging.md) with cabinet events. If every node behind one repeater drops out together, check its supply and the affected [segment](topology.md). Choose an [isolated adapter](adapters.md) for a bench comparison.

[RS-485 overview](../rs485.md)
