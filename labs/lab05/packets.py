"""Inspect OpenPGP packet framing and legacy format fields, without decrypting.

Cryptographic operations and signature checks stay in GnuPG. This small parser
lets the laboratory check actual encoded versions instead of trusting options
or depending only on human-readable --list-packets labels.
"""
from __future__ import annotations
import base64
from dataclasses import dataclass
import hashlib

MAX_PACKET_BYTES = 64 * 1024 * 1024


@dataclass(frozen=True)
class Packet:
    tag: int
    body: bytes
    start: int
    end: int
    spans: tuple[tuple[int, int], ...]

    def encoded_body_offset(self, index: int) -> int:
        """Map a body byte to its encoded offset, including partial framing."""
        if not 0 <= index < len(self.body):
            raise ValueError("Body index is outside this packet")
        for start, length in self.spans:
            if index < length:
                return start + index
            index -= length
        raise ValueError("Invalid packet span map")


def binary_data(data: bytes) -> bytes:
    """Decode armor for structural inspection; GnuPG checks imported objects."""
    if not data.startswith(b"-----BEGIN PGP "):
        return data
    lines = data.splitlines()
    try:
        first = next(i for i, line in enumerate(lines[1:], 1) if not line.strip()) + 1
    except StopIteration as error:
        raise ValueError("Armor has no header separator") from error
    encoded = []
    ended = False
    for line in lines[first:]:
        if line.startswith(b"-----END PGP "):
            ended = True
            break
        if line.startswith(b"="):
            continue  # Armor CRC is separate from cryptographic integrity.
        if line.strip():
            encoded.append(line.strip())
    if not ended:
        raise ValueError("Armor has no closing delimiter")
    try:
        return base64.b64decode(b"".join(encoded), validate=True)
    except ValueError as error:
        raise ValueError("Malformed armored packet data") from error


def _read(data: bytes, offset: int, size: int) -> tuple[bytes, int]:
    if size < 0 or offset + size > len(data):
        raise ValueError("Truncated OpenPGP packet")
    return data[offset:offset + size], offset + size


def _new_length(data: bytes, offset: int) -> tuple[int, bool, int]:
    raw, offset = _read(data, offset, 1)
    first = raw[0]
    if first < 192:
        return first, False, offset
    if first < 224:
        second, offset = _read(data, offset, 1)
        return ((first - 192) << 8) + second[0] + 192, False, offset
    if first == 255:
        value, offset = _read(data, offset, 4)
        return int.from_bytes(value, "big"), False, offset
    return 1 << (first & 31), True, offset


def read_packets(encoded: bytes) -> list[Packet]:
    data = binary_data(encoded)
    offset = 0
    packets = []
    while offset < len(data):
        start = offset
        header = data[offset]
        offset += 1
        if not header & 0x80:
            raise ValueError("Invalid OpenPGP packet header")
        pieces, spans = [], []
        total = 0
        if header & 0x40:
            tag = header & 0x3f
            partial = True
            while partial:
                size, partial, offset = _new_length(data, offset)
                total += size
                if total > MAX_PACKET_BYTES:
                    raise ValueError("Packet exceeds the laboratory inspection limit")
                spans.append((offset, size))
                piece, offset = _read(data, offset, size)
                pieces.append(piece)
        else:
            tag = (header >> 2) & 15
            length_type = header & 3
            if length_type == 3:
                size = len(data) - offset
            else:
                value, offset = _read(data, offset, (1, 2, 4)[length_type])
                size = int.from_bytes(value, "big")
            if size > MAX_PACKET_BYTES:
                raise ValueError("Packet exceeds the laboratory inspection limit")
            spans.append((offset, size))
            piece, offset = _read(data, offset, size)
            pieces.append(piece)
        packets.append(Packet(tag, b"".join(pieces), start, offset, tuple(spans)))
    return packets


def _mpi(data: bytes, offset: int) -> tuple[int, int]:
    prefix, offset = _read(data, offset, 2)
    bits = int.from_bytes(prefix, "big")
    _, offset = _read(data, offset, (bits + 7) // 8)
    return bits, offset


def public_key_fields(packet: Packet) -> dict:
    if packet.tag not in {6, 14} or len(packet.body) < 6:
        raise ValueError("Expected a public primary key or subkey")
    body = packet.body
    if body[0] != 4 or body[5] != 1:
        raise ValueError("The compatibility exercise requires v4 general RSA keys")
    bits, offset = _mpi(body, 6)
    _, offset = _mpi(body, offset)
    if offset != len(body) or len(body) > 65535:
        raise ValueError("Unexpected RSA public-key encoding")
    fingerprint = hashlib.sha1(b"\x99" + len(body).to_bytes(2, "big") + body).hexdigest().upper()
    return {"tag": packet.tag, "version": 4, "algorithm": 1,
            "bits": bits, "fingerprint": fingerprint, "long_key_id": fingerprint[-16:]}


def _signature_subpackets(encoded: bytes) -> list[tuple[int, bytes]]:
    result = []
    offset = 0
    while offset < len(encoded):
        size, partial, offset = _new_length(encoded, offset)
        if partial or size < 1:
            raise ValueError("Invalid signature subpacket length")
        body, offset = _read(encoded, offset, size)
        result.append((body[0] & 0x7f, body[1:]))
    return result


def signature_fields(packet: Packet) -> dict:
    if packet.tag != 2 or len(packet.body) < 6 or packet.body[0] != 4:
        raise ValueError("Expected a v4 Signature packet")
    body = packet.body
    hashed_size = int.from_bytes(body[4:6], "big")
    hashed, offset = _read(body, 6, hashed_size)
    raw, offset = _read(body, offset, 2)
    _, offset = _read(body, offset, int.from_bytes(raw, "big"))
    _, offset = _read(body, offset, 2)  # Signed-hash prefix, not a signature check.
    if offset >= len(body):
        raise ValueError("Signature packet has no signature material")
    subpackets = _signature_subpackets(hashed)
    flags = [value[0] for kind, value in subpackets if kind == 27 and value]
    features = [value[0] for kind, value in subpackets if kind == 30 and value]
    return {"version": body[0], "signature_type": body[1], "algorithm": body[2],
            "hash_algorithm": body[3], "key_flags": flags, "features": features}


def encrypted_fields(encoded: bytes) -> dict:
    packets = read_packets(encoded)
    pkesk = [packet for packet in packets if packet.tag == 1]
    data = [packet for packet in packets if packet.tag == 18]
    if not pkesk or len(data) != 1 or len(packets) != len(pkesk) + 1 or packets[-1].tag != 18:
        raise ValueError("Expected PKESK packets followed by one SEIPD packet")
    for packet in pkesk:
        if len(packet.body) < 12 or packet.body[0] != 3 or packet.body[9] != 1:
            raise ValueError("Expected PKESK v3 with general RSA algorithm 1")
    if not data[0].body or data[0].body[0] != 1:
        raise ValueError("Expected SEIPD version 1")
    return {"pkesk_count": len(pkesk), "pkesk_version": 3,
            "seipd_count": 1, "seipd_version": 1,
            "recipient_key_ids": [packet.body[1:9].hex().upper() for packet in pkesk]}
