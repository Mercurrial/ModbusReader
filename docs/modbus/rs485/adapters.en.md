---
seo_title: Choosing a USB to RS-485 adapter with CH340, CP2102 or FTDI
description: Check the transceiver, automatic direction control, isolation and echo on a USB to RS-485 adapter. Diagnose missing COM ports and replies that lose their first bytes.
---

# Choose a USB to RS-485 adapter

Two boards may both say CH340. One exposes logic-level TXD and RXD pins while the other has terminals for a balanced pair. Two-wire Modbus RTU needs an adapter with an RS-485 transceiver.

```text
USB -> [USB/UART] -> TXD, RXD -> [RS-485] -> D1, D0
                         +-----> DE / RE
```

## Read the product specification { #selection }

[CH340](https://www.wch-ic.com/downloads/CH340DS1_PDF.html) and [CP2102](https://www.silabs.com/interface/usb-bridges/classic/device.cp2102) identify USB to UART bridges. FTDI offers [complete USB to RS-485 cables](https://ftdichip.com/wp-content/uploads/2023/07/DS_USB_RS485_CABLES.pdf#page=2), for example. Compare the finished products.

| Specification | Why it matters |
| --- | --- |
| Two-wire half duplex with automatic direction control | The adapter must release the pair after transmitting |
| Operating system and driver support | A serial port should appear after installation |
| Pinout, LT and bias switches | A fixed [termination](termination.md) is awkward halfway along a bus |
| [Isolation](isolation.md) and bus-side power | Check for a path between the PC and the field side |
| Local echo mode | Receiving your own request can interfere with reply parsing |

## After the last byte { #direction }

The adapter asserts DE to enable its driver. Releasing it before the last stop bit can corrupt the request tail. Holding it too long or enabling the receiver too late can lose the start of a fast reply.

Compare simulator response delays of 0 and 20 ms with the same client timeout, for example 500 ms. If adding delay helps, check direction switching and repeat with another adapter. One good run cannot isolate the cause.

## In ModbusReader { #check }

- **Port missing.** Compare the [port list](../../connect.md) before and after connecting. Check the bridge model and driver.
- **Port busy.** Stop the other program or simulator that owns the port. An [RTU bench](../../examples/test-scada.md) needs two ports.
- **Request echoed back.** Try FC03 for one word. An RTU request is 8 bytes and a normal reply is 7. FC06 is a poor echo test because its normal reply repeats the request.
- **No reply.** Check port mode, [polarity](polarity.md) and device address.

[RS-485 overview](../rs485.md)
