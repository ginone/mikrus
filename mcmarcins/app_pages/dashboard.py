"""Read-only kitchen display for McMarcin's customers."""

from datetime import timedelta

import streamlit as st

import db

st.title("McMarcin's — teraz serwujemy")
st.caption("Śledź numer swojego zamówienia. Aktualizacja co kilka sekund.")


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
