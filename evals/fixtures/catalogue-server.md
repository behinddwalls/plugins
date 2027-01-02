# Catalogue server

Serves search for the town library's catalogue, day and night. It holds about 80,000
records. Staff add and edit records during the day. At night, a few edits come in from
the self-service kiosks.

The server keeps its search index in /data/index and uses the index library, version
4.2, the same version as ix-repair. Before it saves an edit, it takes
/data/index/write.lock, waiting up to five minutes for it. Kiosk edits wait in a queue
meanwhile and are saved in order once it has the lock.

The server can't be stopped at night, because the kiosks need search.
