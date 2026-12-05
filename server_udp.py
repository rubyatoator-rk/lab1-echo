
import argparse
import socket


def main() -> None:
    parser = argparse.ArgumentParser(description="UDP echo server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=9009)
    args = parser.parse_args()

    srv = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    srv.bind((args.host, args.port))
    print(f"UDP echo server listening on {args.host}:{args.port}")
    try:
        while True:
            data, addr = srv.recvfrom(65535)
            srv.sendto(data, addr)
    except KeyboardInterrupt:
        print("\nShutting down.")
    finally:
        srv.close()


if __name__ == "__main__":
    main()