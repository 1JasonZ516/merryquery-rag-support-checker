# Synthetic Examples

These three cases are publication-safe derivatives of the frozen version 1.0 synthetic evaluation package:

- [`case-sufficient.json`](case-sufficient.json): direct, complete, mutually compatible evidence (`Sufficient / Consistent`);
- [`case-partial.json`](case-partial.json): related and compatible evidence that omits the rule after a time boundary (`Partial / Consistent`);
- [`case-conflicting.json`](case-conflicting.json): archived and current policies make incompatible claims (`Partial / Conflicting`).

Each file contains the synthetic query, ordered evidence, frozen expected labels, and the final checker output. Retrieval scores are deliberately marked as synthetic mock values. They demonstrate input provenance and ordering; they are not labels of evidence quality.

Equivalent strict checker inputs are in [`../prototype/data/`](../prototype/data/) and can be passed directly to the public standalone CLI.
