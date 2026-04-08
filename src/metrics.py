from dataclasses import dataclass
from .order_book import BookSnapshot


@dataclass
class Metrics:
    mid: float
    weighted_mid: float
    spread_bps: float
    obi: float
    vwap_bid: float
    vwap_ask: float


class ComputeMetrics:

    def __init__(self, snapshot: BookSnapshot, depth_level: int, depth_imbalance_level: float):
        self.bids = snapshot.bids   # list[tuple[float, float]], déjà triés best-first
        self.asks = snapshot.asks
        self.n = depth_level
        self.pct = depth_imbalance_level

    # ── Accesseurs de base ────────────────────────────────────────────────────

    def get_best_bid(self) -> tuple[float, float]:
        """Retourne (price, qty) du meilleur bid."""
        return self.bids[0]

    def get_best_ask(self) -> tuple[float, float]:
        """Retourne (price, qty) du meilleur ask."""
        return self.asks[0]

    def get_n_best_bids(self, n: int) -> list[tuple[float, float]]:
        """Retourne les n meilleurs bids [(price, qty), ...]."""
        return self.bids[:n]

    def get_n_best_asks(self, n: int) -> list[tuple[float, float]]:
        """Retourne les n meilleurs asks [(price, qty), ...]."""
        return self.asks[:n]

    # ── Métriques ─────────────────────────────────────────────────────────────

    def mid_price(self) -> float:
        bid_p, _ = self.get_best_bid()
        ask_p, _ = self.get_best_ask()
        return (bid_p + ask_p) / 2

    def get_spread(self) -> float:
        """Spread en unité de prix (pas en bps)."""
        bid_p, _ = self.get_best_bid()
        ask_p, _ = self.get_best_ask()
        return ask_p - bid_p

    def weighted_mid(self) -> float:
        """Microprice : mid pondéré par les quantités opposées.
        Formule : (bid_price * ask_qty + ask_price * bid_qty) / (bid_qty + ask_qty)
        """
        bid_p, bid_q = self.get_best_bid()
        ask_p, ask_q = self.get_best_ask()
        return (bid_p * ask_q + ask_p * bid_q) / (bid_q + ask_q)

    def order_book_imbalance(self) -> float:
        """OBI ∈ [-1, 1] sur les n meilleurs niveaux.
        > 0 → pression acheteuse, < 0 → pression vendeuse.
        """
        bid_vol = sum(qty for _, qty in self.get_n_best_bids(self.n))
        ask_vol = sum(qty for _, qty in self.get_n_best_asks(self.n))
        return (bid_vol - ask_vol) / (bid_vol + ask_vol)

    def depth_imbalance(self) -> tuple[float, float]:
        """Volume dans les ±pct% autour du mid."""
        mid = self.mid_price()
        bid_depth = sum(qty for p, qty in self.bids if p >= mid * (1 - self.pct))
        ask_depth = sum(qty for p, qty in self.asks if p <= mid * (1 + self.pct))
        return bid_depth, ask_depth

    def vwap_levels(self) -> tuple[float, float]:
        """VWAP des n meilleurs niveaux de chaque côté."""
        bids = self.get_n_best_bids(self.n)
        asks = self.get_n_best_asks(self.n)
        vwap_bid = sum(p * q for p, q in bids) / sum(q for _, q in bids)
        vwap_ask = sum(p * q for p, q in asks) / sum(q for _, q in asks)
        return vwap_bid, vwap_ask

    def get_metrics(self) -> Metrics:
        vwap_bid, vwap_ask = self.vwap_levels()
        return Metrics(
            mid=self.mid_price(),
            weighted_mid=self.weighted_mid(),
            spread_bps=self.get_spread(),
            obi=self.order_book_imbalance(),
            vwap_bid=vwap_bid,
            vwap_ask=vwap_ask,
        )