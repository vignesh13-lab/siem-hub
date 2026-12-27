# Set up SIEM Hub in the company GitHub

A step-by-step guide to set up the same explorer, checks, upload form and importers in a company GitHub organisation. Follow the parts in order. Tick each box as you go.

Throughout, replace:

| Placeholder | Meaning | Example |
|---|---|---|
| `<org>` | The organisation name | `my-company` |
| `<repo>` | The repository that holds the SIEM content | `siem-content` |
| `<branch>` | The repository's default branch | `master` or `main` |

!!! warning "Copy the tooling, not the demo content"
    The demo's `Splunk/`, `Sentinel/`, `SOPs/` and other content folders contain sample files only. Don't copy them. Your organisation's own content stays where it is.

## Part 0: Before you start

- [ ] **Decide the repository.** Either add SIEM Hub to the existing content repository (recommended: contributors keep working the same way), or create a new one. Get agreement from the repository's owners, because this adds required checks and a pull request flow.
- [ ] **Check your access.** You need write access to the repository. Parts A and C need a repository admin or organisation owner; find out who that is.
- [ ] **Use your company GitHub account.** If the organisation uses SSO, authorise your token for it: **GitHub → Settings → Developer settings → Personal access tokens → Configure SSO → Authorize**.
- [ ] **Have the tools ready** in WSL: Git, Python 3.12+, and the demo repository cloned at `~/siem-hub`.
- [ ] **Check company policy** on bringing in code written outside the organisation.

## Part A: Organisation settings (organisation owner)

- [ ] **Pages allowed.** **Organisation → Settings → Pages**: allow Pages, with private visibility if available. Private Pages needs GitHub Enterprise Cloud; repositories marked *Internal* mean you have it.
- [ ] **Actions allowed.** **Organisation → Settings → Actions → General**. If the organisation uses an allow-list, add:
    - `actions/checkout@*`
    - `actions/setup-python@*`
    - `actions/setup-node@*`
    - `actions/upload-pages-artifact@*`
    - `actions/deploy-pages@*`
- [ ] **Runners.** If GitHub-hosted runners are blocked, a self-hosted runner needs Python 3.12, Node 22, and access to PyPI and npm (or internal mirrors). In that case change `runs-on: ubuntu-latest` in every workflow to your runner's label.
- [ ] **Teams.** **Organisation → Teams → New team**:
    - `siem-maintainers`: approve changes, own the tooling and the allowed values.
    - `siem-contributors`: add content.

## Part B: Bring the tooling into the repository

### B1. Clone and branch

```bash
cd ~
git clone https://github.com/<org>/<repo>.git
cd <repo>
git switch -c add-siem-hub
```

### B2. Check what already exists

Look before copying, so nothing of theirs is overwritten:

```bash
ls -a
ls .github .github/workflows 2>/dev/null
ls docs requirements.txt mkdocs.yml 2>/dev/null
```

If any of these already exist, merge them by hand in B3 instead of copying over them.

### B3. Copy the tooling

```bash
SRC=~/siem-hub
cp -r "$SRC/schema" "$SRC/scripts" "$SRC/templates" "$SRC/examples" "$SRC/docs" .
mkdir -p explorer .github
rsync -a --exclude node_modules --exclude dist --exclude public/data --exclude public/files \
  "$SRC/explorer/" explorer/
cp -r "$SRC/.github/workflows" "$SRC/.github/ISSUE_TEMPLATE" .github/
cp "$SRC/.github/pull_request_template.md" "$SRC/.github/CODEOWNERS" .github/
cp "$SRC/mkdocs.yml" "$SRC/requirements.txt" .
cat "$SRC/.gitignore" >> .gitignore
```

- [ ] Done. `git status` shows only tooling files, no demo content folders.

### B4. Point the settings at your repository

Run these, replacing the placeholders:

