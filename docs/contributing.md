# Contributing

Only designated contributors can add content. Every change goes through a pull request and needs code-owner approval.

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
