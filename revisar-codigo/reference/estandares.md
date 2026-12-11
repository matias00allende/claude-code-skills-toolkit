# Estándares vigentes y vulnerabilidades adicionales

Versiones verificadas el 2026-11-29 contra las fuentes oficiales de cada estándar. Lo marcado "no verificado" no debe citarse como hecho: confirmar en la fuente antes de usarlo en un informe.

| Estándar | Versión vigente | Cuándo usarlo |
|---|---|---|
| OWASP Top 10 | 2025 | Riesgos web generales; lista de riesgos, no evaluación integral |
| OWASP ASVS | 5.0.0 (2025-05-30), niveles L1 a L3 | Requisitos verificables; el nivel se elige según el riesgo (sección 2.5) |
| OWASP API Security Top 10 | 2023 (API1 BOLA a API10) | Cualquier API: autorización por objeto (BOLA), por propiedad (BOPLA) y por función (BFLA), consumo de recursos, flujos de negocio sensibles, SSRF, inventario de endpoints |
| OWASP LLM Top 10 / Agentic Top 10 | 2025 / 2026 | Aplicaciones con IA: usar `/seguridad-ia-agentes` |
| MITRE CWE | 5.0 (2026-10-28); Top 25 2025 (ranking no verificado) | Citar el CWE-ID en cada hallazgo (por ejemplo CWE-89 inyección SQL, CWE-79 XSS, CWE-352 CSRF, CWE-22 path traversal) |
| NIST SSDF | SP 800-218 v1.1 vigente (Rev. 1 en borrador); SP 800-218A para IA generativa | Marco de ciclo de desarrollo seguro; evidencia de proceso |
| SLSA | 1.2, Build track | Procedencia y trazabilidad del build en pipelines |
| OpenSSF Scorecard | 5.7.0 (fecha dudosa) | Salud y mantenimiento de dependencias de código abierto |
| OWASP SCVS | versión no verificada | Lista de verificación de componentes de terceros |
| CIS Benchmarks | según el sistema (verificar la versión del benchmark del SO o servicio) | Endurecimiento de servidores y servicios |

## Vulnerabilidades que se revisan además de las de `patterns.md`

- **CSRF:** toda ruta que cambia estado y se autentica con cookie exige token anti-CSRF por sesión o `SameSite` estricto; los métodos GET no cambian estado; las cabeceras de origen se validan en APIs con cookie.
- **Carga de archivos:** validar el tipo por contenido y no solo por extensión, limitar tamaño y cantidad, generar el nombre en el servidor (nunca usar el del cliente), guardar fuera de la raíz web, no ejecutar ni interpretar lo subido, y rechazar rutas con `..`.
- **Condiciones de carrera:** patrón "verificar y luego actuar" sobre saldo, cupo, estado o archivo sin restricción única, bloqueo o transacción; TOCTOU en el sistema de archivos; operaciones repetibles sin idempotencia.
- **Lógica de negocio:** pasos que se pueden saltar o repetir, transiciones de estado inválidas, límites sin aplicar, funciones que permiten enumerar o abusar a escala.
- **Aislamiento entre usuarios u organizaciones:** cada consulta filtra por pertenencia del recurso al solicitante, no solo por rol; probar con dos cuentas y un identificador ajeno.
- **Auditoría:** acciones sensibles registradas con quién, cuándo y sobre qué, sin datos personales ni secretos en el registro, y con integridad del registro cuando el proceso lo exige.
