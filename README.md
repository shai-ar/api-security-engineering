# API Security Engineering

Reference implementation for tenant-scoped object authorization and single-process rate limiting. Identity is trusted upstream. Run `python -m unittest discover -v` with Python 3.11+. CI runs Bandit. Alternatives: OAuth/OIDC gateway, centralized ABAC, Redis atomic quotas. No HTTP service, distributed quota or DAST claimed.

## Rights and responsible contributions

[Rights notice](NOTICE.md) · [Security policy](SECURITY.md) · [Contribution policy](CONTRIBUTING.md).
