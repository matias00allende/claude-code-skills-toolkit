---
name: revisar-codigo
description: >
  Invocar ANTES de leer el archivo cuando se pide revisar, analizar o buscar
  problemas en código fuente (un archivo, una carpeta o un proyecto): fija el
  método y el formato de la revisión por seguridad, correctitud y calidad, con
  hallazgos por severidad, evidencia en archivo:línea y veredicto. Disparadores:
  "revisar código", "revisa el código", "analiza el código", "busca problemas
  en", "qué problemas tiene", "qué tan bueno está el código", "code review de",
  "revisa este archivo", "detecta secretos en". Para la postura de seguridad de
  un sistema (IAM, red, exposición, logging) usar /auditar; para bugs en el diff
  o en un PR usar el /code-review nativo.
argument-hint: "[archivo, carpeta o proyecto]"
model: sonnet
allowed-tools: Read Glob Grep Write
---

# Revisar código

Objetivo: **$ARGUMENTS** (sin argumento, el proyecto activo en el contexto).

Revisión de solo lectura: no se corrige nada sin que el usuario lo pida. Solo se reporta lo que tiene evidencia directa en el código leído.

## Fase 1 - Inventario

1. Mapear los archivos de código y configuración del objetivo, excluyendo dependencias de terceros, binarios y artefactos generados.
2. Identificar lenguajes, frameworks y dependencias declaradas.
3. Ubicar puntos de entrada externos: handlers HTTP, procesadores de eventos, CLI, tareas programadas.
4. Leer el `CLAUDE.md` del proyecto y, si existe, `docs/SEGURIDAD_HALLAZGOS.md` o una revisión previa en `docs/CODE_REVIEW_*.md`.

Si el objetivo no cabe en una pasada, priorizar por superficie de ataque: entrada de datos externos, autenticación y autorización, configuración y secretos, y después lógica de negocio. Declarar qué quedó fuera.

## Fase 2 - Seguridad

### 2.1 Secretos y credenciales

Buscar claves, tokens y contraseñas en código, comentarios, configuración e historial visible: nombres como `api_key`, `secret`, `password`, `token`; prefijos de claves AWS (`AKIA`, `ASIA`); JWT; cadenas de conexión con contraseña; archivos `.env` con valores reales.

Severidad base CRÍTICO si está en un archivo versionable. En el informe citar archivo y línea y enmascarar el valor: nunca copiar el secreto completo. No leer el valor real de un secreto desde Secrets Manager para comprobarlo.

### 2.2 OWASP Top 10:2025 (adaptar al stack)

| ID | Categoría | Qué revisar |
|---|---|---|
| A01 | Control de acceso roto | Autorización ausente; acceso a recursos sin validar pertenencia; SSRF |
| A02 | Configuración de seguridad incorrecta | Modo debug; CORS abierto (`*`); cabeceras de seguridad ausentes; permisos por defecto |
| A03 | Fallas en la cadena de suministro de software | Dependencias vulnerables, abandonadas o sin fijar; paquetes de nombre no verificado en el registro oficial; scripts de build que descargan código |
| A04 | Fallas criptográficas | MD5 o SHA-1 para contraseñas; tráfico sin TLS; `verify=False`; claves o IV fijos |
| A05 | Inyección | SQL por concatenación; XSS por salida sin escapar; inyección de comandos; LDAP |
| A06 | Diseño inseguro | Lógica de negocio evitable; sin límite de tasa; flujos sin validación de estado |
| A07 | Fallas de autenticación | Tokens sin expiración; contraseñas sin hash adecuado (bcrypt, argon2); sesiones que no se invalidan |
| A08 | Fallas de integridad de software o datos | Deserialización de datos no confiables; `eval` o `exec` con entrada externa; actualizaciones sin verificar |
| A09 | Fallas de registro y alertas de seguridad | Eventos de seguridad sin log; secretos o datos personales en logs; sin alertas |
| A10 | Manejo incorrecto de condiciones excepcionales | Errores silenciados; fallo abierto (fail-open); stack traces al usuario |

### 2.3 Patrones por lenguaje

Lista por lenguaje (Python, JavaScript y TypeScript, PowerShell, Bash, Rust, SQL e IaC, llamadas a modelos de IA): [reference/patterns.md](reference/patterns.md).

### 2.4 Marcos de referencia

Citar el control solo cuando el hallazgo corresponde de verdad; no etiquetar por completar:

- CIS Controls v8: 3 (protección de datos), 4 (configuración segura), 16 (seguridad del software de aplicación).
- NIST SP 800-53: SI-10 (validación de entrada), IA-5 (gestión de autenticadores), AU-3 (contenido de registros de auditoría).
- ISO/IEC 27001:2022 Anexo A: 8.25 (ciclo de vida de desarrollo seguro), 8.28 (codificación segura).
- Normativa de protección de datos aplicable (por ejemplo RGPD o la ley local): datos personales en código o logs sin enmascarar; transferencias internacionales no declaradas.

