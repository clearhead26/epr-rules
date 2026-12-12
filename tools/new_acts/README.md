# Adding Acts/Rules to EPR Rules Search

Each `*.txt` file is the consolidated source markup for one entry (see the header of `lib.py` for the format).
Amendments are marked inline as `[[n]]{text}` with an `@note n|text|pdf-indexes` line giving the amending notification.

Rebuild one entry (copies Gazette PDFs, renders the consolidated PDF, installs into `EPR_app_pwa/data.json`):

    python3 build.py noise.txt aircons  src.pdf=pdf/g/noise/00_....pdf ...

The second argument is the id of the entry it should follow in the list. Paths inside `build.py` assume the repo is at /home/claude/epr-rules – change `APP` if needed.
`test_app.py <ids> "<search words>"` runs a headless check (needs playwright).
