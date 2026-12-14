![blackwork](https://raw.githubusercontent.com/fmtr/blackwork/main/logo.svg)

# `⁂blackwork⁂`

`blackwork` encrypts selected values in configuration files so you can review the rest in Git. For example, keep a service URL readable while protecting its API token with age encryption.

## Try it with uvx

Run `blackwork` from PyPI without installing it into your project:

```bash
uvx blackwork --help
```

Use `uvx blackwork` in place of `blackwork` in any example. For a new project, [generate an age identity](https://fmtr.github.io/blackwork/generate/) with `uvx blackwork generate --output "$HOME/blackwork.key"`. Keep it outside Git.

## Install with pip

Use Python 3.12–3.14. During the alpha series, opt in to pre-releases:

```bash
pip install --pre blackwork
```

## First use

The [quickstart](https://fmtr.github.io/blackwork/quick/) walks through creating a temporary key, defining a secret in `.secrets.yml` and checking the result. If you already have definitions, set `BLACKWORK_AGE_KEY_FILE` to the identity file path or `BLACKWORK_AGE_KEY` to the identity itself, then run:

```bash
blackwork encrypt --delete false
blackwork decrypt --target ./restored
```

Review each `*.black.yml` before committing it. Unselected values remain readable. Keep plaintext inputs, restored files and private keys out of Git. Without `--delete false`, encryption removes the plaintext input, **including an original file used for first-time encryption**.

## Documentation

[`blackwork` documentation](https://fmtr.link/blackwork/doc)
