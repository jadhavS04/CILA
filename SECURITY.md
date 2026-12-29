# Security Policy

## Supported versions
Only the latest released version is currently supported for security fixes. The project is alpha software; do not expose an unreviewed deployment to untrusted networks.

## Reporting a vulnerability
Do not report vulnerabilities in public issues. Use GitHub's private vulnerability reporting feature when enabled, or contact the maintainers privately through the address listed in the GitHub profile. Include affected version, reproduction steps, impact, and suggested mitigation. Do not include real credentials or sensitive user data.

## Security design notes
- Provider secrets are read from environment variables and are never returned by the API.
- Provider URLs come from maintainer-controlled configuration, never from untrusted API request bodies.
- Production mode requires API authentication.
- Teacher outputs are treated as untrusted data and are not executed as code or tool instructions.
- The local Hugging Face adapter disables `trust_remote_code`.
- CILA does not attempt to extract private model reasoning or reverse-engineer hosted models.

Please use TLS, a secret manager, a restricted database role, encrypted backups, least-privilege network rules, and an explicit retention policy in deployments.
