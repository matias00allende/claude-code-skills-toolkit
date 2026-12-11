---
name: doc
description: >
  Invocar ANTES de escribir o actualizar un README o cualquier documentación
  técnica en disco (docs/, ficha de conocimiento de un servidor), aunque el pedido sea
  solo "escribe el README": fija un estándar de documentación y
  obliga a contrastar cada dato con el código y los recursos reales.
  Disparadores: "doc", "documenta", "genera documentación", "escribe el README",
  "actualiza la documentación", "falta la doc", "documenta este componente", o
  el cierre de una tarea que modificó scripts, configuración o infraestructura.
  No usar para explicaciones en el chat, para informes, correos o textos
  ejecutivos (usar /redactar) ni para guardar el estado de la sesión (usar
  /session-audit guardar).
argument-hint: "[proyecto o componente]"
model: sonnet
allowed-tools: Read Glob Grep Write Edit Bash
---

# Doc - Documentación técnica

Objetivo: **$ARGUMENTS**

## Paso 1: Preparación

1. Leer el estándar de documentación del equipo, si existe (por ejemplo `AI_DOCUMENTATION_STANDARD.md` en la raíz del repositorio), y el `CLAUDE.md` del proyecto.
2. Leer la documentación existente del objetivo. Si ya hay un documento, se actualiza con `Edit`; no se regenera desde cero ni se pierde contenido vigente.
3. Leer la fuente de verdad: código, plantillas de IaC, scripts y, si hay acceso, el estado real del recurso. La memoria del proyecto sirve de contexto, no de fuente: lo que diga se contrasta antes de escribirlo.
4. Si el archivo de destino fue editado a mano por el usuario, modificar solo las secciones necesarias.

## Paso 2: Contenido

Incluir las secciones del estándar que apliquen al tipo de componente. Las que no aplican se omiten; las que aplican y no tienen datos se marcan `[PENDIENTE: dato requerido]`.

| # | Sección | Aplica a |
|---|---|---|
| 1 | Resumen ejecutivo: propósito, estado, versión | Siempre |
| 2 | Alcance y contexto: qué cubre y qué no | Siempre |
| 3 | Arquitectura: diagrama ASCII, flujo de datos | Sistemas con más de un componente |
| 4 | Inventario de recursos: ARN, ID, dominios, versiones | Proyectos con infraestructura |
| 5 | Flujos end-to-end | Sistemas con casos de uso |
| 6 | Despliegue: prerrequisitos, comandos exactos, orden | Scripts e IaC |
| 7 | Operación: monitoreo, verificación, comandos | Sistemas en producción |
| 8 | Seguridad: controles, hallazgos abiertos, pendientes | Siempre |
| 9 | Troubleshooting: síntoma, causa raíz, solución | Siempre |
| 10 | Respaldo y recuperación: RPO, RTO, procedimiento | Datos críticos |
| 11 | ADR: decisiones con alternativas descartadas | Decisiones no obvias |
| 12 | Roadmap y deuda técnica | Proyectos activos |
| 13 | Anexos | Según aplique |

Reglas de contenido:

- Identificadores reales (ARN, ID, dominios, versiones), nunca genéricos como "tu-bucket". Cada uno se copia de la fuente, no de memoria.
- Distinguir Verificado (leído hoy en la fuente, con fecha), Inferido y `[PENDIENTE: ...]`. No inventar cifras, fechas ni estados.
- Todo comando debe ser ejecutable tal como está escrito, con sus prerrequisitos y, si modifica algo, su reversión.
- Sin secretos: ni valores, ni tokens, ni contraseñas. Solo el nombre del secreto y dónde vive.
- Registrar lo no obvio: límites silenciosos, comportamientos inesperados, errores ya cometidos y cómo se resolvieron.
- Preciso y sin relleno. Texto en español con tildes y ñ; identificadores, rutas, claves y comandos en ASCII; solo guion simple `-`.

## Paso 3: Guardar

- `README.md`: documentación principal del proyecto o directorio.
- `docs/<nombre>.md`: componente específico. Nombre descriptivo de 6 palabras como máximo, sin `final`, `v2` ni `nuevo`.
- `servidores/<NOMBRE>/knowledge.md` (o la ruta equivalente del equipo): fichas de servidores.

Todo va dentro del proyecto correspondiente. Si la ruta de destino no es evidente, preguntar.

## Paso 4: Verificación

1. Ortografía: pasar el archivo por un corrector automático (por ejemplo LanguageTool con `language_tool_python`). Corregir y repetir hasta que no queden errores reales; un falso positivo sobre un término técnico se informa, no se "corrige".
2. Guiones: `grep -nP "[\x{2013}\x{2014}]" <ruta-del-archivo>` debe devolver 0 líneas.
3. Consistencia: el documento no contradice al código ni a otros documentos del proyecto (README, CLAUDE.md, hallazgos). Si se cambió una versión o un nombre, buscar con `Grep` las referencias cruzadas que quedaron desactualizadas.
4. Informar al usuario la ruta del archivo, qué secciones quedaron `[PENDIENTE]` y el resultado de las comprobaciones. Si el verificador no se pudo ejecutar, decirlo.

## Casos límite

- **Información insuficiente para una sección que aplica:** `[PENDIENTE: dato específico]`; ni inventar ni omitir la sección.
- **La documentación existente contradice al código:** manda el código. Corregir el documento y dejar una nota de actualización con fecha.
- **El documento se va a publicar:** antes, anonimizar números de identificación, nombres de personas, credenciales, IP, hostnames internos y hallazgos sin remediar, y confirmar con el usuario que está autorizado.
- **Documento para un lector no técnico (informe, minuta, correo):** corresponde a `/redactar`, no a esta skill.
