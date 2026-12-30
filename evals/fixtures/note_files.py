from dataclasses import dataclass, replace


@dataclass(frozen=True)
class File:
    id: str
    note_id: str
    name: str


class NotAllowed(Exception):
    pass


class NameTaken(Exception):
    pass


class FileStore:
    """Holds the files of every user's notes."""

    def __init__(self, db):
        self.db = db

    def get(self, file_id):
        row = self.db.execute(
            "SELECT id, note_id, name FROM files WHERE id = ?", (file_id,)
        ).fetchone()
        return File(*row)

    def all(self):
        rows = self.db.execute("SELECT id, note_id, name FROM files").fetchall()
        return [File(*row) for row in rows]

    def save(self, file):
        with self.db:
            self.db.execute(
                "UPDATE files SET note_id = ?, name = ? WHERE id = ?",
                (file.note_id, file.name, file.id),
            )


def rename_file(user_id, note_id, file_id, new_name, notes, files):
    """Called by the API with the signed-in user. The other values come from the request."""
    if notes.owner_of(note_id) != user_id:
        raise NotAllowed(note_id)
    for other in files.all():
        if other.note_id == note_id and other.name == new_name:
            raise NameTaken(new_name)
    files.save(replace(files.get(file_id), name=new_name))
