---
seo_title: Connect a SCADA, HMI or PLC client to the ModbusReader simulator
description: Map holding registers 40001 and 40003 in a Modbus TCP client, check float word order, scale an integer, verify FC06 writes and reproduce exception 02 or a timeout.
---

# Connect an external Modbus TCP client

[Start the practice server](index.md#setup). The external client initiates requests. You can leave polling off in ModbusReader while the simulator is running.

## Connection settings { #connection }

Select **Modbus TCP** with an MBAP header. RTU over TCP uses different framing. For a client on the same PC use `127.0.0.1`, port `1502`, Unit ID `1` and a `500` ms timeout. Start with one request per second and retries disabled.

For a separate HMI or PLC, use an isolated test network. Select **Whole network** in the [simulator](../../guide/slave.md#tcp) and restart the server. Enter the IP of the ModbusReader PC on the panel. Its own `127.0.0.1` points back to the panel. Restrict inbound access to the test client. The simulator accepts writes even to registers marked `R` in the map. Keep the port off the public internet. Restore local access after testing.

## Two holding register tags { #tags }

| Tag | Zero-based offset | One-based number | 4xxxx reference | Decoding | Result |
| --- | --- | --- | --- | --- | --- |
| Temperature | 0 | 1 | 40001 | FLOAT32, ABCD, 2 words | 24.6 °C |
| Setpoint | 2 | 3 | 40003 | UINT16 × 0.1 | 25.0 °C |

Choose the [address convention](../../tools/address.md) that matches the client field. Confirm the actual offset in the simulator log. An FC03 block read of three words starting at zero should return these data bytes.

```text
41 C4 CC CD | 00 FA
   24.6     |  250
```

If the temperature bytes arrive as `CC CD 41 C4`, check the driver's word swap setting. A reading of 250 instead of 25 needs a 0.1 multiplier. A reading of 2.5 suggests scaling was applied twice.

## Write and verify with a fresh read { #write }

1. Verify the destination is the practice simulator. Enable writes only on the test client's `Setpoint` tag.
2. Send FC06 to offset 2 with raw value 260 (`01 04`). If the driver converts engineering units back to raw values, enter 26.0 °C. Look for PDU `06 00 02 01 04` in the log.
3. Issue a new FC03 read of one word at offset 2. Expect 260. This rules out a cached display value. You can also run the [change detection macro](macros.md#watch).
4. Restore 250 and read back 25.0 °C.

## Test two failure modes { #faults }

- **Invalid range.** Send a single FC03 request for four words from zero. Offset 3 is undefined. Reply `83 02` indicates [exception 02](../../modbus/exceptions/02-illegal-data-address.md). Check whether the driver groups tags across a gap.
- **Late reply.** Stop the server, set the response delay to 1500 ms and restart. Repeat a valid read with a 500 ms timeout. The client should stop waiting before the reply arrives. Restore zero delay, restart the server and reconnect.

For serial clients see [testing SCADA with a pair of COM ports](../test-scada.md).
