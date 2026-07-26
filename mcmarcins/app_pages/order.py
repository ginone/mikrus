"""Client order form for McMarcin's."""

import streamlit as st

import db
from menu import MenuItem, load_menu

st.title("McMarcin's")
st.caption("Place your order — no payment required, just for fun!")

if "last_order_id" not in st.session_state:
    st.session_state.last_order_id = None
    st.session_state.last_order_name = None
    st.session_state.last_order_item = None

sections = load_menu()

for section in sections:
    if not section.items:
        continue
    st.subheader(section.title)
    for item in section.items:
        remaining = item.remaining()
        with st.container(border=True):
            cols = st.columns([1, 3] if item.image else [1])
            content = cols[-1]
            if item.image:
                cols[0].image(str(item.image), width="stretch")
            content.markdown(f"**{item.name}**")
            if item.description:
                content.write(item.description)
            if remaining is None:
                content.caption("In stock")
            elif remaining > 0:
                content.caption(f"{remaining} left")
            else:
                content.badge("Sold out", icon=":material/block:", color="red")

available: list[tuple[str, MenuItem]] = [
    (section.title, item)
    for section in sections
    for item in section.items
    if item.is_available()
]
section_titles_with_stock = {title for title, _ in available}
use_section_prefix = len(section_titles_with_stock) > 1

st.subheader("Your order")

if st.session_state.last_order_id is not None:
    st.success(
        f"Order placed! Your order number is **#{st.session_state.last_order_id}**. "
        f"({st.session_state.last_order_name} — {st.session_state.last_order_item})"
    )
    st.markdown(f"# #{st.session_state.last_order_id}")
    if st.button("Place another order", icon=":material/add:"):
        st.session_state.last_order_id = None
        st.session_state.last_order_name = None
        st.session_state.last_order_item = None
        st.rerun()
else:
    if not available:
        st.warning("Sorry, everything is sold out right now.")
    else:
        item_labels = {
            (
                f"{section_title} — {item.name}" if use_section_prefix else item.name
            ): item
            for section_title, item in available
        }
        with st.form("place_order"):
            customer_name = st.text_input("Your name")
            chosen_label = st.radio(
                "Pick one item",
                options=list(item_labels.keys()),
            )
            submitted = st.form_submit_button(
                "Place order",
                icon=":material/send:",
                type="primary",
            )

        if submitted:
            name = (customer_name or "").strip()
            if not name:
                st.error("Please enter your name.")
            else:
                item = item_labels[chosen_label]
                if not item.is_available():
                    st.error(f"{item.name} just sold out. Please pick something else.")
                else:
                    order_id = db.create_order(name, item.id, item.name)
                    st.session_state.last_order_id = order_id
                    st.session_state.last_order_name = name
                    st.session_state.last_order_item = item.name
                    st.rerun()
