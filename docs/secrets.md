# Configuration and CLI

Blackwork uses Corio’s settings and age encryption libraries. `blackwork.cli.Cli` loads the definitions, `blackwork.definition.Definition` pairs file globs with nodes, and `blackwork.encrypt.Encrypt` and `blackwork.decrypt.Decrypt` perform the file operations.

## Select files and values

Blackwork looks for `.secrets.yml` in the current directory and then its parents. Put it at the repository root. Here is the definition used in the [quickstart](quick.md):

```yaml
--8<--
docs/secrets.example.yml
--8<--
```

- `files` contains paths or globs relative to the directory containing `.secrets.yml`. Use the original names, without `.red.yml`. For example, `apps/*/config.yaml` matches one directory per app.
- `nodes` selects values by slash-separated paths within each file. `credentials/token` encrypts the token but leaves sibling values visible. A node with `glob: null` selects a scalar at the document root.
- If several definitions match one file, the **last definition replaces** the earlier ones. Their node lists do not merge.

!!! warning "An empty selection is not a catch-all"

    A configured file with missing or empty `nodes` has no selected values. A typo in a node path can also leave secrets readable. Inspect the black file before committing. An **unconfigured red file** is different: Blackwork logs a warning and encrypts all values, including a root scalar. Unconfigured raw files are ignored.

For partial encryption, use a node with a `glob` and a `pattern`. For example, `glob: connection` with `pattern: 'user=(.*);token=(.*)'` encrypts the two captured strings while leaving the labels readable. The pattern must match the whole string. Prefer encrypting the entire value unless you need to review the surrounding text.

## Encrypt

```bash
blackwork encrypt --delete false
blackwork encrypt
```

Run the first command to retain plaintext, or the second to remove it after encryption. The search is recursive but limited to the current directory tree. Running from `apps/cedar` still uses repository-relative globs without changing other apps.

| File | Role |
| --- | --- |
| `config.yaml` | Original format. Used only if configured and no red file exists. |
| `config.yaml.red.yml` | Editable plaintext YAML. Takes priority over the original. |
| `config.yaml.black.yml` | YAML with selected values encrypted. Written beside the input. |

Blackwork decrypts the newly encrypted data in memory and compares it with the input. If an existing black file already has the same data and encryption selection, it avoids rewriting it. Default deletion applies even in this unchanged case. When both red and original files exist, the original remains on disk.

## Decrypt

```bash
blackwork decrypt
blackwork decrypt --source ./encrypted --target ./restored
blackwork decrypt --restore true
```

Decryption needs the same `FMTR_AGE_KEY` but no definitions. Blackwork finds `*.black.yml` recursively and mirrors relative paths into the target. It leaves the black files in place.

| Option | Default | Effect |
| --- | --- | --- |
| `--source` | Current directory | Tree to search for black files. |
| `--target` | Current directory | Destination for plaintext. Use a private directory. |
| `--restore` | `false` | Set to `true` to write the original filename and format instead of red YAML. Formatting and comments may change. |
| `--force` | `false` | Set to `true` to overwrite even newer or identical targets. |
| `--preserve` | `false` | Set to `true` to copy the black file’s permissions and ownership. This may require privileges and can expose plaintext if the source is broadly readable. |

By default, Blackwork skips targets newer than their black files and avoids rewriting identical data. If a target has the same timestamp or is older and its contents differ, Blackwork replaces it. Use a separate target when comparing local edits.
