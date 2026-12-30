# Seat reservations

Each request names one seat and one buyer. The API reads the seat by ID.
If it is available, the API writes the buyer ID to that row, then sends a
confirmation. Otherwise it replies "sold out". Reads and writes are separate
autocommit statements. The update matches only the seat ID.
