"""Password-gated kitchen board for McMarcin's staff."""

from datetime import timedelta
from typing import Literal

import streamlit as st

import db
from db import NEXT_STATUS, STATUS_LABELS
from menu import get_item

KITCHEN_PASSWORD = "TRUSTMEIAMACOOK"

BadgeColor = Literal[
    "red", "orange", "yellow", "blue", "green", "violet", "gray", "grey", "primary"
]
STATUS_BADGE_COLORS: dict[str, BadgeColor] = {
    "pending": "orange",
    "in_progress": "blue",
    "ready": "green",
    "completed": "gray",
}

st.title("Kuchnia")

if "kitchen_unlocked" not in st.session_state:
    st.session_state.kitchen_unlocked = False

if not st.session_state.kitchen_unlocked:
    st.info("Tylko dla personelu — podaj hasło do kuchni.")
    with st.form("kitchen_login"):
        password = st.text_input("Hasło", type="password")
        submitted = st.form_submit_button("Odblokuj", icon=":material/lock_open:")
    if submitted:
        if password.lower() == KITCHEN_PASSWORD.lower():
            st.session_state.kitchen_unlocked = True
            st.rerun()
        else:
            st.error("Nie. Złe hasło.")
    st.stop()

st.caption("Aktualizuj status zamówienia lub anuluj je. Odświeża się co kilka sekund.")

if st.button("Zablokuj kuchnię", icon=":material/lock:"):
    st.session_state.kitchen_unlocked = False
    st.rerun()


@st.fragment(run_every=timedelta(seconds=5))
def kitchen_board() -> None:
    orders = db.list_orders(include_completed=False)

    if not orders:
        st.write("Brak otwartych zamówień. Dobra robota!")
        return

    for order in orders:
        status = order["status"]
        menu_item = get_item(order["item_id"])
        with st.container(border=True):
            cols = st.columns([1, 4] if menu_item and menu_item.image else [1])
            content = cols[-1]
            if menu_item and menu_item.image:
                cols[0].image(str(menu_item.image), width="stretch")

            top = content.container(horizontal=True, gap="medium")
            top.markdown(f"### #{order['id']}")
            status_label = STATUS_LABELS.get(status) or str(status)
            top.badge(
                status_label,
                color=STATUS_BADGE_COLORS.get(status, "gray"),
            )
            content.write(f"**{order['customer_name']}** — {order['item_name']}")
            notes = (order["notes"] or "").strip()
            if notes:
                content.info(f"Uwagi: {notes}")

            actions = content.container(horizontal=True, gap="small")
            next_status = NEXT_STATUS.get(status)
            if next_status:
                label = f"Oznacz jako {STATUS_LABELS[next_status].lower()}"
                if actions.button(
                    label,
                    key=f"advance_{order['id']}",
                    icon=":material/arrow_forward:",
                    type="primary",
                ):
                    db.update_order_status(order["id"], next_status)
                    st.rerun(scope="fragment")

            if actions.button(
                "Anuluj",
                key=f"cancel_{order['id']}",
                icon=":material/delete:",
            ):
                db.delete_order(order["id"])
                st.rerun(scope="fragment")


kitchen_board()
