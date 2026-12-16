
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

    
    # Bereich zum Löschen von vorhandenen Nutzern
    st.subheader("Nutzer löschen")

    # Alle gespeicherten Nutzer aus der Datenbank laden
    all_users = User.find_all()

    # Prüfen, ob mindestens ein Nutzer vorhanden ist
    if all_users:

        # Auswahlfeld für den Nutzer erstellen,
        # der gelöscht werden soll
        selected_user = st.selectbox(
            "Nutzer zum Löschen auswählen",
            options=all_users
        )

        # Bestätigung abfragen, um ein versehentliches
        # Löschen eines Nutzers zu vermeiden
        confirm_delete = st.checkbox(
            "Löschen bestätigen"
        )

        # Der Button ist erst aktiv, wenn das Löschen
        # durch die Checkbox bestätigt wurde
        if st.button("Nutzer löschen", disabled=not confirm_delete):
            try:
                # Die vorhandene Löschmethode der Klasse User aufrufen
                # Dabei wird geprüft, ob der Nutzer noch für
                # ein Gerät verantwortlich ist
                selected_user.delete()

                # Die Benutzeroberfläche neu laden,
                # damit die Nutzerliste aktualisiert wird
                st.rerun()

            except ValueError as error:
                # Eine Fehlermeldung anzeigen, wenn der Nutzer
                # nicht gelöscht werden kann
                st.error(str(error))

    else:
        # Hinweis anzeigen, wenn keine Nutzer vorhanden sind
        st.info("Keine Nutzer zum Löschen vorhanden.")

if __name__ == "__main__":
    show_users()
