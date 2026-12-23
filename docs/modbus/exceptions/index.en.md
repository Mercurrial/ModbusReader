---
seo_title: Modbus exception codes 01 to 0B explained with RTU and TCP examples
description: Decode a Modbus exception response, identify the original function and look up codes 01 through 0B. Compare a timeout, a CRC error and a gateway reply.
---

# Modbus exceptions

An exception is a reply from a server or gateway. It tells the client why
the usual response is missing and helps decide whether to retry.

## Reading an exception response { #format }

The exception PDU is **two bytes** long. The server sets bit 7 of the
requested function and follows it with an exception code.

```text
01 83 02 C0 F1
|  |  |  +---- CRC16
|  |  +------- exception 02 (illegal address)
|  +---------- 0x03 + 0x80
+------------- device 1
```

| Function requested (decimal) | Error response (hex) |
|---|---|
| 01 / 02 / 03 / 04 | 81 / 82 / 83 / 84 |
| 05 / 06 | 85 / 86 |
| 15 / 16 | 8F / 90 |

In [Modbus TCP](../tcp.md) the same `83 02` follows the MBAP header.
There is no trailing CRC.

[Decode the 83 02 example](../../tools/crc.md?example=exception-02){ .md-button }

## Exception code lookup { #codes }

| Hex | Name | What to check |
|---|---|---|
| [01](01-illegal-function.md) | Illegal Function | Supported functions and current operating mode |
| [02](02-illegal-data-address.md) | Illegal Data Address | Table, zero-based offset and last address in the block |
| [03](03-illegal-data-value.md) | Illegal Data Value | Quantity and byte count in the request |
| [04](04-server-device-failure.md) | Server Device Failure | Internal fault log for this operation |
| [05](05-acknowledge.md) | Acknowledge | Completion status of an accepted command |
| [06](06-server-device-busy.md) | Server Device Busy | When the server will be ready for a retry |
| [08](08-memory-parity-error.md) | Memory Parity Error | File record consistency with FC20/21, reference type 6 |
| [0A](0a-gateway-path-unavailable.md) | Gateway Path Unavailable | Route to the downstream network |
| [0B](0b-gateway-target-device-failed-to-respond.md) | Gateway Target Device Failed to Respond | Target address and downstream timeout |

Some manuals call 04 and 06 **Slave Device Failure** and **Slave Device Busy**.

## Exception, timeout or CRC error? { #vs-timeout }

| Observation | First check |
|---|---|
| Valid exception PDU | Look up the second byte above |
| No valid reply by the deadline | Check the device ID, serial settings and response time |
| RTU frame with a CRC mismatch | Check frame boundaries, noise and competing transmitters |

Follow the [troubleshooting guide](../../troubleshooting.md#timeout) for a silent device.

## Gateway errors { #gateways }

A TCP client may receive a perfectly valid reply even if the serial
device never saw the request. With 0A check the route first. With 0B check
the target ID and timing on the downstream link. A gateway may remap the
Unit ID. See [RTU over TCP and gateways](../rtu-over-tcp.md).

## In ModbusReader { #modbusreader }

The transaction log shows the error code. The [scanner](../../guide/scanner.md)
can detect a device even when it rejects a read. Use the
[slave simulator](../../guide/slave.md) to reproduce an unsupported function,
an address beyond the map or an invalid read quantity.

## See also { #see-also }

[Function codes](../functions/index.md) · [Modbus protocol](../index.md)

[Modbus Application Protocol V1.1b3, §7](https://www.modbus.org/file/secure/modbusprotocolspecification.pdf#page=47)
