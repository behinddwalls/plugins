def upload_photo(storage, photo):
    """Send one photo to storage. Raises TimeoutError after ten seconds."""
    with storage.connection() as connection:
        return connection.put(photo.name, photo.data, timeout=10)
