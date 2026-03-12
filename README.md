# Online Auction Engine — Real-Time Bidding System

## Project Details
- **Topic:** Online Auction Engine (Real-Time Bidding)
- **Language:** Python 3
- **Protocol:** TCP (socket module)
- **Security:** SSL/TLS 1.3 Encryption

---

## Project Requirements & Implementation

| Requirement | Implementation |
|---|---|
| Time-critical bid handling | Every bid is timestamped instantly using datetime.now() on arrival |
| Fairness guarantees | threading.Lock() per item ensures one bid processed at a time |
| Concurrent state updates | Per-item locks with try/finally — never blocks other items |
| Failure handling & consistency | 6 error types handled + state saved after every bid |

---

## Architecture

```
Clients (Bidders)
      |
   [TCP + SSL Encrypted Connections - Port 8080]
      |
   [AuctionServer]
   ├── ClientHandler     → One thread per connected client
   ├── AuctionEngine     → Core bid logic and validation
   ├── TimerService      → Auto-closes auctions on expiry
   ├── StateManager      → Saves and restores auction state
   └── Protocol          → All message formats and commands
```

---

## Folder Structure

```
AUCTION_BIDDING_PYTHON/
├── main.py                   → Entry point (server or client)
├── gen_cert.py               → SSL certificate generator
├── cert.pem                  → SSL public certificate
├── key.pem                   → SSL private key
├── auction_state.txt         → Auto-generated state file
├── model/
│   ├── item.py               → Auction item (price, timer, status)
│   ├── bid.py                → Individual bid (who, amount, when)
│   └── bidder.py             → Registered bidder (username, history)
├── engine/
│   ├── protocol.py           → All commands and message formats
│   ├── auction_engine.py     → Core bidding logic and locks
│   ├── timer_service.py      → Auto-close auction timers
│   └── state_manager.py      → Save and load auction state
├── server/
│   └── auction_server.py     → TCP + SSL server
└── client/
    └── auction_client.py     → TCP + SSL client
```

---

## How to Run

### Step 1 — Generate SSL Certificates (only once)
```
python gen_cert.py
```

### Step 2 — Start the Server
```
python main.py server
```

### Step 3 — Start a Client (open multiple terminals)
```
python main.py client
```

### Step 4 — Start fresh (delete old state)
```
del auction_state.txt
```

---

## Commands

| Command | Description |
|---|---|
| REGISTER username | Join the auction with a username |
| LIST_ITEMS | See all active auctions |
| BID itemId amount | Place a bid on an item |
| VIEW_ITEM itemId | View item details and bid history |
| MY_BIDS | See all your placed bids |
| BID_HISTORY itemId | See all bids on a specific item |
| ADD_ITEM id name desc startPrice reservePrice duration | Add a new auction item |
| PING | Check server connection |
| HELP | Show all available commands |
| QUIT | Leave the auction |

---

## Features

- Real-time bid broadcasting to all connected clients
- Per-item locking for concurrent bid handling
- Automatic auction closing with winner announcement
- Anti-sniping — auction extended 30s if bid in last 10 seconds
- Reserve price — auction only completes if reserve is met
- Duplicate bid detection using fingerprint set
- Crash recovery — state saved after every bid
- SSL/TLS 1.3 encryption using AES-256-GCM cipher
- Clean error handling for all invalid operations

---

## Error Handling

| Error | Cause |
|---|---|
| Please REGISTER first | Bidding without registering |
| Bid too low | Bid amount lower than current highest |
| Already highest bidder | Trying to outbid yourself |
| Duplicate bid detected | Same bid placed twice |
| Auction is closed | Bidding after auction ended |
| Invalid amount | Non-numeric bid amount |
| Item not found | Wrong item ID provided |

---

## SSL Security

All communication between client and server is encrypted using TLS 1.3.
- Certificate: Self-signed X.509 (RSA 2048-bit)
- Cipher: TLS_AES_256_GCM_SHA384
- Generated using Python cryptography library

---

## Sample Demo Flow

```
Server Terminal:
python main.py server

Client 1 (Alice):               Client 2 (Bob):
REGISTER Alice                  REGISTER Bob
LIST_ITEMS                      LIST_ITEMS
BID I001 550                    BID I001 600
BID I001 700                    BID I001 800
                                → Bob WINS at 800.00
```
