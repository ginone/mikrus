"""Client order form for McMarcin's."""

import streamlit as st

import db
from menu import MenuItem, load_menu

st.title("McMarcin's")
st.caption("Kliknij pozycję, żeby złożyć zamówienie — bez płatności, tylko dla zabawy!")

if "last_order_id" not in st.session_state:
    st.session_state.last_order_id = None
    st.session_state.last_order_name = None
    st.session_state.last_order_item = None


@st.dialog("Your order", width="small")
def order_dialog(item: MenuItem) -> None:
    """Modal to confirm an order for a selected menu item."""
    if item.image:
        st.image(str(item.image), width="stretch")
    st.markdown(f"**{item.name}**")
    if item.description:
        st.caption(item.description)

    with st.form(f"order_form_{item.id}"):
        customer_name = st.text_input("Your name")
        notes = st.text_area(
            "Dodatkowe uwagi",
            placeholder="np. bez cebuli, ekstra sos…",
        )
        submitted = st.form_submit_button(
            "Place order",
            icon=":material/send:",
            type="primary",
            width="stretch",
        )

    if submitted:
        name = (customer_name or "").strip()
        if not name:
            st.error("Please enter your name.")
        elif not item.is_available():
            st.error(f"{item.name} just sold out. Please pick something else.")
        else:
            order_id = db.create_order(
                name,
                item.id,
                item.name,
                notes=notes or "",
            )
            st.session_state.last_order_id = order_id
            st.session_state.last_order_name = name
            st.session_state.last_order_item = item.name
            st.rerun()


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
    st.divider()

sections = load_menu()
any_available = False

for section in sections:
    if not section.items:
        continue
    st.subheader(section.title)
    for item in section.items:
        remaining = item.remaining()
        available = item.is_available()
        any_available = any_available or available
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

            if available:
                if content.button(
                    item.name,
                    key=f"order_{item.id}",
                    icon=":material/shopping_bag:",
                    type="primary",
                    width="stretch",
                ):
                    order_dialog(item)
            else:
                content.button(
                    "Sold out",
                    key=f"soldout_{item.id}",
                    disabled=True,
                    width="stretch",
                )

if not any_available:
    st.warning("Sorry, everything is sold out right now.")
