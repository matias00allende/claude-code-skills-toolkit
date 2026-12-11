---
name: arrancar
description: >
  Presenta el briefing de inicio de sesión: lee la memoria persistente, el
  checkpoint.log y los wip.md, y resume proyectos activos, trabajo interrumpido,
  pendientes y decisiones abiertas. Usar cuando el usuario diga "arrancar",
  "iniciar sesión", "briefing del día", "qué hay pendiente", "estado de
  proyectos", "cómo vamos", "por dónde vamos", "retoma el contexto", "qué tengo
  que hacer hoy", o al primer mensaje de la jornada. No usar para el avance de
  una tarea en curso dentro de la sesión (usar /session-audit punto status) ni para
  preguntas sobre un proyecto que ya está cargado en el contexto.
argument-hint: "[proyecto]"
model: haiku
allowed-tools: Read Glob Grep Bash(tail *)
---

# Arrancar - Briefing de sesión

Proyecto o tarea de foco (opcional): **$ARGUMENTS**

## Paso 1: Leer el estado persistido

Estas fuentes son convenciones opcionales: se lee lo que exista y se dice lo que falta.

1. `~/.claude/projects/<proyecto>/memory/MEMORY.md` (memoria persistente de Claude Code): el índice completo.
2. Las últimas 40 líneas de `.claude/checkpoint.log` del espacio de trabajo, si existe (registro de actividad que escribe un hook propio). Buscar la última actividad por proyecto y marcas `SESSION-FAIL` o una sesión sin `SESSION-END`: indican trabajo interrumpido.
3. `<proyecto>/.claude/wip.md` (notas de la tarea en curso) y `<proyecto>/.claude/session-audit/HANDOFF.md` (relevo de `/session-audit`) de los proyectos con actividad reciente en el log y del proyecto de foco. En `wip.md` solo importa el bloque `<!-- CONTEXT -->`; si dice `[Sin contexto guardado]`, no hay tarea en curso.
4. El archivo de memoria completo solo de: el proyecto de foco, los proyectos con `wip.md` activo y las entradas del índice que anuncian alerta, plazo o bloqueo. No leer todas las memorias: el índice ya trae el estado en una línea.

## Paso 2: Contrastar antes de informar

- Comparar cada fecha del índice con la fecha de hoy. Un plazo ya pasado se informa como "vencido, verificar estado", nunca como pendiente vigente.
- La memoria refleja lo que era cierto cuando se escribió. Si nombra un archivo, recurso o estado y hay duda razonable, marcarlo "verificar vigencia" en vez de afirmarlo.
- Omitir proyectos cerrados, dados de baja o de referencia, salvo que sean el foco.

## Paso 3: Presentar el briefing

Si hay trabajo interrumpido, va primero. Las secciones sin contenido se omiten.

```
## Briefing - [fecha de hoy]

### Trabajo interrumpido
- [proyecto]: [tarea, paso N de M, siguiente paso según wip.md]

### Proyectos activos
- **[Nombre]** - [qué está hecho / qué falta]
  - Próximo paso: [acción concreta]
  - Bloqueo: [si lo hay]

### Pendientes críticos (máximo 5, por urgencia)
1. [pendiente] - [plazo o motivo, con su fuente en memoria]

### Decisiones abiertas
- [decisión que el usuario debe tomar antes de continuar]

### Foco de esta sesión
[solo si se indicó proyecto o tarea: estado, siguiente paso, advertencias]
```

## Criterios de calidad

- Lectura de 2 minutos como máximo. Solo lo que cambia cómo se trabaja hoy.
- Cada pendiente o plazo proviene de un archivo leído; no inventar ni completar con supuestos. Etiquetar: Verificado (leído hoy en disco) o Por confirmar (solo consta en memoria).
- Este briefing es de solo lectura: no modifica memoria ni `wip.md`. Para persistir usar `/session-audit guardar`; para registrar una tarea en curso, `/session-audit punto`.

## Casos límite

- **MEMORY.md no existe o está vacío:** decirlo y armar el briefing solo con `checkpoint.log` y los `wip.md`.
- **El proyecto de foco no aparece en memoria:** buscar su carpeta en el inventario de proyectos (`REPOSITORY-LAYOUT.md`, si existe) y leer su `CLAUDE.md`; si tampoco existe, decirlo y sugerir `/init-proyecto`.
