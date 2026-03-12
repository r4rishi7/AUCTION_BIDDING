# main.py
import sys
from server.auction_server import start_server
from client.auction_client import start_client

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python main.py server")
        print("  python main.py client")
        sys.exit(1)

    mode = sys.argv[1].lower()

    if mode == "server":
        start_server()
    elif mode == "client":
        start_client()
    else:
        print(f"Unknown mode: {mode}. Use 'server' or 'client'")