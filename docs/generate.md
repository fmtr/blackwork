---
weight: -8
---

# Generate an age identity

`blackwork` uses one private age X25519 identity for encryption and decryption. For an existing repository, use the original identity. A new key cannot decrypt existing files.

Choose **one** setting: `BLACKWORK_AGE_KEY_FILE` for a file path or `BLACKWORK_AGE_KEY` for the private key itself. `public`, `encrypt` and `decrypt` validate the identity before processing any files. Missing, conflicting or invalid settings produce a usage error (exit status 2). `generate` does not require an identity. Keep private keys out of Git and `.secrets.yml`.

## Save a key for repeated use

Choose a location outside the repository. Omit `uvx` if you installed `blackwork` with pip.

```bash
uvx blackwork generate --output "$HOME/blackwork.key"
export BLACKWORK_AGE_KEY_FILE="$HOME/blackwork.key"
```

`blackwork` uses `pyrage` to generate a fresh identity and writes a single private key line without printing it. On Unix the new file is created with owner-only permissions (`0600`, subject to umask). The command refuses to overwrite an existing file.

Back up the identity securely before encrypting real data. In a new shell, repeat only the `export` command. Use a file containing one private identity, not a public recipient. The [age CLI](https://github.com/FiloSottile/age) can use the generated file with `-i`, but black YAML files are not standalone age messages.

## Show the public key

With `BLACKWORK_AGE_KEY_FILE` or `BLACKWORK_AGE_KEY` set, run:

```bash
uvx blackwork public
```

This prints only the `age1…` recipient for your existing identity. You can share it with anyone who needs to encrypt a message for you using `age`. Keep the private identity secret. `blackwork encrypt` still needs the private identity to verify its output.

## Use a disposable key

Without `--output`, the command writes the private identity to standard output. In a fresh shell, capture it directly as in the [quickstart](quick.md):

```bash
BLACKWORK_AGE_KEY="$(uvx blackwork generate)"
export BLACKWORK_AGE_KEY
```

Keep shell tracing off. Run `unset BLACKWORK_AGE_KEY` when finished. Without a backup, losing this identity makes its encrypted data unrecoverable.
