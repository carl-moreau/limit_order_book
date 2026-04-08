# Limit Order Book from Binance - Real-time 

A real-time Level 2 order book for Binance, built from scratch in Python.  
Streams live depth updates via WebSocket, maintains a sorted book with O(log n) updates, and computes microstructure metrics on each tick.


---

## Screenshot

```
![Demo](images/demo.png)
```

---

## Architecture

```
Binance WebSocket
      │  depth diff stream (100ms)
      ▼
 feed_handler          ← manages connection, reconnect, U/u sync validation
      │  apply_update()
      ▼
  order_book           ← SortedDict bids/asks, O(log n) insert/delete/update
      │  snapshot()    ← thread-safe copy of top N levels
      ▼
   metrics             ← stateless functions on BookSnapshot
      │  Metrics dataclass
      ▼
   display             ← rich Live, 10 refreshes/s
```

**Sync algorithm (Binance diff depth):**  
Buffer WS events → fetch REST snapshot once → drop stale events (`u ≤ lastUpdateId`) → validate no gap (`U ≤ lastUpdateId + 1`) → stream continuously.

---

## Microstructure metrics

| Metric | Formula | Interpretation                                                                                                        |
|---|---|-----------------------------------------------------------------------------------------------------------------------|
| **Mid price** | (best_bid + best_ask) / 2 | Reference price                                                                                                       |
| **Weighted mid** (microprice) | (bid·ask_qty + ask·bid_qty) / (bid_qty + ask_qty) | Mid pulled toward the thinner side - better short-term price predictor than raw mid                                   |
| **Spread** | best_ask − best_bid | Cost of a round trip; proxy for adverse selection risk                                                                |
| **OBI** | (bid_vol − ask_vol) / (bid_vol + ask_vol) ∈ [−1, 1] | Order book imbalance over N levels. Positive → buying pressure. Empirically correlated with next-tick price direction |
| **VWAP bid/ask** | Σ(pᵢ·qᵢ) / Σqᵢ over N levels | Volume-weighted average price on each side; measures depth quality                                                    |
| **Depth imbalance** | Volume within ±X% of mid | Liquidity concentration near touch                                                                                    |
