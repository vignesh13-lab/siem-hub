# Maintainers

## One-time setup for the upload form

1. **Create the labels.** Go to **Actions → setup-labels → Run workflow**. The forms apply these labels, and GitHub ignores labels that don't exist yet.
2. **Let Actions open pull requests.** Go to **Settings → Actions → General → Workflow permissions**, select **Read and write permissions**, and tick **Allow GitHub Actions to create and approve pull requests**.
3. **Optional: add a bot token** so pull requests from the form start CI checks on their own. Without it, GitHub's built-in token opens the pull request, and GitHub doesn't run workflows for those; close and reopen the pull request to start the checks.
    - Create a GitHub App or a fine-grained token for this repo with **Contents**, **Pull requests** and **Issues** set to read and write.
    - Save it as the repository secret `CONTENT_BOT_TOKEN` (**Settings → Secrets and variables → Actions**).

Only issues from people with access to the repo (owner, members, collaborators) are turned into pull requests.

## Reviewing new values from the form

When a contributor picks **other** and types a value, their pull request also changes `schema/vocabulary.yml` (and `schema/sources.yml` for a new SIEM), and regenerates the forms. The pull request description lists the new values. Before approving, check:

- It isn't a duplicate under another name, such as `Finance` when `banking` exists. If it is, ask them to pick the existing value and edit the issue.
- The key and label are spelled the way you want them to stay. Renaming later means editing every file that uses it.
- For a new SIEM, the folder name and query language are right. Add folders for other content types (dashboards, hunting) in `schema/sources.yml` if needed.

## Changing the allowed values

1. Edit `schema/vocabulary.yml`: platforms, sectors, source types, categories, or the upload standard.
2. Regenerate the upload forms so their dropdowns match:

    ```bash
    python scripts/build_issue_forms.py
    ```

3. Commit both. CI fails if the forms and the vocabulary disagree.

If you add a content type with a form, run **setup-labels** again.

## Adding a folder

Add a rule to `schema/sources.yml` so files there are indexed with the right platform and type. The check script warns about files that no rule covers.

## Bulk work

| Task | Command |
|---|---|
| List files not at the standard | `python scripts/check_frontmatter.py --report` |
| Add blanks for missing fields to older files | `python scripts/migrate_legacy.py --path Splunk/ --write` |
| Convert SIEM exports | `python scripts/import_export.py splunk savedsearches.conf --write` |
