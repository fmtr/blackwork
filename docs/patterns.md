---
weight: -4
---

# Partial encryption

Use a pattern when one string contains both public text and secrets. For example, you can keep the labels in a connection string or the header and footer of an SSH private key readable. If you don't need those details in Git, omit `pattern` to encrypt the entire selected value.

## Choose what stays visible

Save this as `.secrets.yml` in a **new demo directory** with the temporary identity from the [quickstart](quick.md). Use only disposable data here.

```yaml
--8<--
docs/patterns.example.yml
--8<--
```

`files` selects the input, `glob` selects a value inside it, and `pattern` selects **which parts of that string to encrypt**. `blackwork` uses the first matching node, so put specific paths before a wildcard. If multiple file definitions match, the last definition wins.

## Encrypt two parts of a string

```bash
printf '%s\n' 'service:' '  connection: "user=demo;token=demo-only"' > app.yaml.red.yml
uvx blackwork encrypt --delete false
cat app.yaml.black.yml
uvx blackwork decrypt --restore true --target restored
cat restored/app.yaml
```

With a pip installation, omit `uvx`. In the black file, expect `user=` and `;token=` separated and followed by ciphertext. The restored value should be `user=demo;token=demo-only`.

- Each `([^;]+)` captures one or more characters up to a semicolon. Both captures are encrypted separately. To keep the username visible, use `user=[^;]+;token=([^;]+)` instead.
- Use Python regular expressions. `blackwork` adds `^` and `$`, so describe the whole string, not just the secret. Use single-quoted YAML strings so backslashes reach the regex engine unchanged.
- Use `(?:...)` to group alternatives without encrypting them. Keep secret captures separate and non-overlapping. Text outside captures remains **public**.

!!! warning "A missed path and a missed pattern behave differently"

    If the selected string doesn't match the pattern or no capture changes it, encryption raises an error for that file. If the **node path** doesn't match, the pattern never runs and the value can remain readable. Check the black file with disposable data before using real secrets. Patterns apply to strings; selected non-string scalars are encrypted whole.

[Decryption](decrypt.md) recognizes encrypted portions without the original patterns. For a multiline capture, see [SSH keys](ssh.md).