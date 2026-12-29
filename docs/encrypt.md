---
weight: -6
---

# Encrypt files

With [an identity](generate.md) set via `BLACKWORK_AGE_KEY_FILE` or `BLACKWORK_AGE_KEY`, run this from the directory you want to process. Omit `uvx` if you installed `blackwork` with pip.

```bash
uvx blackwork encrypt --delete false
```

`blackwork` searches recursively below the current directory. Running from `apps/cedar` still uses [repository-relative definitions](secrets.md) without changing other apps.

## Which file does `blackwork` read?

| File | Role |
| --- | --- |
| `config.yaml` | Original format. Used only if configured and no red file exists. |
| `config.yaml.red.yml` | Editable plaintext YAML. Takes priority over the original. |
| `config.yaml.black.yml` | YAML with selected values encrypted. Written beside the input. |

Inspect the black file. Check that the secret values are gone, not just that the output exists. Only commit the black file and the definitions, never the plaintext or private age identity.

## Remove the plaintext input

```bash
uvx blackwork encrypt
```

!!! warning "Deletion is the default"

    `blackwork` removes the input after writing or verifying the black file. This includes an original file used for first-time encryption. When both red and original files exist, only the red file is processed and the original remains on disk.

`blackwork` decrypts the new data in memory and compares it with the input. If an existing black file already has the same data and encryption selection, `blackwork` skips rewriting it. Default deletion still applies.

[Decrypt a working copy](decrypt.md) to edit the values again.
