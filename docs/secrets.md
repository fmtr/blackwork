---
weight: -7
---

# Configure .secrets.yml

`blackwork` looks for `.secrets.yml` in the current directory and then its parents. Put it at the repository root so every subdirectory can use the same rules.

```yaml
--8<--
docs/secrets.example.yml
--8<--
```

## Select files

`files` contains original filenames or globs relative to the directory containing `.secrets.yml`. Don't include `.red.yml`. The [quickstart](quick.md) rule above selects `apps/cedar/config.yaml.red.yml`, or `apps/cedar/config.yaml` when there is no red file.

Use `apps/*/config.yaml` for one directory per app or `**/config.yaml` for any depth. If several definitions match one file, the **last definition wins**. Their node lists do not merge.

## Select values

`nodes` selects values by slash-separated paths inside a file. `credentials/token` encrypts the token but leaves sibling values visible. Use `glob: null` for a single value at the document root, such as an [SSH key](ssh.md). For strings that mix public and secret text, use [partial encryption](patterns.md).

!!! warning "An empty selection is not a catch-all"

    A configured mapping with missing or empty `nodes` has no selected values. A typo in a node path can also leave secrets readable. An **unconfigured red file** is different: `blackwork` warns and encrypts all values, including a root scalar. It ignores unconfigured raw files.

[Encrypt with these rules](encrypt.md) and inspect the result before committing it.
