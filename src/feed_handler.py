import asyncio
import json
import logging

import requests
import websockets

from . import  config
from . import order_book as ob_module
from . import metrics as metrics_module
from . import display as display_module

logger = logging.getLogger(__name__)


def fetch_snapshot() -> dict:
    response = requests.get(config.REST_URL)
    response.raise_for_status()
    return response.json()


async def binance_ws() -> None:
    lob = ob_module.LimitOrderBook()

    with display_module.make_live() as live:
        while True:
            try:
                async with websockets.connect(config.WS_URL) as ws:
                    logger.info("Connected to WebSocket")

                    # ── Phase 1 : buffer jusqu'au premier event, fetch snapshot une seule fois ──
                    buffer = []
                    async for message in ws:
                        buffer.append(json.loads(message))
                        break                          # un seul event suffit pour déclencher le fetch

                    snapshot = fetch_snapshot()
                    last_update_id = snapshot["lastUpdateId"]

                    # Continuer à bufferiser pendant que le snapshot arrive (déjà fait via break)
                    # Filtrer les events obsolètes
                    buffer = [e for e in buffer if e["u"] > last_update_id]

                    lob.initialize_lob(snapshot)

                    for buffered_event in buffer:
                        lob.apply_update(buffered_event)

                    logger.info("Order book initialized (lastUpdateId=%d)", last_update_id)

                    # ── Phase 2 : boucle principale ──────────────────────────────────────────
                    async for message in ws:
                        event = json.loads(message)
                        U, u = event["U"], event["u"]

                        # Validation U/u (logique Binance diff depth)
                        if u <= lob.update_id:
                            continue                   # event obsolète, ignorer
                        if U > lob.update_id + 1:
                            logger.error("Gap détecté (U=%d, update_id=%d) — resync", U, lob.update_id)
                            raise Exception("Order book out of sync")

                        lob.apply_update(event)

                        snap = lob.snapshot()
                        m = metrics_module.ComputeMetrics(
                            snap,
                            depth_level=config.DEPTH_LEVEL,
                            depth_imbalance_level=config.DEPTH_IMBALANCE_LEVEL,
                        ).get_metrics()

                        live.update(display_module.build_display(snap, m))

            except Exception as e:
                logger.warning("Erreur WebSocket : %s — reconnexion dans 5s", e)
                await asyncio.sleep(5)


def start() -> None:
    asyncio.run(binance_ws())