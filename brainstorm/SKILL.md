---
name: brainstorm
description: >
  Invocar ANTES de recomendar cuando el usuario pregunta qué opciones hay o cuál
  es la mejor forma de hacer algo y el enfoque aún no está decidido: encuadra el
  problema, genera 2 a 4 opciones realmente distintas, analiza trade-offs y
  entrega una recomendación argumentada, sin implementar. Disparadores:
  "brainstorm", "qué opciones tenemos", "cómo podríamos hacer esto", "cómo lo
  hacemos", "compara alternativas", "evalúa las alternativas", "qué arquitectura
  usamos", "cuál es la mejor forma de", "analiza las opciones para". Si el
  enfoque ya está decidido, usar /planificar; para buscar por qué fallaría una
  opción elegida, usar /premortem.
argument-hint: "[problema o decisión]"
model: sonnet
allowed-tools: Read Glob Grep Write
---

# Brainstorm - Alternativas antes de comprometer una solución

Problema o decisión: **$ARGUMENTS**

El resultado es una decisión documentada, no código.

## Fase 1 - Encuadre

1. **Problema raíz:** qué limitación real hay y por qué el estado actual no basta.
2. **Criterios de éxito:** medibles cuando sea posible.
3. **Restricciones duras:** lo que no puede cambiar (costo, stack, normativa, plazos, capacidad del equipo, cláusulas contractuales).
4. **Restricciones blandas:** preferencias que podrían ceder.
5. **Quién decide, quién aprueba, quién ejecuta y quién acepta el riesgo.**

Leer el contexto disponible (CLAUDE.md del proyecto, código, decisiones previas en `docs/ADR-*`) antes de preguntar. Si el problema no está claro, decirlo: una buena solución al problema equivocado es un fracaso.

## Fase 2 - Alternativas

Entre 2 y 4 opciones genuinamente distintas, no variantes de una misma idea. Siempre incluir:

- la opción nativa o ya disponible (función del servicio, herramienta ya pagada, no hacer nada), antes de proponer construir algo;
- la solución mínima suficiente;
- si existe, una opción de mayor alcance con su costo real.

```
## Opción N: [nombre]
Descripción: [qué es y cómo funciona]
Componentes: [tecnologías o servicios]
Ventajas: [concretas]
Desventajas y riesgos: [concretos]
Complejidad: Baja / Media / Alta
Reversibilidad: Fácil / Difícil / Irreversible
Costo: [implementación y operación; "sin dato" si no hay fuente, nunca una cifra inventada]
Dependencias: [qué debe existir antes]
```

Cada afirmación sobre límites, precios o capacidades de un servicio se verifica en documentación oficial o se marca como "por verificar".

## Fase 3 - Comparación

Tabla de trade-offs con los criterios de la Fase 1 más los que apliquen de esta lista: seguridad y cumplimiento, costo (visible y oculto), mantenibilidad y soporte, riesgo operativo, velocidad de entrega, reversibilidad, adopción.

## Fase 4 - Recomendación

```
## Recomendación: Opción N - [nombre]

Por qué para este contexto: [argumentos ligados a las restricciones y criterios de la Fase 1]
Por qué no las otras: [razón específica por opción]
Riesgos que se aceptan: [trade-offs negativos asumidos]
Qué haría cambiar la recomendación: [condición observable]
Siguiente acción: [quién aprueba y qué se hace después]
```

Distinguir en todo el análisis: Verificado (con fuente), Inferido (deducción) y Supuesto (sin datos).

## Después de la recomendación

- No se implementa nada hasta que el usuario elija.
- Si aprueba: `/planificar` para descomponer la implementación. Si la decisión es de alto impacto o difícil de revertir: `/premortem` sobre la opción elegida.
- Si la decisión tiene efectos de mediano o largo plazo, registrar un ADR en `<proyecto>/docs/ADR-<NNN>-<descripcion>.md`. Plantilla y criterios: [reference/adr-template.md](reference/adr-template.md).

## Casos límite

- **El usuario ya tiene una solución y pide validarla:** contrastarla al menos con la opción nativa y con la mínima suficiente. Si es la mejor, confirmarlo con los argumentos; si no, mostrar por qué.
- **Demasiadas variables:** separar las decisiones independientes y hacer un análisis por eje.
- **Todas las opciones se parecen:** forzar una que cambie el enfoque (eliminar un componente en vez de agregarlo, comprar en vez de construir, separar en vez de integrar).
