---
weight: -9
---

# Quickstart

Try a complete round trip in a new directory. Use a disposable token so you can check exactly what stays visible.

## Choose a runner and create a temporary key

Use a Bash shell. Both routes create a fresh directory and a disposable age identity. Use a fresh shell so you don't replace an identity you already rely on.

=== "uvx"

    ```bash
    uvx blackwork --help
    mkdir blackwork-demo && cd blackwork-demo
    umask 077
    BLACKWORK_AGE_KEY="$(uvx blackwork generate)"
    export BLACKWORK_AGE_KEY
    ```

=== "pip"

    Activate a Python 3.12–3.14 virtual environment first.

    ```bash
    pip install blackwork
    blackwork --help
    mkdir blackwork-demo && cd blackwork-demo
    umask 077
    BLACKWORK_AGE_KEY="$(blackwork generate)"
    export BLACKWORK_AGE_KEY
    ```

`blackwork` reads the **private age identity**, not a public recipient or a filename, from `BLACKWORK_AGE_KEY`. Keep this shell open for the whole example.

!!! warning "Temporary key"

    This example keeps the key only in your shell. For real data, store a recoverable copy in a secret manager outside the repository before encrypting anything. You need the same identity to decrypt later.

## Choose what to encrypt

Save this as `.secrets.yml` in `blackwork-demo`:

```yaml
--8<--
docs/secrets.example.yml
--8<--
```

Create a plaintext **red** file. Its name includes the original extension followed by `.red.yml`.

```bash
mkdir -p apps/cedar
printf '%s\n' '*.red.yml' 'apps/cedar/config.yaml' 'restored/' > .gitignore
cat > apps/cedar/config.yaml.red.yml <<'YAML'
region: west
credentials:
  token: demo-only
YAML
```

## Encrypt and check the result

=== "uvx"

    ```bash
    uvx blackwork encrypt --delete false
    cat apps/cedar/config.yaml.black.yml
    ```

=== "pip"

    ```bash
    blackwork encrypt --delete false
    cat apps/cedar/config.yaml.black.yml
    ```

Look for `west` and the `credentials` and `token` keys. The value `demo-only` should be replaced by ciphertext. `--delete false` keeps the input for comparison.

## Restore a working copy

=== "uvx"

    ```bash
    uvx blackwork decrypt --source apps --target restored --restore true
    cat restored/cedar/config.yaml
    ```

=== "pip"

    ```bash
    blackwork decrypt --source apps --target restored --restore true
    cat restored/cedar/config.yaml
    ```

The restored token should be `demo-only`. The target mirrors the tree **below** `apps`, and `--restore true` removes the extra suffix. Without it, the output would be `restored/cedar/config.yaml.red.yml`.

When finished with the demo, run `unset BLACKWORK_AGE_KEY`. Next, [choose which files to protect](secrets.md), check [when plaintext is deleted](encrypt.md) or review [overwrite rules](decrypt.md).
