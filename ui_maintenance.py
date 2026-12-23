import streamlit as st
from datetime import datetime

from devices import Device
from maintenance import MaintenancePlan
from maintenance_service import MaintenanceService


def show_maintenance():
    st.header("Wartungsverwaltung")

    devices = Device.find_all()
    if not devices:
        st.info("Bitte zuerst ein Gerät anlegen.")
        return

    # Wartungsplan für ein Gerät anlegen oder ändern
    st.subheader("Wartungsplan speichern")
    device = st.selectbox("Gerät auswählen", options=devices)
    plan = MaintenancePlan.find_by_attribute("id", device.id)

    with st.form(f"maintenance_form_{device.id}"):
        first_date = st.date_input(
            "Erster Wartungstermin",
            value=plan.first_maintenance.date() if plan else datetime.now().date()
        )
        interval = st.number_input(
            "Intervall in Tagen", min_value=1, step=1,
            value=plan.interval_days if plan else 90
        )
        cost = st.number_input(
            "Kosten pro Wartung (€)", min_value=0.0, step=10.0,
            value=float(plan.cost) if plan else 0.0
        )
        submitted = st.form_submit_button("Wartungsplan speichern")
        if submitted:
            try:
                MaintenanceService.save_plan(
                    device.id,
                    datetime.combine(first_date, datetime.min.time()),
                    int(interval), float(cost)
                )
                st.success("Wartungsplan gespeichert.")
            except ValueError as error:
                st.error(str(error))

    # Den nächsten Wartungstermin bei Bedarf verschieben
    next_date = MaintenanceService.next_maintenance(device.id)
    if next_date is not None:
        with st.form(f"next_maintenance_{device.id}"):
            new_date = st.date_input("Nächsten Wartungstermin ändern", value=next_date)
            if st.form_submit_button("Wartungstermin ändern"):
                try:
                    MaintenanceService.change_next_maintenance(device.id, new_date)
                    st.rerun()
                except ValueError as error:
                    st.error(str(error))

    # Alle nächsten Wartungstermine anzeigen
    st.subheader("Nächste Wartungen")
    rows = []
    for item in devices:
        next_date = MaintenanceService.next_maintenance(item.id)
        if next_date is not None:
            rows.append({
                "Gerät": item.name,
                "Inventarnummer": item.id,
                "Nächste Wartung": next_date.strftime("%d.%m.%Y")
            })

    if rows:
        st.table(sorted(rows, key=lambda row: datetime.strptime(
            row["Nächste Wartung"], "%d.%m.%Y"
        )))
    else:
        st.info("Keine kommenden Wartungen vorhanden.")

    # Kosten für die vier Quartale anzeigen
    st.subheader("Wartungskosten pro Quartal")
    year = st.number_input("Jahr", min_value=2000, max_value=9998,
                           value=datetime.now().year, step=1)
    costs = []
    for quarter in range(1, 5):
        costs.append({
            "Quartal": quarter,
            "Kosten (€)": MaintenanceService.cost_per_quarter(int(year), quarter)
        })
    st.table(costs)
