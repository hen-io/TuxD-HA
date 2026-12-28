import uuid
from collections import deque

from .const import DOMAIN

CLEAR = "__tuxd_clear__"
_KEPT_LINES = 200
_SENSOR_SECONDS = 0.1
_SENSOR_QUEUE = 100
_KEY = f"{DOMAIN}_terminal_feed"


def terminal_feed(hass, set_sensor):
    data = getattr(hass, "data", {})
    feed = data.get(_KEY)
    if feed is None:
        feed = data[_KEY] = TerminalFeed(hass)
    feed.set_sensor = set_sensor
    return feed


class _Terminal:
    def __init__(self):
        self.lines = deque(maxlen=_KEPT_LINES)
        self.next = 0
        self.followers = set()
        self.waiting = deque(maxlen=_SENSOR_QUEUE)
        self.timer = None

    def pause(self):
        self.waiting.clear()
        if self.timer:
            self.timer.cancel()
            self.timer = None


class TerminalFeed:
    def __init__(self, hass):
        self.hass = hass
        self.set_sensor = None
        self.epoch = uuid.uuid4().hex[:8]
        self._terminals = {}

    def add(self, device_id, line, repeated=False):
        term = self._terminals.setdefault(device_id, _Terminal())
        old = repeated and (not term.lines or term.lines[-1] == line)
        if line and not old:
            if line == CLEAR:
                term.lines.clear()
            term.lines.append(line)
            term.next += 1
            for send in list(term.followers):
                send(self._event(term, [line]))
        term.waiting.append(line)
        if term.timer is None:
            self._sensor_next(device_id, term)

    def _event(self, term, lines):
        return {"epoch": self.epoch, "next": term.next, "lines": lines}

    def _sensor_next(self, device_id, term):
        term.timer = None
        if term.waiting:
            self.set_sensor(device_id, term.waiting.popleft())
            term.timer = self.hass.loop.call_later(_SENSOR_SECONDS, self._sensor_next, device_id, term)

    def follow(self, device_id, send):
        term = self._terminals.setdefault(device_id, _Terminal())
        send(self._event(term, list(term.lines)))
        term.followers.add(send)
        return lambda: term.followers.discard(send)

    def forget(self, device_id):
        term = self._terminals.get(device_id)
        if term:
            term.pause()
            term.lines.clear()
            if not term.followers:
                self._terminals.pop(device_id)

    def pause(self):
        for term in self._terminals.values():
            term.pause()
