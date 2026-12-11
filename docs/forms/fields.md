# Fields

A form consists of form fields (**Form fields**). Every field has a field type and some settings. The editor only shows the settings that have an effect for the chosen field type, e.g. **Choices** only for choice fields. So choose the field type first.

The settings come in the same order for every field type: first the field type, then the required **Label**, then the general settings (**Help text**, **Required**, **Heading**, **CSS class names**), last the settings that only apply to some field types (**Choices**, **Default value**, **Placeholder**).

Saved form fields are collapsed in the editor. Their title bar shows the label and the field type; for page breaks, the heading and the step they start.

How to structure a form with headings and steps: [Structuring a form](structure.md). Surveys with results: [Thank-you page and polls](polls.md).

## Field types

| Field type in the editor | For | In poll results |
| --- | --- | --- |
| **Single line text** | short texts, e.g. a name | no |
| **Multi-line text** | longer texts, e.g. remarks | no |
| **Email** | email addresses; the format is checked | no |
| **Number** | numbers | no |
| **URL** | web addresses; the format is checked | no |
| **Checkbox** | a single checkbox, e.g. a consent | no |
| **Checkboxes** | several checkboxes, several answers possible | yes |
| **Drop down** | one answer from a list | yes |
| **Multiple select** | several answers from a list | yes |
| **Radio buttons** | one answer from a few visible options | yes |
| **Multiple Choice (typeahead)** | several answers from a long list, with search while typing | yes |
| **Date** | a date | no |
| **Date/time** | a date with a time | no |
| **Hidden field** | invisible; always sends its **Default value**, e.g. where the form is used | no |
| **Image file** | an uploaded image | no |
| **Document file** | an uploaded document; the allowed file types apply per form, see [Uploads](#uploads) | no |
| **Page break (starts a new step)** | not a question: splits the form into steps, see [Multi-step forms](structure.md#multi-step-forms) | – |

## Settings

:::{dropdown} Field type
The field type, see [Field types](#field-types). It decides which further settings are shown.
:::

:::{dropdown} Label
The question or the name of the field, shown above the input. Required for all field types except the page break.

You can change the label after publishing: submissions, export and API keep assigning the answers correctly, via an internal field name that is set when the field is first saved and never changes. The submission list and the export show the new label as the column heading.

```{warning}
Do not delete fields as long as their answers are needed. A deleted field disappears from the submission list and the export, also for earlier submissions.
```
:::

:::{dropdown} Help text (optional)
An explanation, also longer texts with links. Shown dimmed below the input. See also **Placeholder**.
:::

:::{dropdown} Required (optional)
Whether the field has to be filled in to submit the form. These fields are marked with `*` in the form; a note above the form explains the sign.

A required **Checkbox** has to be ticked, otherwise the form cannot be submitted. This suits a consent ("I have read the privacy notice."). For a yes/no question, use **Radio buttons** with the choices "Yes" and "No" instead.
:::

:::{dropdown} Heading (optional)
A heading above the field, to structure a longer form. For a page break: the heading of the new step. See [Structuring a form](structure.md).
:::

:::{dropdown} CSS class names (optional)
Your own CSS classes, separated by spaces. Most CSS classes of the user interface framework [Bootstrap 5](https://getbootstrap.com/docs/5.3/getting-started/introduction/) are supported. The classes are applied to a container element around the field.

Examples:

- A dividing line above the field: `border-top pt-2 mt-2`
- Highlight the whole field, including its help text: `alert alert-info`
- Radio buttons or checkboxes in one line instead of one below the other: `to-form-check-inline`
- A less prominent field (smaller input, muted text): `field-secondary`
:::

:::{dropdown} Choices (choice fields only)
The options of a choice field (**Checkboxes**, **Drop down**, **Multiple select**, **Radio buttons**, **Multiple Choice (typeahead)**): one per line. If everything is in one line, commas separate the options.

```{warning}
Do not rename options once the form is in use. Earlier submissions keep the old name, and no longer count in the [poll results](polls.md).
```
:::

:::{dropdown} Default value (optional)
A value the field is filled in with; visitors can change it (except for a **Hidden field**).

- **Checkboxes**: preselected options, one per line, written exactly as in **Choices**.
- **Radio buttons**, **Drop down**, **Multiple select**, **Multiple Choice (typeahead)**: one preselected option, written exactly as in **Choices**.
- **Checkbox**: e.g. "yes" ticks the field; empty, "no", "false" or "0" leaves it unticked.
- **Date**: in the format `YYYY-MM-DD`, e.g. `2027-03-01`.

A value that is none of the **Choices** (e.g. "Please choose") has no effect. A **Drop down** without a **Default value** shows its first option preselected.

Not for upload fields and page breaks.
:::

:::{dropdown} Placeholder (text fields only)
A short hint shown inside the input, which disappears as soon as something is typed. Similar to **Help text**. Only for field types in which browsers show it (texts, email, number, URL, Multiple Choice (typeahead)).
:::

## Uploads

**Image file** and **Document file** let visitors upload a file. Below the field, the form shows the maximum file size and the allowed file types.

- **Images**: the file types and the maximum size are the same for all forms (usually JPG and PNG).
- **Documents**: the allowed file types are set per form, not per field (usually PDF and TXT). Ask the administrators if you need other types, e.g. Word documents.
- Every file is checked: its size, its type (also by its content, not only by its name) and for viruses.

Where to find the uploaded files: [Submissions](submissions.md#uploaded-files).
