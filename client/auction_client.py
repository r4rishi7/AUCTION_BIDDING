# auction_client.py
import socket
import ssl
import threading

HOST     = "127.0.0.1"
PORT     = 8080
CERTFILE = "cert.pem"

def start_client():
    print("=== Auction Client (SSL) ===")
    print(f"Connecting securely to {HOST}:{PORT}...")

    try:
        # Create SSL context for CLIENT
        ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        ssl_context.load_verify_locations(CERTFILE)
        ssl_context.check_hostname = True
        ssl_context.verify_mode    = ssl.CERT_REQUIRED

        # Create raw socket then wrap with SSL
        raw_socket    = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client_socket = ssl_context.wrap_socket(
            raw_socket,
            server_hostname="localhost"
        )
        client_socket.connect((HOST, PORT))

        print("SSL Handshake successful!")
        print(f"Cipher: {client_socket.cipher()}")
        print("Connection is encrypted!\n")

        # Thread: listen for server messages
        def listen():
            buffer = ""
            try:
                while True:
                    data = client_socket.recv(1024).decode("utf-8")
                    if not data:
                        print("Disconnected from server.")
                        break
                    buffer += data
                    while "\n" in buffer:
                        line, buffer = buffer.split("\n", 1)
                        if line.strip():
                            print(f"[SERVER] {line.strip()}")
            except ssl.SSLError as e:
                print(f"SSL error: {e}")
            except:
                print("Connection closed.")

        listener = threading.Thread(target=listen, daemon=True)
        listener.start()

        # Main thread: send user input
        print("Type commands below:")
        print("REGISTER <name> | LIST_ITEMS | BID <id> <amount> | HELP | QUIT")
        print("----------------------------------------------")

        while True:
            try:
                user_input = input("")
                if not user_input.strip():
                    continue
                client_socket.sendall((user_input + "\n").encode("utf-8"))
                if user_input.strip().upper() == "QUIT":
                    break
            except KeyboardInterrupt:
                print("\nDisconnecting...")
                break

    except ssl.SSLCertVerificationError as e:
        print(f"SSL Certificate verification failed: {e}")
        print("Make sure cert.pem is in the same folder as main.py")
    except ConnectionRefusedError:
        print("Could not connect. Is the server running?")
    except Exception as e:
        print(f"Client error: {e}")
    finally:
        print("Client closed.")