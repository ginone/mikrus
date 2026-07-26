"""Read-only kitchen display for McMarcin's customers."""

from datetime import timedelta

import streamlit as st

import db

st.title("McMarcin's — now serving")
st.caption("Watch for your order number. Updates every few seconds.")


def _render_order(order, *, emphasize: bool = False) -> None:
    order_id = order["id"]
    name = order["customer_name"]
    item = order["item_name"]
    with st.container(border=True):
        if emphasize:
            st.markdown(f"## :green[#{order_id}]")
            st.markdown(f"**{name}**")
            st.caption(item)
            st.badge(
                "Ready to pick up",
                icon=":material/check_circle:",
                color="green",
            )
        else:
            st.markdown(f"### #{order_id}")
            st.markdown(f"**{name}**")
            st.caption(item)


def _render_column(
    column, *, title: str, icon: str, orders, emphasize: bool = False
) -> None:
    with column:
        st.subheader(f"{icon} {title}")
        st.caption(f"{len(orders)} order{'s' if len(orders) != 1 else ''}")
        if not orders:
            st.write("—")
            return
        for order in orders:
            _render_order(order, emphasize=emphasize)


@st.fragment(run_every=timedelta(seconds=5))
def kitchen_display() -> None:
    orders = db.list_active_orders()

    if not orders:
        st.write("No orders yet. Hungry? Head to the Order page!")
        return

    pending = [o for o in orders if o["status"] == "pending"]
    in_progress = [o for o in orders if o["status"] == "in_progress"]
    ready = [o for o in orders if o["status"] == "ready"]

    pending_col, progress_col, ready_col = st.columns(3, gap="medium", border=True)

    _render_column(
        pending_col,
        title="Pending",
        icon=":material/schedule:",
        orders=pending,
    )
    _render_column(
        progress_col,
        title="In progress",
        icon=":material/skillet:",
        orders=in_progress,
    )
    _render_column(
        ready_col,
        title="Ready",
        icon=":material/notifications_active:",
        orders=ready,
        emphasize=True,
    )


kitchen_display()
