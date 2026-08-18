# Security Policy

## Scope

AgentLens is a local-first trace library. Trace files may contain sensitive prompts, tool arguments, model outputs, and identifiers.

## Reporting

Please do not open a public issue for a suspected vulnerability involving secret exposure or unsafe data handling. Contact the maintainer privately through the GitHub security advisory mechanism when the repository is published, or open a minimal issue that contains no secrets if private reporting is unavailable.

## Safe usage

Review traces before sharing them. Use least-privilege file permissions and an appropriate retention policy. The included redaction helper is best-effort and does not guarantee removal of every secret or personal identifier.
