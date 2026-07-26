"""McMarcin's — family burger order toy app."""

import streamlit as st

import db

st.set_page_config(
    page_title="McMarcin's",
    page_icon=":material/lunch_dining:",
    layout="wide",
)

db.init_db()

page = st.navigation(
    [
        st.Page(
            "app_pages/order.py",
            title="Zamów",
            icon=":material/restaurant_menu:",
        ),
        st.Page(
            "app_pages/dashboard.py",
            title="Tablica zamówień",
            icon=":material/tv:",
        ),
        st.Page("app_pages/kitchen.py", title="Kuchnia", icon=":material/skillet:"),
    ],
    position="top",
)

page.run()
