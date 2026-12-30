import queue
import threading

MAX_LENGTH = 4000


class NoteTooLong(ValueError):
    pass


class NoteSaver:
    """Appends notes to a file on a background thread."""

    def __init__(self, path):
        self.path = path
        self.pending = queue.Queue()
        threading.Thread(target=self._run, daemon=True).start()

    def save(self, text):
        if len(text) > MAX_LENGTH:
            raise NoteTooLong(f"Note has {len(text)} characters, the limit is {MAX_LENGTH}")
        self.pending.put(text)

    def _run(self):
        while True:
            text = self.pending.get()
            try:
                with open(self.path, "a") as file:
                    file.write(text + "\n")
            finally:
                self.pending.task_done()
