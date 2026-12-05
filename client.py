
import argparse
import socket
import statistics
import time


def recv_exact(sock: socket.socket, n: int) -> bytes:
    """recv() may return fewer bytes than asked for, so loop until we have n."""
    buf = b""
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise ConnectionError("server closed the connection")
        buf += chunk
    return buf


def main() -> None:
    parser = argparse.ArgumentParser(description="TCP echo client with RTT")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=9009)
    parser.add_argument("--rounds", type=int, default=10)
    parser.add_argument("--interval", type=float, default=0.0,
                        help="seconds to wait between rounds (useful for concurrency demos)")
    args = parser.parse_args()

    rtts = []
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect((args.host, args.port))
            for i in range(args.rounds):
                msg = f"ping-{i}".encode()
                t0 = time.perf_counter()
                s.sendall(msg)
                reply = recv_exact(s, len(msg))
                t1 = time.perf_counter()
                assert reply == msg, "echo mismatch"
                rtts.append((t1 - t0) * 1000.0)
                if args.interval:
                    time.sleep(args.interval)
    except (ConnectionError, OSError) as exc:
        print(f"Connection problem: {exc} (server may have rejected us: cap reached)")
        return

    print(f"rounds={args.rounds}")
    print(f"min={min(rtts):.3f} ms")
    print(f"mean={statistics.mean(rtts):.3f} ms")
    print(f"max={max(rtts):.3f} ms")


if __name__ == "__main__":
    main()