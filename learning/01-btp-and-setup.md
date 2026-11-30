# BTP and Integration Suite setup

- Hierarchy: global account → subaccount (region) → Cloud Foundry org → space.
- Entitlement (may use) → subscription (SaaS app) or instance (service) → service key / binding (credentials).
- Authorisation: role → role collection → user.
- Integration Suite is one subscription with **capabilities** you activate.
- Tenants are usually dev, test, prod: artifacts move, configuration stays per tenant.

Steps: [../docs/00-setup.md](../docs/00-setup.md). Practise: explain why a developer cannot see the Design tab (missing role collection, or not signed out since assignment).

Ask yourself: subscription vs instance? Where do credentials for an external caller come from?
