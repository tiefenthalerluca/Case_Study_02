
import streamlit as st
from ui_user import show_users
from ui_device import show_devices

st.title("Geräteverwaltung")

# Navigation zwischen den Verwaltungsbereichen
page = st.sidebar.radio(
    "Navigation",
    ["Geräteverwaltung", "Nutzerverwaltung"]
)

if page == "Nutzerverwaltung":
    show_users()

else:
    show_devices()
