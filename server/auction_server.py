# auction_server.py
import socket
import ssl
import threading
from engine.auction_engine import AuctionEngine
from engine.protocol       import Protocol

# ── Shared state ──────────────────────────────────────────────
auction_engine    = AuctionEngine()
connected_clients = []
clients_lock      = threading.Lock()

HOST     = "127.0.0.1"
PORT     = 8080
CERTFILE = "cert.pem"
KEYFILE  = "key.pem"

# ── Broadcast to all clients ──────────────────────────────────
def broadcast(message, sender=None):
    print(f"[BROADCAST] {message}")
    with clients_lock:
        for client in connected_clients:
            client.send_message(message)

# Wire broadcast into engine
auction_engine.broadcast_fn = broadcast

# ── Client Handler ────────────────────────────────────────────
class ClientHandler(threading.Thread):

    def __init__(self, conn, addr):
        super().__init__(daemon=True)
        self.conn        = conn
        self.addr        = addr
        self.client_name = None
        self.running     = True

    def run(self):
        self.send_message("========================================")
        self.send_message("   Welcome to the Real-Time Auction!")
        self.send_message("   Connection is SSL Encrypted!")
        self.send_message("========================================")
        self.send_message("Type HELP to see all available commands.")
        self.send_message("========================================")

        try:
            buffer = ""
            while self.running:
                data = self.conn.recv(1024).decode("utf-8")
                if not data:
                    break
                buffer += data
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    line = line.strip()
                    if line:
                        print(f"From [{self.client_name or 'unknown'}]: {line}")
                        self.handle_message(line)
        except ssl.SSLError as e:
            print(f"SSL error [{self.client_name}]: {e}")
        except Exception as e:
            print(f"Client error [{self.client_name}]: {e}")
        finally:
            self.cleanup()

    def handle_message(self, message):
        parts   = message.split(" ")
        command = parts[0].upper()
        engine  = auction_engine

        if command == "REGISTER":
            if len(parts) < 2:
                self.send_message("ERROR Usage: REGISTER <username>")
            else:
                self.client_name = parts[1]
                result = engine.register_bidder(self.client_name)
                self.send_message(result)
                if result.startswith("OK"):
                    broadcast(f"{self.client_name} joined the auction!", self)

        elif command == "LIST_ITEMS":
            self.send_message(engine.list_active_items())

        elif command == "VIEW_ITEM":
            if len(parts) < 2:
                self.send_message("ERROR Usage: VIEW_ITEM <itemId>")
            else:
                self.send_message(engine.get_item_details(parts[1]))

        elif command == "BID":
            if len(parts) < 3:
                self.send_message("ERROR Usage: BID <itemId> <amount>")
            elif not self.client_name:
                self.send_message(Protocol.ERR_NOT_REGISTERED)
            else:
                try:
                    amount = float(parts[2])
                    self.send_message(
                        engine.place_bid(self.client_name, parts[1], amount)
                    )
                except ValueError:
                    self.send_message(Protocol.ERR_INVALID_AMOUNT)

        elif command == "MY_BIDS":
            if not self.client_name:
                self.send_message(Protocol.ERR_NOT_REGISTERED)
            else:
                bidder = engine.get_bidder_by_username(self.client_name)
                if not bidder or not bidder.my_bids:
                    self.send_message("OK You have not placed any bids yet.")
                else:
                    lines = ["=== Your Bids ==="]
                    for b in bidder.my_bids:
                        lines.append(b.get_bid_summary())
                    self.send_message("\n".join(lines))

        elif command == "BID_HISTORY":
            if len(parts) < 2:
                self.send_message("ERROR Usage: BID_HISTORY <itemId>")
            else:
                self.send_message(engine.get_item_details(parts[1]))

        elif command == "ADD_ITEM":
            if len(parts) < 7:
                self.send_message(
                    "ERROR Usage: ADD_ITEM <id> <name> <desc> "
                    "<startPrice> <reservePrice> <durationSecs>"
                )
            else:
                try:
                    self.send_message(engine.add_item(
                        parts[1], parts[2], parts[3],
                        float(parts[4]), float(parts[5]), int(parts[6])
                    ))
                except ValueError:
                    self.send_message("ERROR Invalid number in ADD_ITEM.")

        elif command == "PING":
            self.send_message(f"{Protocol.PONG} Server is alive! [SSL Secured]")

        elif command == "HELP":
            self.send_message(Protocol.HELP_TEXT)

        elif command == "QUIT":
            self.send_message(f"OK Goodbye {self.client_name or ''}!")
            self.cleanup()

        else:
            self.send_message(
                f"ERROR Unknown command: {command} | Type HELP"
            )

    def send_message(self, message):
        try:
            self.conn.sendall((message + "\n").encode("utf-8"))
        except:
            pass

    def cleanup(self):
        self.running = False
        if self.client_name:
            auction_engine.mark_disconnected(self.client_name)
            broadcast(f"{self.client_name} has left the auction.", self)
        with clients_lock:
            if self in connected_clients:
                connected_clients.remove(self)
        try:
            self.conn.close()
        except:
            pass
        print(f"Cleaned up: {self.client_name or 'unknown'}")


# ── Start Server ──────────────────────────────────────────────
def start_server():
    print("=== Auction Server Starting (SSL) ===")
    print(f"Listening on {HOST}:{PORT}...")

    # Sample items
    auction_engine.add_item("I001", "MacBook_Pro",     "Apple_Laptop",     500.0, 400.0, 120)
    auction_engine.add_item("I002", "iPhone_15",       "Apple_Phone",      300.0, 250.0,  90)
    auction_engine.add_item("I003", "Sony_Headphones", "Noise_Cancelling",  50.0,  40.0,  60)

    # Create SSL context for SERVER
    ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ssl_context.load_cert_chain(certfile=CERTFILE, keyfile=KEYFILE)

    # Create raw socket
    raw_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    raw_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    raw_socket.bind((HOST, PORT))
    raw_socket.listen(10)

    # Wrap with SSL
    ssl_server = ssl_context.wrap_socket(raw_socket, server_side=True)

    print("SSL Certificate loaded successfully!")
    print("Server is ready and secure. Waiting for clients...\n")

    while True:
        try:
            conn, addr = ssl_server.accept()
            print(f"New SSL client connected: {addr}")

            handler = ClientHandler(conn, addr)
            with clients_lock:
                connected_clients.append(handler)
            handler.start()

            print(f"Total clients: {len(connected_clients)}")
        except ssl.SSLError as e:
            print(f"SSL connection error: {e}")
        except Exception as e:
            print(f"Server error: {e}")