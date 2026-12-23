# Contributing

Keep changes small and use synthetic data only.

## Report a problem or propose an experiment

Use the matching issue form:

- [Reproducible failure](.github/ISSUE_TEMPLATE/reproducible-failure.yml)
- [Bounded workload experiment](.github/ISSUE_TEMPLATE/workload-experiment.yml)

Do not include logs, secrets, addresses, hardware identifiers or private inputs. For security concerns, follow [SECURITY.md](SECURITY.md) instead.

## Check a change offline

1. Review the [offline check requirements](NATIVE.md#1-run-the-offline-checks).
2. Run the checks from that section in an isolated, disposable, non-root Linux environment.
3. Report what passed, failed or was skipped.

Passing these checks does not prove a speedup or live OpenShell enforcement. Changes to the guarded route also need the [boundary test](BOUNDARY.md#operator-steps).
