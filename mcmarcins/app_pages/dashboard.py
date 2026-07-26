"""Read-only kitchen display for McMarcin's customers."""

from datetime import timedelta

import streamlit as st

import db
from db import STATUS_LABELS

st.title("McMarcin's — now serving")
st.caption("Watch for your order number. Updates every few seconds.")


@st.fragment(run_every=timedelta(seconds=5))
def kitchen_display() -> None:
    orders = db.list_active_orders()

    if not orders:
        st.write("No orders yet. Hungry? Head to the Order page!")
        return

    ready = [o for o in orders if o["status"] == "ready"]
    in_progress = [o for o in orders if o["status"] == "in_progress"]
    pending = [o for o in orders if o["status"] == "pending"]

    if ready:
        st.subheader(":material/notifications_active: Ready to pick up")
        for order in ready:
            with st.container(border=True):
                st.markdown(
                    f"# :green[#{order['id']}]  \n"
                    f"**{order['customer_name']}** — {order['item_name']}"
                )
                st.badge(
                    STATUS_LABELS["ready"],
                    icon=":material/check_circle:",
                    color="green",
                )

    if in_progress:
        st.subheader("In progress")
        for order in in_progress:
            with st.container(border=True):
                st.markdown(
                    f"### #{order['id']} — {order['customer_name']}\n"
                    f"{order['item_name']}"
                )
                st.badge(STATUS_LABELS["in_progress"], color="blue")

    if pending:
        st.subheader("Pending")
        for order in pending:
            with st.container(border=True):
                st.markdown(
                    f"**#{order['id']}** — {order['customer_name']} · {order['item_name']}"
                )
                st.badge(STATUS_LABELS["pending"], color="orange")


kitchen_display()
