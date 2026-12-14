---
seo_title: Modbus glossary — PDU, ADU, MBAP, Unit ID, register and coil
description: Look up key Modbus terms with short examples. Find the difference between a client and a server, a PDU and an ADU, a register and a coil, or a timeout and an exception.
---

# Modbus glossary

[Modbus overview](modbus/index.md)

## Client (master) { #client }

Starts the exchange. A PC reading a controller’s temperature is a client.

## Server (slave) { #server }

Processes the request and returns data or an exception. One device may expose several tables.

## Unit ID { #unit-id }

A byte in the TCP header. A gateway can use it to route the request to a serial device.

## PDU { #pdu }

The function and its data. In `03 00 00 00 02` the read function precedes the offset and quantity.

## ADU { #adu }

A complete Modbus message. An RTU ADU consists of an address, a PDU and a CRC.

## MBAP { #mbap }

The seven-byte [Modbus TCP header](modbus/tcp.md) carrying transaction ID, protocol ID, length and Unit ID.

## Register { #register }

A 16-bit word. FC03 reads holding registers and FC04 reads input registers.

## Coil { #coil }

A single bit with read function 01 and write functions 05 and 15. FC02 reads discrete inputs.

## Offset { #offset }

A zero-based address within a table. In [Modicon notation](modbus/addressing.md) 40001 maps to offset zero.

## Byte order { #byte-order }

How bytes are arranged in registers. Swapping the two words of a [FLOAT](modbus/data-types.md#ieee) changes ABCD to CDAB.

## CRC { #crc }

The RTU 16-bit checksum, transmitted low byte first. [Verify a frame](tools/crc.md).

## LRC { #lrc }

The one-byte [Modbus ASCII](modbus/ascii.md) checksum encoded as two hex characters.

## Exception { #exception }

A reply with bit 7 of the function set and an [error code](modbus/exceptions/index.md). For example, `83 02` rejects the requested FC03 address range.

## Timeout { #timeout }

The expected reply did not arrive by the client deadline. [Compare with an exception](examples/lab.md#timeout).
