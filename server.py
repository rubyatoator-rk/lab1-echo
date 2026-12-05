
import argparse
import socket
import threading

N = 1003
C = 2 + (N % 7)  # personalised connection cap -> 4

active = 0
lock = threading.Lock()


def handle(conn: socket.socket, addr) -> None:
    """Echo everything back until the client disconnects."""
    global active
    try:
        with conn:
            # Send echoes immediately (avoids Nagle/delayed-ACK stalls of ~40 ms)
            conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            print(f"Connection from {addr}")
            while True:
                data = conn.recv(4096)
                if not data:
                    break
                conn.sendall(data)
    except OSError as exc:
        print(f"Connection error {addr}: {exc}")
    finally:
        with lock:
            active -= 1
            print(f"closed {addr} active={active}")


def main() -> None:
    global active
    parser = argparse.ArgumentParser(description="TCP echo server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=9009)
    parser.add_argument("--max-conn", type=int, default=C)
    args = parser.parse_args()

    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind((args.host, args.port))
    srv.listen()
    print(f"Echo server listening on {args.host}:{args.port} (N={N}, C={args.max_conn})")
    try:
        while True:
            conn, addr = srv.accept()
            with lock:
                accepted = active < args.max_conn
                if accepted:
                    active += 1
                n = active
            print(f"active={n}")
            if not accepted:
                print(f"rejected: cap reached ({args.max_conn})")
                conn.close()
                continue
            threading.Thread(target=handle, args=(conn, addr), daemon=True).start()
    except KeyboardInterrupt:
        print("\nShutting down.")
    finally:
        srv.close()


if __name__ == "__main__":
    main()