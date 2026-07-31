"""Read-only kitchen display for McMarcin's customers."""

import io
from datetime import timedelta
from urllib.parse import urlparse

import qrcode
import streamlit as st

import db


@st.cache_data
def _qr_png(url: str) -> bytes:
    """Generate a QR code PNG for the given URL."""
    qr = qrcode.QRCode(border=1, box_size=4)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _order_page_url() -> str:
    """Build the order page URL from the current request's scheme and host."""
    parsed = urlparse(st.context.url)
    return f"{parsed.scheme}://{parsed.netloc}/"


title_col, order_col, qr_col = st.columns([5, 1, 1], vertical_alignment="center")
with title_col:
    st.title("McMarcin's — teraz serwujemy")
    st.caption("Śledź numer swojego zamówienia. Aktualizacja co kilka sekund.")
with order_col:
    st.title("Zamów:")
with qr_col:
    st.image(_qr_png(_order_page_url()), width=144)


def _orders_caption(count: int) -> str:
    """Return a Polish caption for an order count."""
    if count == 1:
        return "1 zamówienie"
    if 2 <= count % 10 <= 4 and not 12 <= count % 100 <= 14:
        return f"{count} zamówienia"
    return f"{count} zamówień"


def _render_order(order, *, emphasize: bool = False, compact: bool = False) -> None:
    order_id = order["id"]
    name = order["customer_name"]
    item = order["item_name"]
    with st.container(border=True):
        if emphasize:
            row = st.container(horizontal=True, gap="small")
            row.markdown(f"## :green[#{order_id} · **{name}** · {item}]")
            row.badge(
                "Gotowe do odbioru",
                icon=":material/check_circle:",
                color="green",
            )
        elif compact:
            st.markdown(f"**#{order_id}** · **{name}** · {item}")
        else:
            st.markdown(f"### #{order_id} · **{name}** · {item}")


def _render_column(
    column,
    *,
    title: str,
    icon: str,
    orders,
    emphasize: bool = False,
    compact: bool = False,
) -> None:
    with column:
        st.subheader(f"{icon} {title}")
        st.caption(_orders_caption(len(orders)))
        if not orders:
            st.write("—")
            return
        if compact:
            left, right = st.columns(2, gap="small")
            for i, order in enumerate(orders):
                with left if i % 2 == 0 else right:
                    _render_order(order, compact=True)
        else:
            for order in orders:
                _render_order(order, emphasize=emphasize)


@st.fragment(run_every=timedelta(seconds=5))
def kitchen_display() -> None:
    orders = db.list_active_orders()

    if not orders:
        st.write("Brak zamówień. Głodny? Idź na stronę Zamówienie!")
        return

    pending = [o for o in orders if o["status"] == "pending"]
    in_progress = [o for o in orders if o["status"] == "in_progress"]
    ready = [o for o in orders if o["status"] == "ready"]

    pending_col, progress_col, ready_col = st.columns(3, gap="medium", border=True)

    _render_column(
        pending_col,
        title="Oczekujące",
        icon=":material/schedule:",
        orders=pending,
        compact=True,
    )
    _render_column(
        progress_col,
        title="W trakcie",
        icon=":material/skillet:",
        orders=in_progress,
    )
    _render_column(
        ready_col,
        title="Gotowe",
        icon=":material/notifications_active:",
        orders=ready,
        emphasize=True,
    )


kitchen_display()
