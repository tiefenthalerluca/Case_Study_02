
import streamlit as st
from users import User


def show_users():
    st.header("Nutzerverwaltung")

    # Neuen Nutzer anlegen
    st.subheader("Nutzer anlegen")

    with st.form("user_form"):
        name = st.text_input("Name")
        email = st.text_input("E-Mail-Adresse")

        submitted = st.form_submit_button("Nutzer speichern")

        if submitted:
            try:
                user = User(email, name)
                user.store_data()
                st.success("Nutzer erfolgreich gespeichert.")

            except ValueError as error:
                st.error(str(error))

    # Vorhandene Nutzer anzeigen
    st.subheader("Nutzerübersicht")

    # Nutzer suchen
    search = st.text_input("Nutzer suchen").strip().lower()

    users = User.find_all()

    if search:
        users = [
            user for user in users
            if search in user.name.lower()
            or search in user.id.lower()
        ]

    user_data = []

    for user in users:
        user_data.append({
            "Name": user.name,
            "E-Mail-Adresse": user.id
        })

    if users:
        st.table(user_data)
    elif search:
        st.info("Keine passenden Nutzer gefunden.")
    else:
        st.info("Es sind noch keine Nutzer vorhanden.")

if __name__ == "__main__":
    show_users()
