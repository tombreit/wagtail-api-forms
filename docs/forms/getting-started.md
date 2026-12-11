# Getting started

## What you need

- **Access.** Signing in only works once access has been granted to you, e.g. by adding you to a group in the central user directory of your organisation. Ask for it: {{ contact }}. Say which department or project you create forms for: that is your area (see below).
- **An account.** You sign in with your email address or user name and your password. If your organisation connects the Form Builder to its central user directory, this is your usual work account.
- **An area to work in.** Forms are grouped in areas, e.g. one per department or project. Until you have access to an area, the start page of the Form Builder says so, and you see no forms.

## Open the Form Builder

The Form Builder is at `/admin/` on its server, e.g. `https://forms.example.org/admin/`.

:::{only} not standalone
The button **Open the Form Builder** at the top of every page of this documentation leads there.
:::

The language of the Form Builder follows your browser. To change it, open your name at the bottom left, then **Account**, and choose a language.

## How forms are organised

Every form is a page of its own, the *form page*. The pages form a tree with three levels:

1. **Language**: one root page per language, e.g. English and German.
2. **Area**: a *container page* that groups the forms of a department or project. Permissions are given per area.
3. **Form page**: one form, with its fields, texts and settings.

The address of a form follows this tree: `/<language>/<area>/<form>/`, e.g. `https://forms.example.org/en/it-department/workshop-registration/`.

```{important}
The start page of the server (`/`), the language pages (`/en/`) and the area pages (`/en/it-department/`) never show a form: they only say *There is no form for this URL*. Share the full address of the form.
```

## Create a form

1. In the menu on the left, open **Pages** and go to your area.
2. Choose **Add child page**. The editor of a new form page opens.
3. On the tab **Content**, fill in:
   - **Title**: the heading of the form, also used for its address.
   - **Intro text** (optional): shown above the form, e.g. what the form is for.
   - **Form fields**: the questions of the form, see [Fields](fields.md).
   - **Outro text** (optional): shown below the fields, above the submit button.
   - **After submitting**: the text of the thank-you page, and optionally the [poll results](polls.md).
   - **Email** (optional): who gets an email for every submission, see [Submissions](submissions.md#email-notifications).
4. Save it with **Save draft**. A draft is not public yet.

If something is missing or wrong, e.g. a field without a label, the Form Builder marks the field and does not save until it is fixed.

## Preview

The preview shows the form as visitors will see it, also before it is published. Open it with the eye icon (**Preview**) on the right. The preview has two modes:

- **Form**: the form itself.
- **Landing page**: the thank-you page shown after submitting.

## Publish

**Publish** (the main button at the bottom of the editor) makes the form public. Its address is shown under **Live** in the status panel on the right; **View live** opens it.

The last part of the address is the **Slug** (tab **Promote**). It is made from the title when the form is first saved. You can shorten it, e.g. `workshop` instead of `registration-for-the-workshop-on-research-data`. Change it before you share the link: the old address stops working.

## Change a published form

Edit the form and choose **Publish** again. **Save draft** keeps your changes without publishing them: visitors still see the published version.

Changes to a form that already has submissions are safe, with two exceptions: do not delete fields, and do not rename the choices of a choice field, see [Fields](fields.md).

## What next?

- [Fields](fields.md): the field types and their settings.
- [Structuring a form](structure.md): headings and steps.
- [Testing, publishing, closing](publishing.md): test privately, schedule, close a form.
- [Embedding a form](embedding.md) in another website.
- [Frequently asked questions](faq.md).
