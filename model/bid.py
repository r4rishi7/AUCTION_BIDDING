# bid.py
import uuid
from datetime import datetime

class Bid:
    def __init__(self, bidder_id, bidder_name, item_id, amount):
        self.bid_id      = str(uuid.uuid4())[:8]
        self.bidder_id   = bidder_id
        self.bidder_name = bidder_name
        self.item_id     = item_id
        self.amount      = amount
        self.timestamp   = datetime.now()

    def get_bid_summary(self):
        return (f"Bid[{self.bid_id}] by {self.bidder_name} "
                f"on Item[{self.item_id}] | "
                f"Amount: {self.amount:.2f} | "
                f"Time: {self.timestamp.strftime('%H:%M:%S')}")