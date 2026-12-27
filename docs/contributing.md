# Contributing

Only designated contributors can add content. Every change goes through a pull request and needs code-owner approval.

There are three ways to add content. All three produce the same [standard format](standards.md).

| You have | Use |
|---|---|
| One item, no Git tools | [Upload form](#upload-form) |
| One item, Git and Python set up | [Scaffold command](#add-content) |
| Many rules exported from a SIEM | [Import an export](#import-a-siem-export) |

## Upload form

1. On GitHub, open **Issues → New issue** and pick the form for your content type, for example **New detection**.
2. Fill in every field. Dropdowns only offer allowed values.
3. Submit. Within a minute or two a bot comments with a link to a pull request containing your file.
4. If something is wrong, the comment lists what to fix. Edit the issue; the bot runs again and updates the same pull request.
5. A code owner reviews and merges. The issue closes automatically.

**A value isn't in the list?** For SIEM, sector, source type, category and platforms, pick **other** and type the new value in the box below it, for example `Retail` or `QRadar`. The pull request then also adds it to the allowed values, and a new SIEM gets its own folder. A maintainer approves new values as part of the review. Tactics, severity and status are fixed lists.

Dashboards, parsers and lookups need a file attached, so they use the scaffold command or GitHub's **Add file → Upload files** instead.

## Import a SIEM export

To bring in many rules at once, export them from the SIEM and convert them:

```bash
python scripts/import_export.py splunk savedsearches.conf                # preview
python scripts/import_export.py splunk savedsearches.conf --write        # create files
python scripts/import_export.py sentinel exports/ --owner "SOC Detection Team" --fmo all --write
python scripts/import_export.py crowdstrike rules.yaml --write
```

| SIEM | Export to give it |
|---|---|
| Splunk | `savedsearches.conf`, including Enterprise Security correlation searches |
| Sentinel | Analytics rule YAML or ARM template JSON, a file or a folder of them |
| CrowdStrike | LogScale / Next-Gen SIEM rule YAML or JSON with a name and query |

The importer takes the title, description, query, severity, MITRE tactics and techniques, and enabled state. Everything else is left as a `TODO` blank. Existing files are skipped, never overwritten. Sample exports are in `examples/imports/`.

After importing, run `python scripts/check_frontmatter.py --report`, fill in the blanks, and open one pull request per batch.

## Add content

1. Create a branch.
2. Create the file with the scaffold command. It picks the folder from the type and platform, names the file after the title and fills in today's date:

    ```bash
    python scripts/new_item.py detection "Brute force login attempts" --platform splunk
    python scripts/new_item.py detection "Modbus write from unapproved host" --platform splunk --category ot
    python scripts/new_item.py hunting "Encoded PowerShell command line" --platform defender
    python scripts/new_item.py sop "Account compromise response"
    python scripts/new_item.py dashboard "Failed logins overview" --platform crowdstrike --file export.yaml
    ```

3. Replace every `TODO` and fill in each field and section. See the [upload standard](standards.md).
4. Check your files, then push and open a pull request:

    ```bash
    python scripts/check_frontmatter.py --changed origin/main
    ```

You can also copy a file from `templates/` by hand. Put it in the folder for its platform and type.

## Dashboards, parsers and lookups

These files can't hold front matter, so their metadata goes in a sidecar file next to them, with the same name and `.meta.yml` on the end:

```
CrowdstrikeNGSIEM/Dashboards-Only/Failed logins overview.yaml
CrowdstrikeNGSIEM/Dashboards-Only/Failed logins overview.meta.yml
```

The scaffold command creates both.

## How files are indexed

`schema/sources.yml` maps folders to a platform and type. For example, everything under `CrowdstrikeNGSIEM/Parsers/` is a CrowdStrike parser. Each file is one item. The check warns about files in a platform folder that no rule covers; ask a maintainer to add a rule for a new folder.

## Fixing older content

Run this to list every file that doesn't meet the standard yet, and what each one lacks:

```bash
python scripts/check_frontmatter.py --report
```

In the explorer, use the **Standard** filter to find them. When you edit an older file, the pull request check holds it to the standard, so fix what it lists.

## Bulk migration (maintainers)

To bring a whole folder of older files closer to the standard in one go, run the migration script. It adds the missing front matter keys as empty values with a `# TODO` comment listing the allowed choices, adds missing sections with `TODO`, and creates sidecars for dashboards, parsers and lookups. It never changes existing values, and a second run does nothing.

```bash
python scripts/migrate_legacy.py --path Splunk/            # preview
python scripts/migrate_legacy.py --path Splunk/ --write    # apply
```

Open one pull request per folder, so each team reviews its own files. The files still show as "not standard" until someone fills in the blanks.

## Sample data only

The demo repo is public. Use placeholder index names like `demo_auth` and documentation IP ranges (192.0.2.0/24, 198.51.100.0/24). No real hostnames, IPs or credentials.
