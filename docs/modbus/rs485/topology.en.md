---
seo_title: RS-485 bus topology — daisy chain, star wiring and stub length
description: Why passive stars and long drops can cause RS-485 reflections, how to estimate a stub limit from driver rise time and when to split the bus into segments.
---

# Bus, stubs and stars

For two-wire Modbus RTU, start with a single trunk. Find its ends by following the cable route. The master’s position and device IDs do not define the ends.

## Compare two layouts { #layout }

```text
bus                           passive star
 LT----+---------+----LT             A
       |         |                   |
       A         B             B-----+-----C
                                     |
                                    PC
```

The trunk on the left has two ends and short drops. In a passive star a signal from any branch encounters several paths at the junction. The impedance changes and part of the signal returns. Reflected edges can overlap later transitions. Adding a [terminator](termination.md) to every branch increases the load.

## Estimate stub length from rise time { #stub }

TI suggests limiting the one-way propagation delay along a stub to roughly one tenth of the driver rise time. Use the fastest edge on the bus and the cable’s propagation velocity.

- A 100 ns rise time gives a delay budget of about 10 ns.
- At 0.20 m/ns this works out to about 2 m.
- A 20 ns edge reduces that estimate to 0.4 m.

The Modbus guide also gives a 20 m ceiling for an ordinary drop and `40 m / N` per drop for a tap with N branches. Four branches give 10 m each. The rise-time estimate is more restrictive in the first example. Reducing the baud rate may leave driver rise time unchanged.

## When to split a bus { #segments }

If three long runs already leave one cabinet, consider an active multiport repeater. Check termination, [loading](../rs485.md#loads) and [cable length](cable.md) separately for each independent port. A transparent repeater preserves the shared address space. Two devices with ID 1 can still reply at the same time.

[RS-485 overview](../rs485.md) · [Serial Line V1.02, §§3.4.2–3.4.3](https://www.modbus.org/file/secure/modbusoverserial.pdf#page=27) · [TI stub length guidelines](https://www.ti.com/lit/an/slla272d/slla272d.pdf#page=3)
