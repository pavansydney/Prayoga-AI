---
title: GitHub Actions deployment to the Azure pilot
description: Configure OIDC and operate automatic deployments to the pilot VM
---

## One-time setup

The workflow runs only when started manually. The repository owner completes
these steps before using it, and can then add a `push` trigger for `main`:

1. Create a user-assigned managed identity in the deployment subscription.
2. Assign **Virtual Machine Contributor** to that identity at the scope of
   `vm-prayoga-ai-dev-5cfc`. Run Command can execute as root on the VM. Anyone
   who can change and run the trusted `main` workflow can therefore control the
   VM and access its application secrets and data.
3. Add a federated credential to the identity with:
   * Issuer: `https://token.actions.githubusercontent.com`
   * Subject: `repo:pavansydney@51992598/Prayoga-AI@1512646414:ref:refs/heads/main`
   * Audience: `api://AzureADTokenExchange`
4. In GitHub repository settings, under **Secrets and variables > Actions >
   Variables**, add:
   * `AZURE_CLIENT_ID`: the managed identity's client ID
   * `AZURE_TENANT_ID`: the identity's tenant ID
   * `AZURE_SUBSCRIPTION_ID`: your subscription ID
5. Protect `main` with required reviews and restrict who can change workflows.
   The workflow runs manually from `main`.

The subject includes immutable GitHub owner and repository IDs because this
repository was created after July 15, 2026. A repository rename or transfer
requires reviewing the federated credential. See [GitHub's Azure OIDC
guide](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure).

## Deployment and recovery

The workflow runs backend tests and frontend checks before deployment. It builds
the exact main commit in a separate VM release directory, stops the app, creates
and checks a root-only SQLite backup, switches releases, and checks local and
public health. An older queued run skips deployment if `main` has moved on.

Database migrations run automatically on application startup. When a deployment
fails after migration files changed or the database version changed, both
services remain stopped for manual recovery. Do not automatically restore the
backup: doing so can discard data. If migrations did not change, the script
attempts to restart the previous release, but recovery and compatibility are
not guaranteed.

Backups and releases remain on the VM disk and consume space. The workflow stops
if less than 2 GiB is free. The local backup does not protect against disk loss;
arrange and test encrypted off-VM backups. A single VM requires brief downtime
for each switch. Monitor Actions runs, disk usage, application health, and
Sarvam spending. Health checks do not verify provider credentials or make
billable provider requests.

If GitHub reports an Azure permission error, verify the identity's VM role
assignment and its propagation before considering broader permissions. No
network security group rules are changed by the workflow.
