# Uploads and attachments

## File types and sizes

- **Maximum file size** and **image file types**: the same for all forms, set by the operators (`FORMBUILDER_MAX_UPLOAD_MB`, `FORMBUILDER_ALLOWED_IMAGE_FILE_TYPES`, see [Configuration](../ops/configuration.md#uploads)).
- **Document file types**: per form. In the editor of the form, tab **Settings**, **Allowed document file types**, e.g. `.pdf, .docx`. Each type needs its leading dot. Only administrators see this setting. New forms start with the types set by the operators (`FORMBUILDER_ALLOWED_DOCUMENT_FILE_TYPES`).

Every upload is checked: its size, its extension, its actual type by its content (a renamed file is rejected), and for viruses.

## Attachments

The menu **Attachments** lists all uploaded files, with the result of the virus scan:

- **Virus scan at**: when the file was scanned; empty while the scan is pending.
- **Virus scan passed**: the scan found nothing. Only such files can be opened (if virus scanning is switched on).
- **Virus scan result**: why a file did not pass, e.g. the name of the virus, or an error of the scan (starting with `scan_error:`), which is then retried. `Heuristics.Limits.Exceeded` means that the file is too large or too deeply nested when unpacked to be scanned completely.
- **Form submission**: the submission the file belongs to; empty if the submission has been deleted.

## Who can open uploaded files

A link to an uploaded file opens it only for

- signed-in users who may edit the form, and so see its submissions, see [Areas and permissions](areas-and-permissions.md), and
- computers with one of the network addresses set by the operators (`FORMBUILDER_WHITELIST_IPS_ATTACHMENT_REQUEST`, exact addresses), e.g. a server that processes the submissions;

and only once the virus scan has passed. This also applies to the recipients of the emails.

If the submission has been deleted, only administrators and these computers can open its files.

## Deleting uploaded files

Deleting a submission or a form does not delete its uploaded files: they stay on the server, and their entry in **Attachments** loses its submission. Deleting the entry in **Attachments** does not remove the file from the server either. To remove the files completely, ask the operators, see [Backup and maintenance](../ops/backup.md#uploaded-files-of-deleted-submissions).
