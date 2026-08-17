# Public-release checklist

## Scope and legal review

- [ ] Confirm that each source file was authored by the team or is included under a compatible third-party license.
- [ ] Remove upstream detector source code unless its license, notices, and redistribution requirements are deliberately preserved.
- [ ] Remove proprietary inspection images, labels, model checkpoints, task documents, patent drafts, and internal experiment logs.
- [ ] Choose and add a project license only after confirming ownership. Do not copy a license from a dependency by default.
- [ ] Ensure that the project description does not disclose unpublished patent claims beyond the intended public scope.

## Technical readiness

- [ ] Replace all absolute paths with CLI arguments or configuration files.
- [ ] Test `pip install -e .` in a clean virtual environment.
- [ ] Run `pytest` and `psbench list-scenes`.
- [ ] Include a public toy image or a documented public dataset acquisition path.
- [ ] Validate that every evaluation image resolves to its label and that the detector logs expected instance counts.
- [ ] Publish only reproducible results: config, seed, model/checkpoint identity, metric, image size, thresholds, and environment.

## GitHub setup

- [ ] Create a repository with the description: `Controllable distribution-shift benchmarking for power-inspection vision models.`
- [ ] Add topics: `robustness`, `domain-shift`, `computer-vision`, `power-systems`, `benchmark`, `object-detection`.
- [ ] Enable Issues and a basic CI workflow after adding tests.
- [ ] Add a citation file once a paper, report, or citable release is available.
