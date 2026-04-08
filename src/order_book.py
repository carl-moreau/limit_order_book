from dataclasses import dataclass
from sortedcontainers import SortedDict
import datetime
from . import config


@dataclass
class BookSnapshot:
    bids: list[tuple[float, float]]
    asks: list[tuple[float, float]]
    update_id: int
    timestamp: float


class LimitOrderBook:

    def __init__(self):
        self.bids = SortedDict(lambda x: -x)
        self.asks = SortedDict()
        self.update_id = 0
    
    def initialize_lob(self, snapshot):
        for price, qty in snapshot['bids']:
            if float(qty) != 0:
                self.bids[float(price)] = float(qty)
        for price, qty in snapshot['asks']:
            if float(qty) != 0:
                self.asks[float(price)] = float(qty)
        self.update_id = snapshot['lastUpdateId']
    
    def apply_update(self, event):
        
        for price, qty in event['b']:
            price, qty = float(price), float(qty)
            if qty == 0:
                self.bids.pop(price, None)
            else:
                self.bids[price] = qty
        
        for price, qty in event['a']:
            price, qty = float(price), float(qty)
            if qty == 0:
                self.asks.pop(price, None)
            else:
                self.asks[price] = qty
        
        self.update_id = event['u']
    
    def snapshot(self):
        return BookSnapshot(list(self.bids.items())[:config.DEPTH_LIMIT],
                            list(self.asks.items())[:config.DEPTH_LIMIT],
                            self.update_id,
                            datetime.datetime.now())