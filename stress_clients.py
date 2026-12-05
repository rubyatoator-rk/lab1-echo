
import argparse
import socket
import threading
import time


def client(idx: int, host: str, port: int, hold: float) -> None:
    try:
        with socket.create_connection((host, port)) as s:
            s.sendall(b"ping")
            reply = s.recv(16)
            if not reply:
                print(f"client {idx}: REJECTED (server closed the connection)")
                return
            print(f"client {idx}: accepted, echo={reply!r}")
            time.sleep(hold)
    except OSError as exc:
        print(f"client {idx}: REJECTED ({exc._class.name_})")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=9009)
    parser.add_argument("--count", type=int, default=6)
    parser.add_argument("--hold", type=float, default=8.0)
    args = parser.parse_args()

    threads = []
    for i in range(1, args.count + 1):
        t = threading.Thread(target=client, args=(i, args.host, args.port, args.hold))
        t.start()
        threads.append(t)
        time.sleep(0.2)  # stagger so the order is predictable
    for t in threads:
        t.join()


if __name__ == "__main__":
    main()