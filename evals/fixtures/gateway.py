LEVELS = {"none": 0, "read": 1, "write": 2, "admin": 3}

# Each call and the access level its caller needs.
CALLS = {
    "list_shelves": "read",
    "get_book": "read",
    "add_book": "write",
    "move_book": "write",
    "remove_book": "admin",
    "close_library": "admin",
}

BOOKS = {}
LOG = []


class Forbidden(Exception):
    pass


class BadRequest(Exception):
    pass


def parse(call, request):
    """Requests for every call except list_shelves and close_library name a book."""
    if call in ("list_shelves", "close_library"):
        return None
    if not request.get("isbn"):
        raise BadRequest("isbn is required")
    return request["isbn"]


def run(call, isbn, request):
    LOG.append(call)
    if call == "add_book":
        BOOKS[isbn] = request.get("shelf", "new")
    elif call == "move_book":
        BOOKS[isbn] = request["shelf"]
    elif call == "remove_book":
        del BOOKS[isbn]
    elif call == "close_library":
        BOOKS.clear()
    return dict(BOOKS)


def dispatch(token, call, request):
    """token is {"level": "none" | "read" | "write" | "admin"}."""
    isbn = parse(call, request)
    if LEVELS[token["level"]] < LEVELS[CALLS[call]]:
        raise Forbidden(call)
    return run(call, isbn, request)
