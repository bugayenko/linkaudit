# linkaudit

Cron jobs leave symlinks behind: deploy scripts repoint `current`, backups get
rsynced to absolute paths, and stale links pile up. `linkaudit` walks a root
once and tells you which links are broken and which ones point outside the tree.

## What it does

- walks the tree without following links, so cycles are not a problem
- classifies each link as `ok`, `absolute`, or `broken` (broken wins)
- prints a plain text list by default, a JSON object with `--json`
- `--fail-on-broken` returns exit code 1 so a cron wrapper can alert
- `--skip-hidden` drops dot directories such as `.git` and `.cache`
- depth is recorded, which helps spot links nested deep in release folders

## Usage

```
git clone https://github.com/bugayenko/linkaudit
cd linkaudit
python -m linkaudit.cli /srv --json
```

Sample output:

```json
{
  "root": "/srv",
  "summary": {"ok": 4, "absolute": 2, "broken": 1},
  "links": [
    {"path": "/srv/current", "target": "/srv/releases/2024-05-01", "status": "absolute", "depth": 1}
  ]
}
```

## Caveats

- only symlinks are reported; regular files and directories are skipped
- `broken` is decided with `os.path.exists`, so a link into an unmounted
  volume shows up as broken until the volume is back
- directories that raise `OSError` are skipped silently
- JSON output is a single object, not newline-delimited records

## Tests

```
python -m unittest discover -s tests
```
