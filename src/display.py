from rich.live import Live
from rich.table import Table
from rich.layout import Layout
from rich.panel import Panel
from rich.text import Text
from rich import box

from . import config
from .order_book import BookSnapshot
from .metrics import Metrics


def _bid_table(snap: BookSnapshot) -> Table:
    t = Table(title="[bold green]BIDS[/]", box=box.SIMPLE, min_width=38, show_edge=False)
    t.add_column("Price", justify="right", style="green bold")
    t.add_column("Qty", justify="right")
    t.add_column("Cum. Qty", justify="right", style="dim")

    cum = 0.0
    for price, qty in snap.bids:
        cum += qty
        t.add_row(f"{price:,.2f}", f"{qty:.5f}", f"{cum:.5f}")
    return t


def _ask_table(snap: BookSnapshot) -> Table:
    t = Table(title="[bold red]ASKS[/]", box=box.SIMPLE, min_width=38, show_edge=False)
    t.add_column("Price",    justify="right", style="red bold")
    t.add_column("Qty",      justify="right")
    t.add_column("Cum. Qty", justify="right", style="dim")

    cum = 0.0
    for price, qty in snap.asks:
        cum += qty
        t.add_row(f"{price:,.2f}", f"{qty:.5f}", f"{cum:.5f}")
    return t


def _metrics_panel(snap: BookSnapshot, m: Metrics) -> Panel:
    obi_color = "green" if m.obi >= 0 else "red"

    # Colonne gauche
    left = Table(box=None, show_header=False, show_edge=False, padding=(0, 2))
    left.add_column("label", style="dim",  no_wrap=True)
    left.add_column("value", justify="right", no_wrap=True)
    left.add_row("Mid",          f"[bold]{m.mid:,.4f}[/]")
    left.add_row("Weighted mid", f"{m.weighted_mid:,.4f}")
    left.add_row("Spread",       f"{m.spread_bps * 100:.4f} bps")

    # Colonne droite
    right = Table(box=None, show_header=False, show_edge=False, padding=(0, 2))
    right.add_column("label", style="dim",  no_wrap=True)
    right.add_column("value", justify="right", no_wrap=True)
    right.add_row("OBI",      Text(f"{m.obi:+.4f}", style=obi_color))
    right.add_row("VWAP bid", f"{m.vwap_bid:,.4f}")
    right.add_row("VWAP ask", f"{m.vwap_ask:,.4f}")

    # Grille 2 colonnes
    grid = Table(box=None, show_header=False, show_edge=False, expand=True)
    grid.add_column(ratio=1)
    grid.add_column(ratio=1)
    grid.add_row(left, right)

    subtitle = (
        f"[dim]update #{snap.update_id} · "
        f"{snap.timestamp.strftime('%H:%M:%S.%f')[:-3]}[/]"
    )
    return Panel(grid, title=f"[bold]{config.SYMBOL}[/]", subtitle=subtitle)


def build_display(snap: BookSnapshot, m: Metrics) -> Layout:
    layout = Layout()
    layout.split_column(
        Layout(name="book",    ratio=4),
        Layout(name="metrics", ratio=1),
    )
    layout["book"].split_row(
        Layout(_bid_table(snap), name="bids"),
        Layout(_ask_table(snap), name="asks"),
    )
    layout["metrics"].update(_metrics_panel(snap, m))
    return layout


def make_live() -> Live:
    return Live(refresh_per_second=10, screen=True)