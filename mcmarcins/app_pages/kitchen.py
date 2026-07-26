"""Password-gated kitchen board for McMarcin's staff."""

import streamlit as st

import db
from db import NEXT_STATUS, STATUS_LABELS

KITCHEN_PASSWORD = "TRUSTMEIAMACOOK"

st.title("Kitchen")

if "kitchen_unlocked" not in st.session_state:
    st.session_state.kitchen_unlocked = False

if not st.session_state.kitchen_unlocked:
    st.info("Staff only — enter the kitchen password.")
    with st.form("kitchen_login"):
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Unlock", icon=":material/lock_open:")
    if submitted:
        if password == KITCHEN_PASSWORD:
            st.session_state.kitchen_unlocked = True
            st.rerun()
        else:
            st.error("Nope. Wrong password.")
    st.stop()

st.caption("Update order status or cancel an order.")

if st.button("Lock kitchen", icon=":material/lock:"):
    st.session_state.kitchen_unlocked = False
    st.rerun()

orders = db.list_orders(include_completed=False)

if not orders:
    st.write("No open orders. Nice work!")
else:
    for order in orders:
        status = order["status"]
        with st.container(border=True):
            top = st.container(horizontal=True, gap="medium")
            top.markdown(f"### #{order['id']}")
            top.badge(
                STATUS_LABELS.get(status, status),
                color={
                    "pending": "orange",
                    "in_progress": "blue",
                    "ready": "green",
                    "completed": "gray",
                }.get(status, "gray"),
            )
            st.write(f"**{order['customer_name']}** — {order['item_name']}")

            actions = st.container(horizontal=True, gap="small")
            next_status = NEXT_STATUS.get(status)
            if next_status:
                label = f"Mark as {STATUS_LABELS[next_status].lower()}"
                if actions.button(
                    label,
                    key=f"advance_{order['id']}",
                    icon=":material/arrow_forward:",
                    type="primary",
                ):
                    db.update_order_status(order["id"], next_status)
                    st.rerun()

            if actions.button(
                "Cancel",
                key=f"cancel_{order['id']}",
                icon=":material/delete:",
            ):
                db.delete_order(order["id"])
                st.rerun()
