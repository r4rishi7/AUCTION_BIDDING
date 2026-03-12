# protocol.py

class Protocol:

    REGISTER     = "REGISTER"
    BID          = "BID"
    LIST_ITEMS   = "LIST_ITEMS"
    VIEW_ITEM    = "VIEW_ITEM"
    BID_HISTORY  = "BID_HISTORY"
    MY_BIDS      = "MY_BIDS"
    ADD_ITEM     = "ADD_ITEM"
    QUIT         = "QUIT"
    HELP         = "HELP"
    PING         = "PING"

    OK             = "OK"
    ERROR          = "ERROR"
    BID_UPDATE     = "BID_UPDATE"
    AUCTION_WON    = "AUCTION_WON"
    AUCTION_CLOSED = "AUCTION_CLOSED"
    NEW_ITEM       = "NEW_ITEM"
    ANTI_SNIPE     = "ANTI_SNIPE"
    PONG           = "PONG"

    ERR_NOT_REGISTERED  = "ERROR Please REGISTER first."
    ERR_ITEM_NOT_FOUND  = "ERROR Item not found: "
    ERR_AUCTION_CLOSED  = "ERROR Auction is closed for: "
    ERR_BID_TOO_LOW     = "ERROR Bid too low. Current highest: "
    ERR_ALREADY_LEADING = "ERROR You are already the highest bidder."
    ERR_INVALID_AMOUNT  = "ERROR Invalid amount. Use a number."
    ERR_SERVER_BUSY     = "ERROR Server busy. Try again."
    ERR_DUPLICATE_BID   = "ERROR Duplicate bid detected."
    ERR_USERNAME_TAKEN  = "ERROR Username already taken."

    HELP_TEXT = """
========== AUCTION COMMANDS ==========
  REGISTER <username>              -> Join the auction
  LIST_ITEMS                       -> See all active auctions
  VIEW_ITEM <itemId>               -> View item details + bid history
  BID <itemId> <amount>            -> Place a bid
  MY_BIDS                          -> See all your bids
  BID_HISTORY <itemId>             -> See all bids on an item
  ADD_ITEM <id> <name> <desc> <startPrice> <reservePrice> <durationSecs>
  PING                             -> Check server connection
  QUIT                             -> Leave auction
  HELP                             -> Show this menu
======================================
"""

    @staticmethod
    def bid_update(item_id, item_name, amount, bidder, prev):
        return (f"BID_UPDATE {item_id} | {item_name} | "
                f"New Bid: {amount:.2f} by {bidder} | "
                f"Previous Leader: {prev}")

    @staticmethod
    def auction_won(item_id, item_name, winner, final_price):
        return (f"AUCTION_WON {item_id} | {item_name} | "
                f"WINNER: {winner} | Final Price: {final_price:.2f}")

    @staticmethod
    def auction_closed(item_id, item_name, reason):
        return f"AUCTION_CLOSED {item_id} | {item_name} | {reason}"

    @staticmethod
    def new_item(item_id, item_name, start_price, duration):
        return (f"NEW_ITEM {item_id} | {item_name} | "
                f"Starting: {start_price:.2f} | Duration: {duration}s")