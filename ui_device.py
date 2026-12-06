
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


if __name__ == "__main__":
    show_devices()
