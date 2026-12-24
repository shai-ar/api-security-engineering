# API Security Engineering

Reference implementation for tenant-scoped object authorization and single-process rate limiting. Identity is trusted upstream. Run `python -m unittest discover -v` with Python 3.11+. CI runs Bandit. Alternatives: OAuth/OIDC gateway, centralized ABAC, Redis atomic quotas. The synthetic loopback HTTP boundary below is not production authentication, distributed quota or DAST.
Part of the [Engineering Portfolio](https://github.com/shai-ar/engineering-portfolio). Explore the [engineering lessons](https://github.com/shai-ar/engineering-portfolio/tree/main/lessons) and [related learning material](https://github.com/shai-ar/engineering-portfolio/blob/main/docs/security-cases.md). This repository retains its specialist reference implementation and tests; the portfolio provides the shared learning path.

Reference implementation for tenant-scoped object authorization and single-process rate limiting. Identity is trusted upstream. Run `python -m unittest discover -v` with Python 3.11+. CI runs Bandit. Alternatives: OAuth/OIDC gateway, centralized ABAC, Redis atomic quotas. No HTTP service, distributed quota or DAST claimed.

## Rights and responsible contributions

[Rights notice](NOTICE.md) · [Security policy](SECURITY.md) · [Contribution policy](CONTRIBUTING.md).

## Thread-safe admission and HTTP authorization boundary

[HTTP boundary](HTTP-BOUNDARY.md) composes the existing object policy, process-local atomic token bucket and WSGI adapter. This combined review candidate preserves the current main workflow and credential-policy documentation while retaining the two historical component histories. Trusted middleware must inject a validated `Identity`; request headers are not credentials. The policy rejects malformed scope collections, identifiers and records; missing or unauthorized objects receive the same 404 body; only the identifier is projected. Malformed identity is denied before token admission, rate/clock configuration rejects nonfinite values and booleans, and unexpected backend exceptions return a redacted 503. These are deterministic policy and actual loopback HTTP tests, not timing-side-channel or live authentication evidence.

Run `python -m unittest discover -v` (Python 3.11+). CI retains its existing checks and includes policy, HTTP adapter and transport in the Bandit medium/high gate. Scope: synthetic in-process middleware and shared local quota only; no TLS, persistent distributed quotas, production deployment or DAST. Review and rollback the coherent integration as a unit; do not merge the older component PRs independently.