### 2.5 Nivel de aseguramiento (ASVS 5.0.0)

Fijar el nivel ASVS antes de revisar y declararlo en el informe: L1 para herramientas internas pequeñas sin datos personales; L2 como piso para sistemas con datos personales o reservados; L3 solo en autorización, protección de datos y registro de auditoría de plataformas críticas. Verificar el número de cada requisito en el estándar vigente antes de citarlo. OWASP Top 10 es una lista de riesgos, no una evaluación integral: no declarar "cumple OWASP" por revisarla.

Aislamiento entre usuarios u organizaciones (IDOR/BOLA): probar que cada ruta o consulta filtra por pertenencia del recurso al solicitante, no solo por rol.

Versiones vigentes de los estándares (API Security Top 10, CWE, SSDF, SLSA, OpenSSF, SCVS, CIS) y vulnerabilidades adicionales (CSRF, carga de archivos, condiciones de carrera, lógica de negocio): [reference/estandares.md](reference/estandares.md).

Si el código incluye llamadas a modelos, agentes, RAG o herramientas MCP, aplicar además `/seguridad-ia-agentes`. Los escáneres automáticos (secretos, SAST, dependencias, SBOM) los ejecuta `/herramientas-seguridad`; esta skill no incluye Bash en `allowed-tools` y no debe afirmar que se corrieron.

## Fase 3 - Correctitud y calidad

- **Errores:** excepciones silenciadas (`except: pass`, `catch {}` vacío); fallos que continúan como si nada.
- **Entrada:** validación de tipo, tamaño y formato antes de usar; escapado correcto para cada contexto.
- **Lógica:** casos borde, variables de loop que pisan a otras, centinelas ambiguos (`""` frente a `None`), condiciones de carrera.
- **Contrato de datos:** nombres y tipos de campos coinciden entre cliente y servidor.
- **Logs:** sin datos personales ni credenciales; nivel adecuado para producción.
- **Dependencias:** versiones fijadas; licencias compatibles con el uso previsto.
- **Mantenibilidad:** funciones muy largas o con ramificación excesiva, estado global mutable, `TODO` o `FIXME` con implicancia de seguridad, código muerto.
- **Rasgos de código generado sin criterio:** buscar los defectos listados en `/calidad-codigo` ("Defectos típicos del código generado"). Reportarlos como Calidad con evidencia; no como indicio de autoría.
- **Pruebas:** comprobar que detectan fallos reales (¿cae la prueba si se rompe la regla?), que cubren autorización y bordes, y que ninguna se debilitó para pasar.

## Fase 4 - Salida

Por hallazgo:

```
[ID-NNN] SEVERIDAD - Título
Archivo: [ruta:línea]
Categoría: [OWASP A0X | Secreto | Correctitud | Calidad | ...]
Evidencia: [fragmento exacto, máximo 3 líneas, secretos enmascarados]
Impacto: [qué puede ocurrir]
Recomendación: [corrección concreta, con ejemplo si aplica]
Marco: [control, si corresponde]
Base: Verificado (evidencia en el código) / Inferido (deducción por contexto)
Estado: Nuevo / Conocido (ref: ID anterior)
```

Severidades: CRÍTICO, ALTO, MEDIO, BAJO, INFORMATIVO. Las recomendaciones de buena práctica sin desviación observada van aparte, como "Recomendado", y no cuentan como hallazgos.

Resumen final:

```
## Resumen de revisión - [proyecto o archivo]
Archivos revisados: N de M (fuera de alcance: [lista])

| Severidad | Cantidad |
|---|---|
| CRÍTICO | |
| ALTO | |
| MEDIO | |
| BAJO | |
| INFORMATIVO | |

Acción inmediata (máximo 3):
1. [ID] - [descripción] - [acción]

Veredicto: APROBADO / APROBADO CON CONDICIONES / RECHAZADO
```

Criterio: RECHAZADO si hay hallazgos CRÍTICOS sin mitigación; APROBADO CON CONDICIONES si hay ALTO sin plan. Los conteos salen de la lista de hallazgos, no de una estimación.

Si el objetivo es un proyecto completo, guardar en `docs/CODE_REVIEW_<YYYY-MM-DD>.md` dentro del proyecto. Si existe `docs/SEGURIDAD_HALLAZGOS.md`, comparar: antes de repetir un hallazgo previo como abierto, confirmar en el código actual que sigue presente.

## Casos límite

- **Varios lenguajes:** una pasada por lenguaje con su sección de patrones; hallazgos agrupados por lenguaje.
- **Hallazgo ya documentado:** marcar "Conocido (ref: ID)" y actualizar la recomendación solo si cambió.
- **Se pide corregir:** aplicar los fixes uno a uno, leyendo la sección exacta antes de editar, y cerrar con `/session-audit verificar`.
- **El código es de un tercero:** revisar solo con autorización del dueño.
