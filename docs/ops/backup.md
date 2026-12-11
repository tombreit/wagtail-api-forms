# Backup and maintenance

## What to back up

- `.env`: the configuration.
- `_data/db/db.snapshot.sqlite3`: the database, see below.
- `_data/media/` and `_data/attachments/`: the files of the admin (logos) and the uploaded files of the submissions.

## The database snapshot

Restore the database from `_data/db/db.snapshot.sqlite3`, not from the live `_data/db/db.sqlite3`.

The live database runs in WAL mode. Copying `db.sqlite3` while the app is running does **not** give a usable backup, even with the `db.sqlite3-wal` sidecar copied alongside it: the copy is not atomic, so a checkpoint running between the two reads can leave the pair missing committed transactions. This was already true before WAL, for a single-file copy. The huey consumer therefore writes a consistent snapshot to `db.snapshot.sqlite3` every hour, using `VACUUM INTO` ([sqlite-snapshot](https://github.com/tombreit/sqlite-snapshot)). The snapshot is integrity-checked, replaces the previous one atomically and has the same file permissions as `db.sqlite3`. To write one on demand, e.g. before a risky deploy:

```bash
./manage.py sqlite_snapshot
```

```{note}
The snapshot is only refreshed while the huey consumer is running. If huey is down the file goes stale silently, so monitor its modification time.
```

## Uploaded files of deleted submissions

Deleting a submission or a form does not delete its uploaded files: the attachment keeps its file and loses its submission. To list these files:

```bash
./manage.py shell -c "
from wagtail_api_forms.formpages.models import Attachment
for attachment in Attachment.objects.filter(form_submission__isnull=True):
    print(attachment.created_at, attachment.file.name)
"
```

A file is attached to its submission only after it has been stored, a moment later; an attachment created in the last minutes may still be in the middle of a submission. To delete the files older than a day together with their attachments:

```bash
./manage.py shell -c "
from datetime import timedelta
from django.utils import timezone
from wagtail_api_forms.formpages.models import Attachment
orphans = Attachment.objects.filter(
    form_submission__isnull=True,
    created_at__lt=timezone.now() - timedelta(days=1),
)
for attachment in orphans:
    attachment.file.delete(save=False)
    attachment.delete()
"
```
