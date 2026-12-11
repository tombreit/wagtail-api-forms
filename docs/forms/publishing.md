# Testing, publishing, closing

## Test a form

- **Before publishing**, the [preview](getting-started.md#preview) shows the form and its thank-you page. Submitting is not possible in the preview.
- **After publishing**, only those who know its address find the form. You can test it yourself before you share the link.
- **Restrict access**: in the status panel on the right, **Privacy** → **Change privacy** offers
  - **Public**: everyone with the link (the default),
  - **Private, accessible to any logged-in users**: only people with an account of the Form Builder, e.g. for a poll among the staff,
  - **Private, accessible with a shared password**: everyone who knows the password,
  - **Private, accessible to users in specific groups**.

Delete your test submissions before you share the link, see [Submissions](submissions.md#delete-submissions). Otherwise they count in poll results and end up in the export.

## Schedule

A form can go online and offline at set times, e.g. to close a registration at its deadline:

1. In the status panel on the right, choose **Set schedule**.
2. Enter **Go-live date/time** and/or **Expiry date/time**.
3. Choose **Publish**. The schedule only takes effect with **Publish**.

The Form Builder carries out the schedule within a few minutes of the set time. After the expiry, the form is unpublished: its address shows "Page not found". The submissions are kept.

## Close a form

To end a registration or a poll right away, choose **Unpublish** in the actions menu (the three dots next to the title). The address of the form then shows "Page not found". The submissions are kept, and you can publish the form again later.

## Copy a form

In the actions menu, **Copy** creates a copy of the form, e.g. for next year's event. The copy has all fields and settings, but no submissions and no [API access](../admin/api-access.md). You choose its title, its address (**Slug**) and whether to publish it.

After copying, check the **Slug** of the copy (tab **Promote**): it decides the address of the form.

## History

In the actions menu, **History** shows who changed the form, and when. You can compare versions and bring back an earlier one.

## Delete a form

**Delete** in the actions menu deletes the form page **with all its submissions**. Export the submissions first if you still need them. Uploaded files are not deleted with it, see [Privacy checklist](privacy.md#uploaded-files-stay).
