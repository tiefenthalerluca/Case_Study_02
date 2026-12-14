
import streamlit as st
from datetime import date

st.title("Geräteverwaltung")
st.caption("UI-Mockup – Case Study I")

st.subheader("Neues Gerät anlegen")

# Beispieldaten für das Mockup
users = [
    "Max Mustermann",
    "Anna Müller",
    "Thomas Bauer"
]

with st.form("mockup_device_form"):
    device_id = st.number_input(
        "Inventarnummer",
        min_value=1,
        value=1003,
        step=1
    )

    name = st.text_input("Gerätename")

    responsible_person = st.selectbox(
        "Verantwortlicher Nutzer",
        options=users
    )

    end_of_life = st.date_input(
        "Lebensende des Geräts",
        value=date(2030, 12, 31)
    )

    submitted = st.form_submit_button("Gerät speichern")

    if submitted:
        if not name.strip():
            st.error("Bitte einen Gerätenamen eingeben.")
        else:
            st.success(
                f"Gerät '{name}' wurde beispielhaft angelegt."
            )

st.subheader("Geräteübersicht")

devices = [
    {
        "Inventarnummer": 1001,
        "Gerätename": "3D-Drucker",
        "Verantwortlicher": "Max Mustermann",
        "Status": "Aktiv"
    },
    {
        "Inventarnummer": 1002,
        "Gerätename": "Lasercutter",
        "Verantwortlicher": "Anna Müller",
        "Status": "Aktiv"
    }
]

st.table(devices)
