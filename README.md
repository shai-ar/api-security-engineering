# API Security Engineering

Part of the [Engineering Portfolio](https://github.com/shai-ar/engineering-portfolio). Explore the [engineering lessons](https://github.com/shai-ar/engineering-portfolio/tree/main/lessons) and [related learning material](https://github.com/shai-ar/engineering-portfolio/blob/main/docs/security-cases.md). This repository retains its specialist reference implementation and tests; the portfolio provides the shared learning path.

Reference implementation for tenant-scoped object authorization and single-process rate limiting. Identity is trusted upstream. Run `python -m unittest discover -v` with Python 3.11+. CI runs Bandit. Alternatives: OAuth/OIDC gateway, centralized ABAC, Redis atomic quotas. No HTTP service, distributed quota or DAST claimed.

## Rights and responsible contributions

[Rights notice](NOTICE.md) · [Security policy](SECURITY.md) · [Contribution policy](CONTRIBUTING.md).
