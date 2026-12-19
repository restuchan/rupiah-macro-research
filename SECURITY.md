# Security Policy

## 1. Scope

This document describes the security reporting policy
for the Rupiah Macro Research repository.

The project aims to maintain secure development
practices and protect credentials, local research
environments, and repository integrity.

## 2. Supported Versions

Security updates will primarily target the latest
development version available on the `main` branch.

## 3. Reporting a Vulnerability

If you identify a potential security vulnerability,
please report it privately to the repository owner
through an available private communication channel.

Avoid publishing sensitive vulnerability details
in public issues before the problem has been assessed.

## 4. Sensitive Information

The following information must not be committed:

- API keys.
- Access tokens.
- Database credentials.
- Private authentication credentials.
- Personal or confidential information.
- Local environment configuration containing secrets.

Use environment variables and local configuration
files for sensitive values.

The `.env` file must remain excluded from version control.

## 5. Dependency Management

Project dependencies should be reviewed periodically.

Security-related dependency updates should be
evaluated and tested before integration.

## 6. Responsible Disclosure

Security reports should include enough information
to understand and reproduce the issue without
unnecessarily exposing sensitive information.

The repository owner will assess reported issues
and determine appropriate remediation steps.
