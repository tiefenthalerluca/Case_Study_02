
import streamlit as st
from datetime import datetime
from devices import Device
from users import User


def show_devices():
    st.header("Geräteverwaltung")

    # Neues Gerät anlegen
    st.subheader("Gerät anlegen")

    users = User.find_all()

    if not users:
        st.warning(
            "Bitte zuerst einen Nutzer anlegen."
        )

    else:
        with st.form("device_form"):
            device_id = st.number_input(
                "Inventarnummer",
                min_value=1,
                step=1
            )

            name = st.text_input("Gerätename")

            responsible_person = st.selectbox(
                "Verantwortlicher Nutzer",
                options=users
            )

            end_of_life = st.date_input(
                "Lebensende des Geräts"
            )

            submitted = st.form_submit_button(
                "Gerät speichern"
            )

            if submitted:
                try:
                    if Device.find_by_attribute(
                        "id", int(device_id)
                    ) is not None:
                        raise ValueError(
                            "Inventarnummer existiert bereits."
                        )

                    device = Device(
                        id=int(device_id),
                        name=name,
                        responsible_person=responsible_person,
                        end_of_life=datetime.combine(
                            end_of_life,
                            datetime.min.time()
                        )
                    )

                    device.store_data()

                    st.success(
                        "Gerät erfolgreich gespeichert."
                    )

                except ValueError as error:
                    st.error(str(error))

    # Vorhandene Geräte anzeigen
    st.subheader("Geräteübersicht")

    devices = Device.find_all()

    device_data = []

    for device in devices:
        device_data.append({
            "Inventarnummer": device.id,
            "Gerätename": device.name,
            "Verantwortlicher": device.responsible_person.name,
            "Lebensende": device.end_of_life.strftime("%d.%m.%Y"),
            "Status": "Aktiv" if device.is_active else "Inaktiv"
        })

    if devices:
        st.table(device_data)
    else:
        st.info("Es sind noch keine Geräte vorhanden.")


    # Bestehendes Gerät bearbeiten
    st.subheader("Gerät bearbeiten")

    if devices and users:
        selected_device = st.selectbox(
            "Gerät auswählen",
            options=devices
        )

        user_index = next(
            i for i, user in enumerate(users)
            if user.id == selected_device.managed_by_user_id
        )

        with st.form(f"edit_device_{selected_device.id}"):

            new_name = st.text_input(
                "Gerätename",
                value=selected_device.name
            )

            new_responsible_person = st.selectbox(
                "Verantwortlicher Nutzer",
                options=users,
                index=user_index
            )

            new_end_of_life = st.date_input(
                "Lebensende des Geräts",
                value=selected_device.end_of_life.date()
            )

            new_is_active = st.checkbox(
                "Gerät aktiv",
                value=selected_device.is_active
            )

            submitted = st.form_submit_button(
                "Änderungen speichern"
            )

            if submitted:
                try:
                    selected_device.name = new_name.strip()

                    selected_device.set_managed_by_user_id(
                        new_responsible_person.id
                    )

                    selected_device.end_of_life = datetime.combine(
                        new_end_of_life,
                        datetime.min.time()
                    )

                    selected_device.is_active = new_is_active

                    selected_device.store_data()

                    st.rerun()

                except ValueError as error:
                    st.error(str(error))

    else:
        st.info("Keine Geräte zum Bearbeiten vorhanden.")

        # Gerät löschen
    st.subheader("Gerät löschen")

    all_devices = Device.find_all()

    if all_devices:
        device_to_delete = st.selectbox(
            "Gerät zum Löschen auswählen",
            options=all_devices
        )

        # Löschen bestätigen
        confirm_delete = st.checkbox(
            "Löschen bestätigen",
            key=f"delete_device_{device_to_delete.id}"
        )

        if st.button("Gerät löschen", disabled=not confirm_delete):
            try:
                device_to_delete.delete()
                st.rerun()

            except ValueError as error:
                st.error(str(error))

    else:
        st.info("Keine Geräte zum Löschen vorhanden.")


if __name__ == "__main__":
    
    show_devices()
