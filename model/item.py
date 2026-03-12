# item.py
from datetime import datetime, timedelta
from enum import Enum

class ItemStatus(Enum):
    WAITING = "WAITING"
    ACTIVE  = "ACTIVE"
    CLOSED  = "CLOSED"

class Item:
    def __init__(self, item_id, item_name, description,
                 starting_price, reserve_price, duration_seconds):

        self.item_id             = item_id
        self.item_name           = item_name
        self.description         = description
        self.starting_price      = starting_price
        self.current_highest_bid = starting_price
        self.highest_bidder_name = "None"
        self.reserve_price       = reserve_price
        self.status              = ItemStatus.WAITING
        self.auction_end_time    = datetime.now() + timedelta(seconds=duration_seconds)
        self.bid_history         = []

    def is_valid_bid(self, amount):
        return amount > self.current_highest_bid

    def is_expired(self):
        return datetime.now() > self.auction_end_time

    def is_reserve_met(self):
        return self.current_highest_bid >= self.reserve_price

    def add_bid_to_history(self, bid):
        self.bid_history.append(bid)

    def get_item_details(self):
        return (f"Item[{self.item_id}] Name: {self.item_name} | "
                f"Current Bid: {self.current_highest_bid:.2f} | "
                f"Leader: {self.highest_bidder_name} | "
                f"Status: {self.status.value} | "
                f"Ends: {self.auction_end_time.strftime('%H:%M:%S')}")

    def get_bid_history_summary(self):
        if not self.bid_history:
            return f"No bids yet on {self.item_name}"
        lines = [f"Bid History for {self.item_name}:"]
        for bid in self.bid_history:
            lines.append(f"  {bid.get_bid_summary()}")
        return "\n".join(lines)