# How to challenge a result

Open an issue with the disputed sentence or input, a public primary URL, publication date, units, measurement boundary, and the conclusion that would change. Include a reproducible calculation when possible. Please keep personal correspondence, customer logs, restricted material and copied comment threads out of public submissions.

1. Distinguish measured, reported, proposed and assumed quantities. Add a fresh dated evidence ID for a changed claim. Keep the previous one. For UK updates append the same project ID with the source and precise milestone. Distinguish the event date from the publication date and add a dated capture note for undated pages.
2. Record the review date, old and new values, effect on the conclusion and unresolved questions in [the review log](releases/README.md). Keep the original forecasts intact. Resolve them with a dated entry and a public source. Score forecasts of public evidence by the stated deadline. Lack of disclosure leaves the underlying engineering question open.
3. Give the next snapshot a new version and set its observation date. Update the inputs, methodology, tests and current README together. Run `python3 -m model --write`, `python3 -m model --check` and `python3 -m unittest discover -s tests -v`. Review the numerical diff. Avoid overwriting released snapshots.
4. Publish an immutable-by-convention version tag and release for each edition. Link each article to its tag. Issue corrections under a new version and link back to the affected result. Use the original tag to reproduce an older edition with its own code.

No evidence of a change is a legitimate quarterly finding. A calendar date alone is insufficient reason for a new article.
