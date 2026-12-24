# Security

## Trust boundaries

- **Local route:** filesystem grants and checks limit what the tools do. They are not operating system confinement and do not protect against a malicious process running as the same user.
- **Guarded route:** OpenShell policy, a TLS broker and a pinned, forced-command SSH connection cover one route to a disposable target. This is not a managed cluster, a machine-wide egress filter or production isolation.
- **Trusted parts:** the operator, reviewed source, mounts and procfs are trusted. Agent access to a shell or the lab filesystem would break the assumptions of the design.

Read the [full scope and trust limits](BOUNDARY.md#scope-and-trust).

## Report a security concern

Use **Report a vulnerability** on this repository's Security tab if it is available, or a private channel you already have with the maintainers. Do not put security details in an issue or pull request. If you have no such channel, keep the details private until you have one.

Include the project revision, the route used, what you expected and what happened. Use a minimal synthetic reproduction. Leave out secrets, addresses, hardware identifiers, private inputs and raw logs.

Test only in disposable environments you are authorized to use.
