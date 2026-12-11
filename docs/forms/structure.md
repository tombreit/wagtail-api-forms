# Structuring a form

Long forms are easier to fill in when they are structured. There are four means for this, from the smallest to the largest:

| Means | For | Where |
| --- | --- | --- |
| Dividing lines and highlights | set a field apart or stress a note | **CSS class names** of a field |
| Headings | group fields that belong together | **Heading** of a field |
| Steps | split a long form into parts that are filled in one after the other | form field of the type **Page break (starts a new step)** |
| Intro and outro text | explain what the form is about, and inform before submitting | **Intro text** and **Outro text** of the form page |

Rule of thumb: up to about ten fields, headings are enough. If a form has several clearly separate parts (e.g. personal details, project, documents), steps are worth it.

## Headings

The **Heading** of a field puts a heading above this field. It applies to all following fields up to the next heading, so it is enough to fill it in for the first field of a group.

A form for an event could be structured like this:

| Field | **Heading** |
| --- | --- |
| Name | Contact |
| Email | |
| Attending (Checkboxes: Talk, Workshop, Dinner) | Programme |
| Dietary requirements (Radio buttons) | |
| Remarks | Other |

## Dividing lines and highlights

With **CSS class names** you can put a dividing line above a field (`border-top pt-2 mt-2`) or highlight a field as a note (`alert alert-info`). More classes under [Fields](fields.md), setting **CSS class names**.

## Multi-step forms

A form field of the type **Page break (starts a new step)** splits a form into steps. All fields up to the next page break form one step. A page break has no **Label**; its **Heading** (optional) is the heading of the new step.

```{image} ../img/structure-steps.png
:alt: The last step of a multi-step form
```

How visitors experience the form:

- They see one step at a time, with a progress indicator ("Step 2 of 3") and the buttons "Back" and "Next".
- "Next" checks the answers of the current step (required fields, email format, file type and so on). Errors are shown right in the step.
- "Back" checks nothing; all answers are kept, also selected files.
- Only the last step submits the form, with the answers of all steps, as one single submission. The captcha (if activated) is in the last step.
- **Intro text** and **Outro text** are shown in every step, above and below the fields.

Nothing changes for the evaluation: submissions, export, email and API contain the answers of all steps, without page breaks.

In the editor, the title bar of a page break shows its heading and the step it starts (e.g. "Step 2"). So the structure is visible also with collapsed fields; after moving or deleting a field, it is updated immediately.

Rules for page breaks:

- A page break at the very beginning does not start a new step, it only sets the heading of the first step.
- Several page breaks in a row make one step; the heading of the last one applies.
- A page break at the end is ignored.

```{warning}
A saved page break cannot be turned into an input field (and vice versa). Delete the field and add a new one instead.
```

### Example: application for a guest stay

A form with three steps. The first page break is at the very beginning and gives the first step its heading.

| Field type | Label | Heading | Required |
| --- | --- | --- | --- |
| Page break | | About you | |
| Single line text | Name | | ✓ |
| Email | Email address | | ✓ |
| Single line text | Home institution | | ✓ |
| Page break | | Your project | |
| Date | Desired start | | ✓ |
| Date | Desired end | | ✓ |
| Multi-line text | Research project (short) | | ✓ |
| Page break | | Documents | |
| Document file | CV | | ✓ |
| Document file | List of publications | | |
| Checkbox | I have read the privacy notice. | | ✓ |

Tips:

- One topic per step, and rather few fields; a short first step makes it easier to start.
- The heading of a step says what it is about ("Your project"), not just "Step 2"; the progress indicator shows the number.
- Upload fields can be in any step. The files are checked when moving on to the next step, and only stored on submitting.
