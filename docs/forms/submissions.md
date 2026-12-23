# Submissions

Every submission of a form is stored in the Form Builder. You can view, filter, export and delete the submissions, and have an email sent for each one.

## View submissions

- In the menu on the left, **Forms** lists all forms you may edit. Choose a form to see its submissions.
- In the editor of a form, the tab **Content** shows how many submissions there are and when the last one came in, with a link to them.

The list has one row per submission and one column per field, plus:

- **Submission date**: when the form was submitted.
- **IP**: the network address of the visitor, shortened to its network part (IPv4 without its last number, IPv6 without its last 80 bits). It does not identify a single computer.
- **Referrer**: the page the visitor came from, e.g. the website in which the form is embedded.

The columns show the current labels of the fields. Answers of deleted fields are no longer shown, see [Fields](fields.md#settings).

Every language version of a form is a page of its own, with its own submissions, see [Multilingual forms](multilingual.md).

## Filter and export

- **Date from** and **Date to** limit the list to a period.
- **Download XLSX** (Excel) and **Download CSV** export the submissions shown, with all columns.

Exported files contain personal data: store them only where they are protected, and delete them when no longer needed, see [Privacy checklist](privacy.md).

## Delete submissions

Tick the submissions in the list and choose **Delete selected submissions**. Do this e.g. with test submissions before a form starts, and with submissions that are no longer needed.

```{important}
Deleting submissions does not delete the files uploaded with them. See [Privacy checklist](privacy.md#uploaded-files-stay).
```

Deleting a form page deletes all its submissions.

## Email notifications

In the section **Email** of a form, you can have an email sent for every submission:

- **To address**: who gets the email. Separate several addresses with commas.
- **From address** (optional): the sender. Empty means the default sender of the Form Builder.
- **Subject**: the same for all submissions of this form, e.g. for a filter rule in your mailbox.

The email lists the title and address of the form, the time of the submission, and every answer as "Label: value". Uploaded files are not attached: the email contains links to them, see below.

Without a **To address**, no email is sent; the submissions are stored all the same.

Every submission is stored first, then emailed. If the email cannot be sent, e.g. because the mail server is being maintained, it is not sent again later: the submission list is always complete, the mailbox may not be.

The Form Builder does not send a confirmation to the person who submitted the form: it does not know whether a field such as "Email" holds their address.

## Uploaded files

Files uploaded with a form appear in the submission list, in the export and in the email as links. A link opens the file only

- if you are signed in to the Form Builder and may edit the form, or your computer is in a network approved by the administrators, and
- once the file has been checked for viruses. This usually takes a few seconds; until then, the link says that the file has not been checked yet. Files with a virus are never delivered.

This also applies to everyone who receives the submissions by email. If a recipient needs the files, ask the administrators to give them access to the area of the form.

## Fetch submissions automatically

Other systems can fetch the submissions of a form via an API, e.g. to process applications further. Ask the administrators, see [API access](../admin/api-access.md).
