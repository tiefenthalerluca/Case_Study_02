class ReservationQueue:
    def __init__(self, device_id):
        # Jedes Gerät hat seine eigene Warteschlange.
        self.device_id = device_id
        self._requests = []

    def enqueue(self, reservation):
        # Nur Reservierungsbedarfe für dieses Gerät aufnehmen.
        if reservation.device_id != self.device_id:
            raise ValueError("Reservierung gehört zu einem anderen Gerät.")

        self._requests.append(reservation)

    def dequeue(self):
        # Der zuerst eingetragene Bedarf wird zuerst entnommen.
        if not self._requests:
            return None

        return self._requests.pop(0)

    def size(self):
        return len(self._requests)
