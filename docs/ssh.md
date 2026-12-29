---
weight: -3
---

# Restore SSH keys

OpenSSH can reject a private key that other users can read. To deploy a key pair, set the required permissions and ownership on the black files, then use `--restore true` for the filenames and `--preserve true` for the filesystem metadata.

## Select the private key body

For text keys, use these definitions in [`.secrets.yml`](secrets.md) before [encrypting](encrypt.md):

```yaml
--8<--
docs/ssh.example.yml
--8<--
```

A text key is one string. `glob: null` selects that root value. The [partial encryption pattern](patterns.md) leaves the header and footer readable:

- `(?:[^-]+)` matches a format label such as `OPENSSH` without capturing it.
- `\n` matches a line break. `([\s\S]*)` captures the entire multiline body as one secret.
- The public-key rule uses the YAML boolean `false`, not the string `'false'`. It leaves the **entire public key and comment** readable. Never use this rule for a private key.

## Stage the black files

Place the two black files under `encrypted/.ssh/`. Set their owner and group to the account that will use the keys. Git alone won't preserve those IDs or the distinction between `0600` and `0644`.

```bash
chmod 0600 encrypted/.ssh/id_ed25519.black.yml
chmod 0644 encrypted/.ssh/id_ed25519.pub.black.yml
ls -l encrypted/.ssh/
```

!!! warning "Check the source permissions first"

    `--preserve true` copies the black file’s **current** mode, owner and group, not metadata saved from the original plaintext. A world-readable black file produces world-readable plaintext even with a restrictive umask. Timestamps and ACLs aren't copied.

## Restore into a private directory

[Load the identity](generate.md) with `BLACKWORK_AGE_KEY_FILE` or `BLACKWORK_AGE_KEY`, then run:

```bash
umask 077
uvx blackwork decrypt --source encrypted --target restored --restore true --preserve true
ls -l restored/.ssh/
```

Expect `id_ed25519` with mode `0600` and `id_ed25519.pub` with mode `0644`. A deployment service running as root can assign the files to the staged owner instead of leaving them owned by root. Changing ownership requires sufficient privileges.

`blackwork` reapplies metadata to identical targets but skips newer targets entirely. See [decryption and overwrite rules](decrypt.md#protect-local-edits) before using `--force true`.