```bash
ORG=<org>; REPO=<repo>; BRANCH=<branch>

sed -i "s#^repo_url: .*#repo_url: https://github.com/$ORG/$REPO#; s#^default_branch: .*#default_branch: $BRANCH#" schema/vocabulary.yml
sed -i "s#^repo_url: .*#repo_url: https://github.com/$ORG/$REPO#; s#^edit_uri: .*#edit_uri: edit/$BRANCH/docs/#" mkdocs.yml
sed -i "s#branches: \[main\]#branches: [$BRANCH]#; s#refs/heads/main#refs/heads/$BRANCH#" .github/workflows/docs.yml
sed -i "s#origin/main#origin/$BRANCH#g" .github/pull_request_template.md scripts/new_item.py scripts/check_frontmatter.py docs/contributing.md
```

Check the result:

```bash
grep -rn "vignesh13" schema mkdocs.yml .github     # should print nothing except CODEOWNERS (fixed in B5)
grep -n "branches:\|refs/heads" .github/workflows/docs.yml   # should show your branch
```

- [ ] Nothing still points at the demo repository, and the workflow uses your branch.

### B5. Set the code owners

Replace `.github/CODEOWNERS` with team handles:

```
# Every change needs approval from a maintainer.
*              @<org>/siem-maintainers
/schema/       @<org>/siem-maintainers
/scripts/      @<org>/siem-maintainers
/explorer/     @<org>/siem-maintainers
/.github/      @<org>/siem-maintainers
/mkdocs.yml    @<org>/siem-maintainers
```

To let content teams approve their own folders, add lines such as `/Splunk/  @<org>/splunk-team`. Later lines win.

### B6. Set up Python

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### B7. Map every content folder

The folder rules in `schema/sources.yml` came from the demo. Match them to the real folders.

1. List the folders:

    ```bash
    find . -type d -not -path "./.git*" -not -path "./.venv*" -not -path "./explorer*" | sort
    ```

2. Run the check. It warns about every file no rule covers:

    ```bash
    python scripts/check_frontmatter.py
    ```

3. For each warned folder, add a rule to `schema/sources.yml`, specific folders first:

    ```yaml
    - { path: "Splunk/Usecases/**",   platform: splunk, type: detection }
    - { path: "Splunk/Dashboards/**", platform: splunk, type: dashboard }
    ```

4. Repeat until there are no warnings, or only files you don't want indexed.

- [ ] Every content folder is mapped.

### B8. Set the allowed values

Edit `schema/vocabulary.yml` with the team's agreed lists: platforms, sectors (`fmo`), source types, categories, and the upload standard. Then regenerate the upload forms:

```bash
python scripts/build_issue_forms.py
```

- [ ] Lists agreed and forms regenerated.

### B9. Run every check

```bash
python scripts/check_frontmatter.py            # must pass (warnings are fine)
python scripts/build_issue_forms.py --check    # must say up to date
python scripts/build_data.py                   # builds the explorer data
mkdocs build --strict --site-dir /tmp/site     # docs build
python scripts/check_frontmatter.py --report   # what doesn't meet the standard yet (expected: a lot)
```

If `check_frontmatter.py` fails, existing files probably already have front matter with values outside the lists, such as `severity: High`. Either fix those files, or add the values to the vocabulary.

- [ ] The check passes.

### B10. Preview the site (optional)

Needs Node 22 in WSL:

```bash
cd explorer && npm ci && npm run dev
```

Open the address it prints. Press Ctrl+C to stop.

### B11. Commit, push and open the pull request

```bash
cd ~/<repo>
git add schema scripts templates examples docs explorer .github mkdocs.yml requirements.txt .gitignore
git status          # review: tooling only, no .venv, no node_modules
git commit -m "Add SIEM Hub: explorer, content checks, upload form and importers"
git push -u origin add-siem-hub
```

Open the pull request on GitHub. Its `build` check runs the content check, the forms check, and both site builds.

- [ ] Pull request open and the `build` check is green.

## Part C: Repository settings (repository admin)

Do these before or right after merging.

