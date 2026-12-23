import streamlit as st
from ui_user import show_users
from ui_device import show_devices
from ui_reservation import show_reservations
from ui_maintenance import show_maintenance

st.title("Geräteverwaltung")

# Navigation zwischen den Verwaltungsbereichen
st.sidebar.radio(
    "Navigation",
    ["Geräteverwaltung", "Nutzerverwaltung", "Reservierungsverwaltung", "Wartungsverwaltung"],
    key="view"
)
page = st.session_state["view"]

if page == "Nutzerverwaltung":
    show_users()
elif page == "Reservierungsverwaltung":
    show_reservations()
elif page == "Wartungsverwaltung":
    show_maintenance()
else:
    show_devices()
