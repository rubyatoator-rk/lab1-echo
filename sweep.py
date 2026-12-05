
import argparse
import socket
import statistics
import threading
import time

N = 1003
SIZES = [2 ** i for i in range(6, 6 + (N % 6) + 1)]  # -> [64, 128]
EXTRA = [1024, 16 * 1024, 256 * 1024]


def recv_exact(sock: socket.socket, n: int) -> bytes:
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(min(65536, n - len(buf)))
        if not chunk:
            raise ConnectionError("server closed the connection")
        buf += chunk
    return bytes(buf)


def round_trip(s: socket.socket, payload: bytes) -> float:
    """Send payload, read the full echo, return RTT in ms.

    Sending happens in a helper thread so a big payload cannot deadlock
    (client blocked in send while the server is blocked sending back).
    """
    sender = threading.Thread(target=s.sendall, args=(payload,))
    t0 = time.perf_counter()
    sender.start()
    reply = recv_exact(s, len(payload))
    sender.join()
    t1 = time.perf_counter()
    assert reply == payload, "echo mismatch"
    return (t1 - t0) * 1000.0


def main() -> None:
    parser = argparse.ArgumentParser(description="Payload sweep")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=9009)
    parser.add_argument("--repeats", type=int, default=20)
    parser.add_argument("--extra", action="store_true",
                        help="also test 1 KiB, 16 KiB and 256 KiB")
    args = parser.parse_args()

    print(f"sizes={SIZES}")
    sizes = SIZES + (EXTRA if args.extra else [])

    print(f"\n{'size (B)':>10} {'min ms':>10} {'mean ms':>10} {'max ms':>10}")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        s.connect((args.host, args.port))
        for size in sizes:
            payload = b"x" * size
            rtts = [round_trip(s, payload) for _ in range(args.repeats)]
            print(f"{size:>10} {min(rtts):>10.3f} {statistics.mean(rtts):>10.3f} {max(rtts):>10.3f}")


if __name__ == "__main__":
    main()