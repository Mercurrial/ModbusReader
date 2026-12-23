---
seo_title: RS-485 termination and bias — when to use 120 ohms
description: Locate both ends of a Modbus RS-485 bus, account for built-in termination and estimate idle voltage with a worked example using two 120 ohm terminators.
---

# Termination and bias

**Termination** reduces reflections at cable ends. **Bias** sets the idle state when all drivers release the pair. A switch labelled TERM may control only termination. Check the device schematic.

## Where the terminators go { #ends }

```text
     LT                 USB                  LT
      |                  |                   |
 [device 1]==============+==============[device 2]
```

Each LT bridges D1 and D0. Here the PC sits in the middle of the trunk. Enabling termination in its adapter would add a third load. Terminate the two physical ends of a passive trunk and leave [drops](topology.md) unterminated.

Match the cable impedance and manufacturer’s circuit. Two 120 Ω resistors are common on a 120 Ω cable. The Modbus guide also describes a 150 Ω resistor and a series resistor-capacitor network. These circuits behave differently at DC.

## Why 60 ohms appears in checks { #parallel }

Two ideal 120 Ω resistors in parallel present 60 Ω at DC. Add a third and the result drops to 40 Ω, requiring more drive current for the same voltage. Cable resistance, receiver inputs, capacitors and bias networks affect actual readings. A 60 Ω reading alone cannot certify a link.

## Estimating idle voltage { #bias }

Where external polarization is required, the Serial Line V1.02 circuit uses one bias network per segment. D1 is pulled up to 5 V and D0 down to Common. Check for built-in networks and the fail-safe behaviour of every receiver first.

For two 560 Ω bias resistors and a 60 Ω equivalent termination, a simplified divider gives `5 × 60 / (560 + 60 + 560) ≈ 0.254 V` across the idle pair. Input loads and tolerances change that result. Compare the worst case with receiver thresholds and the required noise margin.

## In ModbusReader { #check }

Compare [identical read runs](../../examples/line-debugging.md) before and after changing one bench setting. A CRC error alone cannot identify the right termination. Check the [cable](cable.md) and [line labels](polarity.md).

[RS-485 overview](../rs485.md) · [Serial Line V1.02, §§3.4.5–3.4.6](https://www.modbus.org/file/secure/modbusoverserial.pdf#page=27) · [TI RS-485 Design Guide, §6](https://www.ti.com/lit/an/slla272d/slla272d.pdf#page=3)
