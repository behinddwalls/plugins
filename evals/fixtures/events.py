import time


class EventStore:
    def __init__(self):
        self._events = []

    def add(self, name):
        event = {"name": name, "at": int(time.time() * 1000)}
        self._events.append(event)
        return event
