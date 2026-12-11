# Thank-you page and polls

## The thank-you page

After submitting a form, visitors come to its thank-you page (`<address of the form>/thank-you/`). This applies to all forms.

- It shows the **Thank you text** of the form (section **After submitting**). If there is none, it says "Thank you. Your answers have been sent."
- Reloading the page does not submit the form again.
- Only the person who has just submitted the form sees the thank-you page, and only for 30 minutes; everyone else is sent to the form. So on a shared computer, the next person does not see the answers of the previous one.
- A link leads back to the (empty) form, to fill it in again.
- Embedded forms (`?embed=true`) stay embedded.

In the editor, the preview mode **Landing page** shows what the thank-you page looks like.

## Show results

For polls, the thank-you page can show the results so far:

1. Create a form with choice questions: **Radio buttons**, **Drop down**, **Checkboxes**, **Multiple select** or **Multiple Choice (typeahead)**.
2. On the tab **Content**, section **After submitting**, tick **Show poll results after submitting**.
3. Publish.

After submitting, visitors see "Results so far" below the thank-you text: for every choice question, how often each option was chosen, in percent and as a count. Their own answers are marked.

```{image} ../img/polls-results.png
:alt: Results of a poll on the thank-you page
```

How the numbers are calculated:

- All submissions of the form are counted, including the one just submitted.
- "24 answers" below a question: so many submissions chose something for this question. The percentages refer to this number.
- For questions with several possible answers (**Checkboxes**, **Multiple select**, **Multiple Choice (typeahead)**), the percentages can add up to more than 100; the question then says so ("more than one choice possible").
- Answers to other questions (free text, email, date, uploads and so on) are never shown, as they can contain personal data.

## Example: poll about the institute day

Before the next institute day, the staff are to vote on its format and topics.

1. Create a new form page "Poll about the institute day".
2. Add these form fields:

   | Field type | Label | Choices | Required |
   | --- | --- | --- | --- |
   | Radio buttons | Which format do you prefer for the institute day? | In person, Hybrid, Online | ✓ |
   | Checkboxes | Which topics interest you? | Criminology, Criminal law, Public law, Research methods | |
   | Radio buttons | How often do you attend events of the institute? | Rarely, Several times a year, Monthly | |
   | Multi-line text | Suggestions | | |

   Enter the **Choices** one per line.

3. In the section **After submitting**, enter a **Thank you text** such as "Thank you for taking part! This is how people have voted so far:" and tick **Show poll results after submitting**.
4. Test (see below), delete the test submissions, publish and share the link.

The thank-you page then shows the results of the first three questions, as in the picture above. The "Suggestions" are only visible in the submissions and the export.

## Tips

- **Delete test submissions before the start.** Otherwise they count. See [Submissions](submissions.md#delete-submissions).
- **Radio buttons rather than a drop down for one answer.** A **Drop down** shows its first option preselected; whoever skips the question votes for it unnoticed.
- **Required questions** make sure all participants count for every question.
- **Do not rename options after the start.** Earlier submissions with the old name no longer count.
- **Voting more than once** is not prevented: whoever fills in the form again counts again. If only the staff are to vote, restrict the page to signed-in users, see [Testing, publishing, closing](publishing.md#test-a-form); a captcha (tab **Settings**) keeps automated submissions out.
- **Sharing the results:** only those who have voted see the results. For a report, export the submissions (Excel, CSV).
- Polls can have [several steps](structure.md#multi-step-forms), too.
