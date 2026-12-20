import streamlit as st
from ui_user import show_users
from ui_device import show_devices
from ui_reservation import show_reservations

st.title("Geräteverwaltung")

# Navigation zwischen den Verwaltungsbereichen
page = st.sidebar.radio(
    "Navigation",
    ["Geräteverwaltung", "Nutzerverwaltung", "Reservierungsverwaltung"]
)

if page == "Nutzerverwaltung":
    show_users()
elif page == "Reservierungsverwaltung":
    show_reservations()
else:
    show_devices()
