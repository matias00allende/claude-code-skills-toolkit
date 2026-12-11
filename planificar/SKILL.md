---
name: planificar
description: >
  Descompone una implementación cuyo enfoque ya está decidido en tareas
  atómicas verificables, con orden, dependencias, reversión y gate de
  aprobación antes de escribir código. Obligatorio para trabajo de más de 3
  pasos o con cambios difíciles de revertir. Usar cuando el usuario diga
  "plan", "planifica", "diseña el plan", "qué hay que hacer para", "planifica
  la implementación de", "antes de implementar", "qué pasos seguimos". Si aún
  hay que elegir entre enfoques, usar /brainstorm primero; para someter un plan
  ya escrito a prueba de fallos, usar /premortem.
argument-hint: "[tarea o funcionalidad]"
model: sonnet
allowed-tools: Read Glob Grep Write
---

# Planificar - Descomponer antes de implementar

Tarea: **$ARGUMENTS**

No se escribe código ni se modifica infraestructura hasta que el usuario apruebe el plan.

## Fase 0 - Reunir el contexto

Leer directamente lo que el plan necesita; no pedir al usuario archivos que se pueden localizar:

- El `CLAUDE.md` del proyecto y sus notas de trabajo en curso, si existen (puede haber una tarea a medias).
- El código, las plantillas de IaC o los esquemas que el cambio toca, desde el repositorio o artefacto vigente, no desde una copia antigua.
- Si el trabajo es IaC, CI/CD, auditoría o agentes de IA: el registro de lecciones aprendidas del equipo sobre ese tema, si existe.

Pedir al usuario solo lo que no está en disco: accesos, decisiones de negocio, plazos, aprobaciones.

## Fase 1 - Entender el problema

1. **Objetivo:** qué debe ser verdad cuando esté hecho (resultado, no proceso).
2. **Restricciones no negociables:** seguridad, compatibilidad, costo, normativa, aprobaciones pendientes.
3. **Dependencias externas:** qué debe estar listo antes y quién lo entrega.
4. **Alcance:** qué incluye y qué no.
5. **Riesgos conocidos.**

Lo que no esté claro se pregunta en una sola ronda, con el trade-off de cada alternativa. No planificar sobre supuestos: marcarlos como supuesto y pedir confirmación.

## Fase 2 - Tareas atómicas

Cada tarea cumple:

- Tamaño: una unidad que se implementa y se verifica de una vez. "Implementar el módulo X" es demasiado grande.
- Verificable: tiene un comando o lectura que demuestra que quedó hecha.
- Un responsable: el usuario, el agente principal o un subagente. Las ediciones de código las hace el agente principal; a subagentes solo se delega lo mecánico con verificación determinista.

```
T-NN: [verbo] [objeto específico]
- Entrada: [qué necesita para empezar]
- Salida: [qué produce]
- Verificación: [comando o lectura y resultado esperado]
- Reversión: [cómo se deshace; "no reversible" exige confirmación explícita]
- Dependencias: [T-XX] o ninguna
```

Reglas que el plan debe respetar cuando apliquen:

- Infraestructura: como código y con el cambio revisado antes de ejecutar (en AWS, un Change Set); nada manual en consola.
- Despliegue de código: por el pipeline del proyecto, desde el repositorio. Crear repositorios o pipelines requiere confirmación del usuario.
- Acciones destructivas, rotación de credenciales, envíos de correo o publicaciones: tarea propia con confirmación puntual del usuario.
- La última tarea siempre es actualizar la documentación del proyecto y ejecutar `/session-audit verificar`.

## Fase 3 - Ordenar

1. Secuencia según dependencias y camino crítico.
2. Tareas que pueden ir en paralelo (solo si no escriben los mismos archivos).
3. Puntos de decisión donde el usuario debe aprobar antes de seguir.

## Fase 4 - Presentar para aprobación

```
## Plan: [nombre]
Objetivo: [resultado concreto]
Alcance: [incluye] / [no incluye]
Supuestos por confirmar: [lista o "ninguno"]

### Tareas
[T-01 ... T-NN]

### Orden de ejecución
[secuencia; qué va en paralelo]

### Decisiones pendientes antes de empezar
### Riesgos y reversión global

¿Se aprueba el plan? [Sí / Modificar: ...]
```

Si el usuario aprueba, empezar por T-01 y registrar el avance con `/session-audit punto` (paso N de M). Si pide cambios, actualizar y volver a presentar. Si hay bloqueos conocidos (acceso, credenciales, aprobación), no iniciar: listarlos.

Excepción: trabajo trivial (menos de 3 pasos, sin decisiones de diseño, totalmente reversible) se ejecuta directo, informando qué se hará.

## Guardar el plan

Si el trabajo abarca más de una sesión o más de 10 tareas, guardarlo en `<proyecto>/docs/plan-<descripcion>-<YYYY-MM-DD>.md` con casillas `- [ ] T-NN` y un campo `Estado: En curso / Completado / Cancelado`.

## Casos límite

- **Tarea demasiado grande:** preguntarse qué archivos toca y qué comando la verifica; si la respuesta es "varios", dividirla.
- **El alcance cambia a mitad de camino:** detenerse, actualizar el plan y pedir aprobación de nuevo; no mezclar el alcance original con el nuevo.
- **Refactor multi-archivo o IaC con muchas dependencias:** sugerir al usuario el Plan Mode nativo (Shift+Tab) para explorar sin editar.
- **Decisión de alto impacto dentro del plan:** recomendar `/premortem` antes de aprobar.
