import streamlit as st
from datetime import datetime, time

from devices import Device
from reservation_service import ReservationService
from users import User


def show_reservations():
    st.header("Reservierungsverwaltung")

    devices = Device.find_all()
    users = User.find_all()

    if not devices or not users:
        st.info("Bitte zuerst ein Gerät und einen Nutzer anlegen.")
        return

    # Reservierung für ein Gerät und einen Nutzer anlegen
    st.subheader("Reservierung anlegen")

    with st.form("reservation_form"):
        reservation_id = st.number_input("Reservierungsnummer", min_value=1, step=1)
        device = st.selectbox("Gerät", options=devices)
        user = st.selectbox("Nutzer", options=users)
        start_date = st.date_input("Startdatum")
        start_time = st.time_input("Startzeit", value=time(9, 0))
        end_date = st.date_input("Enddatum")
        end_time = st.time_input("Endzeit", value=time(17, 0))

        submitted = st.form_submit_button("Reservierung speichern")

        queued = st.form_submit_button("Zur Warteschlange hinzufügen")

        if submitted or queued:
            try:
                # Direkte Reservierung oder Bedarf für später speichern.
                action = ReservationService.add_request if queued else ReservationService.create_reservation
                action(
                    id=int(reservation_id),
                    user_id=user.id,
                    device_id=device.id,
                    start_date=datetime.combine(start_date, start_time),
                    end_date=datetime.combine(end_date, end_time)
                )
                st.success("Bedarf hinzugefügt." if queued else "Reservierung gespeichert.")
            except ValueError as error:
                st.error(str(error))

    # Reservierungen des gewählten Geräts anzeigen
    st.subheader("Reservierungen anzeigen")
    selected_device = st.selectbox("Gerät auswählen", options=devices)
    # Warteschlange des gewählten Geräts bedienen.
    count = ReservationService.queue_size(selected_device.id)
    st.write(f"Wartende Reservierungsbedarfe: {count}")
    if st.button("Ältesten Bedarf verarbeiten", disabled=count == 0):
        try:
            ReservationService.process_next_request(selected_device.id)
            st.rerun()
        except ValueError as error:
            st.error(str(error))

    reservations = ReservationService.get_reservations(selected_device.id)

    # Den aktuellen Status aus den Reservierungen berechnen
    if ReservationService.is_reserved(selected_device.id, datetime.now()):
        st.warning("Das Gerät ist gerade reserviert.")
    else:
        st.success("Das Gerät ist gerade nicht reserviert.")

    if reservations:
        data = []
        for reservation in reservations:
            data.append({
                "Nummer": reservation.id,
                "Nutzer": reservation.user_id,
                "Von": reservation.start_date.strftime("%d.%m.%Y %H:%M"),
                "Bis": reservation.end_date.strftime("%d.%m.%Y %H:%M")
            })
        st.table(data)
    else:
        st.info("Keine Reservierungen für dieses Gerät vorhanden.")

    # Eine vorhandene Reservierung entfernen
    st.subheader("Reservierung löschen")
    if reservations:
        reservation_to_delete = st.selectbox("Reservierung auswählen", options=reservations)
        confirm = st.checkbox("Löschen bestätigen")

        if st.button("Reservierung löschen", disabled=not confirm):
            try:
                ReservationService.delete_reservation(reservation_to_delete.id)
                st.rerun()
            except ValueError as error:
                st.error(str(error))
    else:
        st.info("Keine Reservierung zum Löschen vorhanden.")
