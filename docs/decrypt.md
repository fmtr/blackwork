---
weight: -5
---

# Decrypt files

[Load the same identity](generate.md) used for encryption via `BLACKWORK_AGE_KEY_FILE` or `BLACKWORK_AGE_KEY`. You don't need `.secrets.yml`. Omit `uvx` if you installed `blackwork` with pip.

## Create an editable copy

```bash
uvx blackwork decrypt --source ./encrypted --target ./restored
```

`blackwork` recursively mirrors the tree below `--source`. For example, `encrypted/app/config.yaml.black.yml` becomes `restored/app/config.yaml.red.yml`. The black file stays in place. Both directories default to the current directory.

## Restore the original format

```bash
uvx blackwork decrypt --source ./encrypted --target ./restored --restore true
```

This writes `restored/app/config.yaml` instead. `blackwork` reconstructs the format from the filename, so comments and formatting may change.

| Option | Default | Effect when enabled |
| --- | --- | --- |
| `--restore` | `false` | Write the original filename and format instead of red YAML. |
| `--preserve` | `false` | Copy permission bits, owner and group from each black file. See [SSH keys](ssh.md). |
| `--force` | `false` | Overwrite even newer or identical targets. |

## Protect local edits

By default, `blackwork` skips targets newer than their black files and avoids rewriting identical data. If a target has the same timestamp or is older and its contents differ, `blackwork` replaces it. Use a separate private target directory to compare local edits before [encrypting again](encrypt.md).
