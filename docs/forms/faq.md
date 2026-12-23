# Frequently asked questions

## General

### Where is the Form Builder?

At `/admin/` on its server, e.g. `https://forms.example.org/admin/`.

:::{only} not standalone
The button **Open the Form Builder** at the top of every page of this documentation leads there.
:::

### The start page of the server shows no form

That is how it should be: the start page of the server (`/`) never shows a form, it only says *There is no form for this URL*. Every form has its own address, such as `https://forms.example.org/en/<area>/<form>/`.

- To **fill in a form**, use the link you have been given.
- To **create forms**, open the Form Builder at `/admin/`.

### Everything is in English, I want German (or the other way round)

The language of the Form Builder follows your browser. To choose another one, open your name at the bottom left, then **Account**, and change the language.

### How do I create a form?

See [Getting started](getting-started.md#create-a-form).

### How do I edit a form?

In the menu on the left, open **Pages**, go to the form and choose **Edit** (the pencil). Editing is also offered in other places, often in a menu behind three dots.

### How can I test a form?

See [Testing, publishing, closing](publishing.md#test-a-form).

### How do I translate a form?

See [Multilingual forms](multilingual.md).

### What do I have to check after copying a form?

Its address: tab **Promote**, **Slug**. See [Copy a form](publishing.md#copy-a-form).

## Features

### What do the settings of the fields mean?

See [Fields](fields.md).

### Can I split a long form into several steps?

Yes, with headings and page breaks. See [Structuring a form](structure.md).

### What do visitors see after submitting?

A thank-you page with the **Thank you text** of the form and, for polls, the results so far. See [Thank-you page and polls](polls.md).

### Can I run a poll and show the results?

Yes. See [Thank-you page and polls](polls.md).

### Can I use a captcha?

Yes. In the editor of the form, on the tab **Settings**, tick **Use captcha** and publish. Visitors then see an image with four digits, and have to add one to each digit: 9 becomes 0. For the image 4 7 0 9, the answer is 5 8 1 0. In a multi-step form, the captcha is in the last step.

### Can I allow other file types for a document upload?

Yes, per form: ask the administrators. See [Uploads](fields.md#uploads).

### Can I close a form at a certain date?

Yes, with an expiry date. See [Schedule](publishing.md#schedule).

## Submissions

### Where are the submissions?

In the menu on the left, under **Forms**. See [Submissions](submissions.md).

### How do I get notified of a new submission?

Enter your email address as **To address** in the section **Email** of the form. See [Email notifications](submissions.md#email-notifications).

### Do visitors get a confirmation email?

No. The Form Builder cannot send confirmations, as it does not know whether a field such as "Email" holds the address of the visitor.

### Visitors are told that there are too many submissions

A form accepts up to 100 submissions from one network within 10 minutes. After that, visitors of this network see a message, keep their answers (except uploaded files), and can submit the form a few minutes later. If many people will submit a form at the same time and place, e.g. in a lecture hall, ask the administrators beforehand to raise the limit.

### An uploaded file cannot be opened

Uploaded files only open if you are signed in to the Form Builder and may edit the form (or are in a network approved by the administrators), and once they have been checked for viruses, which usually takes a few seconds. Sign in, and try again a little later. See [Uploaded files](submissions.md#uploaded-files).

## Sign-in and permissions

### How do I sign in?

Open the Form Builder at `/admin/` and sign in with your email address or user name, and your password.

With **Remember me**, you stay signed in for 12 hours. Without it, you are signed out when you close the browser, and after 12 hours at the latest.

### I cannot sign in

- Use the same email address or user name and password as for your work account.
- Without access, signing in fails the same way as with a wrong password: *… didn't match, or you have no access to the Form Builder yet*. Ask for access: {{ contact }}.
- The Form Builder cannot reset passwords that belong to your work account; ask your IT department.

### I do not see my form, or my area

Permissions are given per area: everyone sees only the areas and forms they may edit. Ask for access to the area: {{ contact }}. See [Areas and permissions](../admin/areas-and-permissions.md).
