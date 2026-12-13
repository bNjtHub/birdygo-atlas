# Security policy

## Reporting a vulnerability

Please [report a vulnerability privately](https://github.com/bNjtHub/birdygo-atlas-oss/security/advisories/new). Include the affected commit, your setup and steps to reproduce the issue. Leave out passwords, tokens and personal data.

## Supported versions

Please check the current main branch when reporting an issue.

## Scope

The frame's own code, the install scripts and the self-update.

The frame serves plain HTTP on the local network by design. If it's reachable from anywhere less trusted, serve it over HTTPS [behind a reverse proxy](docs/operations.md#behind-a-reverse-proxy).
