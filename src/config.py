SYMBOL = "BTCUSDT"
DEPTH_LIMIT = 30
DEPTH_LEVEL = 20 # depth for lob analysis
DEPTH_IMBALANCE_LEVEL = 0.1 # parameter for depth imbalance analysis
WS_URL = f"wss://stream.binance.com:9443/ws/{SYMBOL.lower()}@depth"
REST_URL = f"https://api.binance.com/api/v3/depth?symbol={SYMBOL}&limit={DEPTH_LIMIT}"