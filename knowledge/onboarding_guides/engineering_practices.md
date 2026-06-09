# Engineering Practices

## Code Review Process

All code changes require at minimum one peer review before merging.
Open a Merge Request (MR) in GitLab, assign at least one reviewer, and
address all comments before merging.

## Branching Strategy

We follow Git Flow:
- `main` — production-ready code, protected
- `develop` — integration branch
- `feature/<ticket-id>-short-description` — feature branches
- `hotfix/<ticket-id>-description` — urgent fixes

## CI/CD

GitLab CI/CD pipelines run automatically on every MR. A pipeline must pass
before merging. Pipelines include: lint, unit tests, integration tests, and
security scanning.

## Deployment

Releases are deployed to staging every Tuesday and production every Thursday.
Deployments are performed via the GitLab pipeline using the `release` job.
Notify the team in the `#deployments` Slack channel before any production push.

## Coding Standards

- Python: Follow PEP 8; use `black` for formatting and `ruff` for linting
- JavaScript/TypeScript: ESLint + Prettier enforced via pre-commit hooks
- All new code must have unit test coverage > 80%
