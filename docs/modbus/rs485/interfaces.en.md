---
seo_title: Modbus RTU on RS-232, RS-422 and two-wire or four-wire RS-485
description: Compare TX and RX wiring, balanced pairs and driver sharing before choosing a Modbus RTU converter. Check whether a four-wire port supports multiple responding devices.
---

# RS-232, RS-422 and RS-485

**Modbus RTU** tells you how messages are framed. Before choosing a cable, find the electrical interface and port mode in the manual. Even matching DB9 connectors can have different pinouts.

## Which nodes can transmit? { #drivers }

| Interface | Data signals | Drivers |
| --- | --- | --- |
| RS-232 | TXD and RXD relative to signal ground | Two devices with a separate circuit in each direction |
| RS-422 | One balanced pair per direction | One driver and up to 10 receivers per pair |
| Two-wire RS-485 | One shared pair | Multiple drivers taking turns |
| Four-wire RS-485 | Separate request and reply pairs | Only the addressed device drives the return pair |

For RS-232 check the DTE/DCE roles. A transmitter on one port must reach a receiver on the other. Two DTE ports usually require a null-modem cable. Check flow control lines as well. A logic-level UART needs a suitable level converter. The 120 Ω termination used on balanced pairs does not apply to RS-232.

## Two pairs and one master { #four-wire }

```text
master                  device 1         device 2
TXD1/TXD0 ================ RX ============= RX
RXD1/RXD0 ================ TX ============= TX
Common ------------------- C -------------- C
```

This is four-wire RS-485. Preserve [polarity](polarity.md) within each pair. A device must release the return pair after replying. Two permanently enabled RS-422 drivers connected together can contend even if the Modbus addresses differ. Check the port capabilities against [AN-960](https://www.analog.com/en/resources/app-notes/an-960.html) and the equipment manual.

## Can I use a two-wire adapter? { #adapter }

If the port has a 2W/4W selector, follow the manufacturer's two-wire diagram. For a fixed four-wire interface use a matching adapter or an active converter. Avoid bridging TX and RX without an explicit wiring diagram. Review [termination](termination.md) for each pair separately.

## In ModbusReader { #check }

Select the [serial port](../../connect.md), set the [RTU format](../rtu.md#serial) and read one register. If requests go out but no replies arrive on a four-wire link, trace the return path from the instrument's TX to the master's RX.

[RS-485 overview](../rs485.md) · [Serial Line V1.02, §§3.3.3, 3.5](https://www.modbus.org/file/secure/modbusoverserial.pdf#page=23)
