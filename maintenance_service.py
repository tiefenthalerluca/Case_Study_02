from datetime import date, datetime, timedelta

from devices import Device
from maintenance import MaintenancePlan


class MaintenanceService:

    @staticmethod
    def save_plan(device_id, first_maintenance, interval_days, cost):
        # Prüfen, ob das Gerät wirklich vorhanden ist
        device = Device.find_by_attribute("id", device_id)
        if device is None:
            raise ValueError("Gerät existiert nicht.")

        plan = MaintenancePlan(device_id, first_maintenance, interval_days, cost)
        plan.store_data()
        return plan

    @staticmethod
    def change_next_maintenance(device_id, new_date):
        plan = MaintenancePlan.find_by_attribute("id", device_id)
        device = Device.find_by_attribute("id", device_id)
        if plan is None or device is None:
            raise ValueError("Kein Wartungsplan vorhanden.")
        if not isinstance(new_date, date) or isinstance(new_date, datetime):
            raise ValueError("Ungültiges Wartungsdatum.")
        if new_date < date.today() or new_date >= device.end_of_life.date():
            raise ValueError("Wartung muss zwischen heute und dem Lebensende liegen.")
        # Der geänderte Termin ist der neue Bezugspunkt für das Intervall.
        plan.first_maintenance = datetime.combine(new_date, datetime.min.time())
        plan.store_data()
        return plan

    @staticmethod
    def next_maintenance(device_id, reference_date=None):
        plan = MaintenancePlan.find_by_attribute("id", device_id)
        device = Device.find_by_attribute("id", device_id)
        if plan is None or device is None:
            return None

        if reference_date is None:
            reference_date = date.today()

        first = plan.first_maintenance.date()
        end = device.end_of_life.date()
        if reference_date <= first:
            next_date = first
        else:
            # Die Anzahl der vergangenen Intervalle direkt berechnen
            days = (reference_date - first).days
            steps = (days + plan.interval_days - 1) // plan.interval_days
            next_date = first + timedelta(days=steps * plan.interval_days)

        if next_date >= end:
            return None
        return next_date

    @staticmethod
    def cost_per_quarter(year, quarter):
        # Den ersten und letzten Tag des Quartals bestimmen
        if not isinstance(year, int) or year < 1 or year > 9998:
            raise ValueError("Ungültiges Jahr.")
        if quarter not in (1, 2, 3, 4):
            raise ValueError("Ungültiges Quartal.")

        start = date(year, 3 * quarter - 2, 1)
        if quarter == 4:
            end = date(year + 1, 1, 1)
        else:
            end = date(year, 3 * quarter + 1, 1)

        total = 0.0
        for plan in MaintenancePlan.find_all():
            device = Device.find_by_attribute("id", plan.device_id)
            if device is None:
                continue

            # Nach dem Lebensende gibt es keine Wartung mehr
            end_date = min(end, device.end_of_life.date())
            next_date = MaintenanceService.next_maintenance(plan.device_id, start)
            if next_date is None or next_date >= end_date:
                continue

            # Wartungen im Quartal ohne lange Schleife zählen
            count = (end_date.toordinal() - 1 - next_date.toordinal()) // plan.interval_days + 1
            total += count * plan.cost

        return total
