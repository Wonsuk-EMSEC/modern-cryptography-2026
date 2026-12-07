"""Packet inspection regressions; run in the course Docker container."""
import unittest
from labs.lab05.packets import encrypted_fields, read_packets, signature_fields


def packet(tag: int, body: bytes) -> bytes:
    if len(body) >= 192:
        raise ValueError('Small synthetic packet only')
    return bytes([0xc0 | tag, len(body)]) + body


class PacketInspectionTests(unittest.TestCase):
    def test_partial_lengths_preserve_body_and_encoded_offsets(self):
        # A two-octet partial chunk, then a final three-octet chunk.
        encoded = bytes([0xd2, 0xe1, 1, 10, 3, 20, 30, 40])
        observed = read_packets(encoded)
        self.assertEqual([p.tag for p in observed], [18])
        self.assertEqual(observed[0].body, bytes([1, 10, 20, 30, 40]))
        self.assertEqual(observed[0].encoded_body_offset(4), 7)
        with self.assertRaises(ValueError):
            observed[0].encoded_body_offset(5)

    def test_truncated_and_oversized_packet_headers_are_rejected(self):
        for encoded in (b'\xc1', b'\xc1\xff\x00', b'\xc1\x03x',
                        b'\xc1\xff\xff\xff\xff\xff', b'not a packet'):
            with self.subTest(encoded=encoded), self.assertRaises(ValueError):
                read_packets(encoded)

    def test_actual_outer_versions_are_checked_independently_of_tag_names(self):
        key_body = bytes([3]) + b'\0' * 8 + bytes([1, 0, 8, 1])
        valid = packet(1, key_body) + packet(18, bytes([1]) + b'\0' * 32)
        observed = encrypted_fields(valid)
        self.assertEqual((observed['pkesk_version'], observed['seipd_version']), (3, 1))
        for changed in (packet(1, bytes([6]) + key_body[1:]) + packet(18, b'\x01x'),
                        packet(1, key_body) + packet(18, b'\x02x'),
                        packet(1, key_body) + packet(9, b'x'),
                        packet(1, key_body) + packet(20, b'\x01x'),
                        packet(1, key_body) + packet(18, b'\x01x') + packet(11, b'x')):
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                encrypted_fields(changed)

    def test_message_signature_version_and_algorithms_are_encoded_fields(self):
        body = bytes([4, 0, 1, 8, 0, 0, 0, 0, 0xaa, 0xbb, 0, 8, 1])
        signature = read_packets(packet(2, body))[0]
        self.assertEqual(signature_fields(signature)['hash_algorithm'], 8)
        changed = read_packets(packet(2, bytes([6]) + body[1:]))[0]
        with self.assertRaises(ValueError):
            signature_fields(changed)


if __name__ == '__main__':
    unittest.main()
