
import argparse
import socket
import statistics
import time

N = 1003
R = 5 + (N % 16)  # personalised number of rounds -> 16


def main() -> None:
    parser = argparse.ArgumentParser(description="UDP echo client with RTT")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=9009)
    parser.add_argument("--rounds", type=int, default=R)
    parser.add_argument("--timeout", type=float, default=1.0)
    args = parser.parse_args()

    rtts = []
    lost = 0

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.settimeout(args.timeout)
        for i in range(args.rounds):
            msg = f"ping-{i}".encode()
            t0 = time.perf_counter()
            s.sendto(msg, (args.host, args.port))
            try:
                reply, _ = s.recvfrom(65535)
            except socket.timeout:
                lost += 1
                print(f"round {i}: lost (timeout)")
                continue
            t1 = time.perf_counter()
            assert reply == msg, "echo mismatch"
            rtts.append((t1 - t0) * 1000.0)

    print(f"rounds={args.rounds}")
    print(f"lost={lost}")
    if rtts:
        print(f"min={min(rtts):.3f} ms")
        print(f"mean={statistics.mean(rtts):.3f} ms")
        print(f"max={max(rtts):.3f} ms")
    else:
        print("no replies received - is server_udp.py running?")

if __name__ == "__main__":
    main()