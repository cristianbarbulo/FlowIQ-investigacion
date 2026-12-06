# Seguridad (laboratorio)

Alcance: datos públicos + simulados. **Sin OT real. Sin escritura a equipos.**

## Controles implementados

| Control | Prueba |
|---|---|
| Aislamiento de memoria privada | `tests/test_security.py` — B no lee A |
| Export allowlist | campos de contexto limitados |
| Bloqueo de claves sensibles (`price`, contratos, etc.) | share retorna `None` |
| Auditoría | `results/security_audit.json` |
| Sin LLM con herramientas peligrosas | LLM no integrado en esta pasada |

## No cubierto aún

- Prompt injection (no hay LLM en el loop de decisión).
- Revocación de copias ya descargadas.
- IAM empresarial real (OIDC).
- Certificación NIST / IEC.

Referencias de diseño: NIST SP 800-82 Rev. 3, NIST AI 600-1. No son certificación de este prototipo.
