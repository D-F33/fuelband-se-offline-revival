"""Temporary local wildcard DNS fallback: answer every A query with 127.0.0.1.

Only use this if hosts entries do not cover an old Nike historical subdomain.
It intercepts DNS globally, so do not leave it running after the test.
"""
import datetime
import json
import pathlib
import socket
import struct

ROOT = pathlib.Path(__file__).resolve().parents[1]
LOG = ROOT / "evidence" / "wildcard-dns.log"
LISTEN = ("0.0.0.0", 53)
ANSWER_IP = bytes([127, 0, 0, 1])


def parse_name(data: bytes, offset: int):
    labels = []
    while True:
        length = data[offset]
        if length == 0:
            return labels, offset + 1
        if length & 0xC0 == 0xC0:
            pointer = struct.unpack("!H", data[offset : offset + 2])[0] & 0x3FFF
            labels.extend(parse_name(data, pointer)[0])
            return labels, offset + 2
        labels.append(data[offset + 1 : offset + 1 + length].decode("ascii", "ignore"))
        offset += 1 + length


def question_end(data: bytes, offset: int) -> int:
    while True:
        length = data[offset]
        if length == 0:
            return offset + 5
        if length & 0xC0 == 0xC0:
            return offset + 2 + 4
        offset += 1 + length


def log(host: str) -> None:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    entry = {"time": datetime.datetime.now().isoformat(timespec="seconds"), "host": host}
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def make_reply(query: bytes) -> bytes:
    qdcount = struct.unpack("!H", query[4:6])[0]
    qname, _ = parse_name(query, 12)
    qend = question_end(query, 12)
    qtype, _ = struct.unpack("!HH", query[qend - 4 : qend])
    name = ".".join(qname)
    log(name)

    answer = b""
    ancount = 0
    if qtype == 1:  # A
        answer = struct.pack("!HHIH", 0xC00C, 1, 1, 300) + struct.pack("!H", 4) + ANSWER_IP
        ancount = 1

    txid = struct.unpack("!H", query[0:2])[0]
    header = struct.pack("!HHHHHH", txid, 0x8180, qdcount, ancount, 0, 0)
    return header + query[12:qend] + answer


def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(LISTEN)
    print("wildcard DNS on 0.0.0.0:53 -> 127.0.0.1 (temporary only)", flush=True)
    while True:
        data, addr = sock.recvfrom(512)
        try:
            sock.sendto(make_reply(data), addr)
        except Exception as exc:
            with LOG.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"error": repr(exc)}, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
