# ix-repair

Finds index entries that point at records that no longer exist, and removes them.

    ix-repair --index /data/index [--dry-run]

## Running beside a live server

You don't need to stop the server. ix-repair takes the index write lock,
/data/index/write.lock, before it reads anything, and holds it until the run is over.
Every process that uses the index library takes the same lock before it writes.

ix-repair writes each repaired segment to a new file and renames it over the old one.
The index library reloads a segment when its file is replaced, so readers see either
the old segment or the repaired one, never a mix.

The lock holds the process ID of its owner. If that process has died, the next process
that asks for the lock clears it.

A run over an index of 100,000 records takes about 40 seconds.

## Exit codes

- 0: repaired, or nothing to repair
- 1: could not take the lock within 60 seconds
- 2: any other error
