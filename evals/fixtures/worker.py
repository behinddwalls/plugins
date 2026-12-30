from client import deliver


def run_job(send):
    for attempt in range(4):
        try:
            return deliver(send)
        except TimeoutError:
            if attempt == 3:
                raise
