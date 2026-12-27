# Contributing

Only designated contributors can add content. Every change goes through a pull request and needs code-owner approval.

## Add content

1. Create a branch.
2. Put your file in the folder for its platform and type, the same as today. For example, a Splunk use case goes in `Splunk/Usecases/`.
3. For a Markdown use case, start from `templates/usecase.md`: a `# Title`, then the query in a code block marked `spl`, `kql` or `cql`.
4. Add front matter if you can. It's optional, but without it the item only shows under the platform and type filters and gets a "needs metadata" label.
5. Run the checks, then push and open a pull request:

```bash
python scripts/check_frontmatter.py
python scripts/build_data.py
mkdocs build --strict
```

## How files are indexed

`schema/sources.yml` maps folders to a platform and type. For example, everything under `CrowdstrikeNGSIEM/Parsers/` is a CrowdStrike parser. Each file is one item.

- **Markdown files**: the title comes from the first `#` heading, or the file name. Code blocks marked `spl`, `kql` or `cql` become query tabs with a Copy button. An unmarked code block counts as the folder's platform.
- **Query files** (`.spl`, `.kql`, `.cql`, `.txt`) in detection or hunting folders: the whole file is the query.
- **Other files** (dashboards, parsers, lookups, configs): shown as a preview with a download link.

The check script warns about files under a platform folder that no rule covers. Ask a maintainer to add a rule for a new folder.

## Link related content

List other files by path in `related`, for example the same detection for another SIEM, or its SOP. Links show on both items.

```yaml
related:
  - Sentinel/AnalyticalRules/Brute force login attempts.md
  - SOPs/Account compromise response.md
```

## Sample data only

The demo repo is public. Use placeholder index names like `demo_auth` and documentation IP ranges (192.0.2.0/24, 198.51.100.0/24). No real hostnames, IPs or credentials.