- [ ] **Pages.** **Settings → Pages → Build and deployment → Source: GitHub Actions**. Set visibility to **Private** if offered.
- [ ] **Workflow permissions.** **Settings → Actions → General → Workflow permissions**: **Read and write permissions**, and tick **Allow GitHub Actions to create and approve pull requests**.
- [ ] **Team access.** **Settings → Collaborators and teams**: `siem-maintainers` as **Maintain** (or Admin), `siem-contributors` as **Write**.
- [ ] **Branch protection.** **Settings → Rules → Rulesets → New branch ruleset**:
    - Target: the default branch
    - **Require a pull request before merging**: 1 approval, **Require review from Code Owners**, dismiss stale approvals
    - **Require status checks to pass**: add `build`
    - **Block force pushes** and **Restrict deletions**
    - **Bypass list: empty**, so no one can merge with a failing check
- [ ] **Labels for the upload form.** After merging: **Actions → setup-labels → Run workflow**.
- [ ] **Optional bot token.** So pull requests from the upload form start CI on their own: create a GitHub App (or ask your admin) with **Contents**, **Pull requests** and **Issues** read and write on this repository, and save its token as the secret `CONTENT_BOT_TOKEN` under **Settings → Secrets and variables → Actions**. Without it, close and reopen each form pull request to start its checks.

## Part D: Merge and check it works

- [ ] **Merge** the pull request.
- [ ] **Deploy ran.** **Actions → docs**: the run on the default branch is green, including `deploy`.
- [ ] **Site loads.** **Settings → Pages** shows the address. Open it: the explorer lists your content, and `/docs/` shows the guides.
- [ ] **Search works.** Search for a known detection and open it.
- [ ] **Upload form works.** **Issues → New issue → New detection**, fill it in, submit. A pull request link appears on the issue within a few minutes. Close it without merging if it was a test.
- [ ] **The pull request check blocks bad content.** On a test branch, add a file with `severity: urgent` and open a pull request. The `build` check fails and names the problem.

## Part E: Bring existing content up to the standard

Work one folder per pull request, so each team reviews its own files.

```bash
git switch -c standardise-splunk-usecases
python scripts/migrate_legacy.py --path Splunk/Usecases/            # preview
python scripts/migrate_legacy.py --path Splunk/Usecases/ --write    # adds blanks to fill in
python scripts/check_frontmatter.py --report                        # what each file still needs
```

Fill in the blanks, commit, push and open the pull request. Track overall progress with the **Standard** filter in the explorer.

For rules that only exist inside a SIEM, export them and use the importer. See [Contributing](contributing.md#import-a-siem-export).

## Part F: Tell people and tidy up

- [ ] Share the site address and the [Contributing](contributing.md) page with the team.
- [ ] Add a line to the repository README linking to the site.
- [ ] Archive the demo repository (**Settings → Archive this repository**) so there's one source of truth.

## Troubleshooting

| Problem | Likely cause and fix |
|---|---|
| Push fails with "Invalid username or token" | The token is expired, or not SSO-authorised. Create a new one and authorise it for the organisation. |
| Workflow doesn't start | Actions are disabled, or an allow-listed action is missing (Part A). |
| `deploy` fails with a Pages error | Pages source isn't set to GitHub Actions (Part C), or Pages isn't allowed in the organisation. |
| Site shows the demo's GitHub links | `repo_url` wasn't changed in `schema/vocabulary.yml` (B4). |
| The check fails on files nobody changed | The full check runs on every push. Existing front matter has values outside the lists (B9). |
| Upload form issue gets no pull request | Labels are missing (run **setup-labels**), workflow permissions aren't read and write, or the author isn't an organisation member. |
| Form pull request has no checks | It was opened with the built-in token. Close and reopen it, or add `CONTENT_BOT_TOKEN`. |
| "Issue forms are out of date" | Someone edited `schema/vocabulary.yml` without running `python scripts/build_issue_forms.py`. |
