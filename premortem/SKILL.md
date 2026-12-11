---
name: premortem
description: >
  Ejecuta un premortem sobre un plan, proyecto o decisión ya formulados:
  supone que fracasó y reconstruye por qué, con cadenas de eventos, supuestos
  ocultos y señales tempranas, y entrega el plan revisado y un checklist de
  lanzamiento. Usar cuando el usuario diga "premortem", "haz un premortem",
  "simula el fracaso", "qué podría fallar", "analiza los riesgos de este plan",
  "rompe este plan", "por qué podría fallar esto", "red team de este plan". No
  usar para elegir entre alternativas (usar /brainstorm), auditorías de
  seguridad técnica (usar /auditar) ni revisión de código (usar /revisar-codigo).
argument-hint: "[plan, proyecto o decisión]"
model: sonnet
allowed-tools: Read Glob Grep
---

# Premortem - Análisis de fracaso anticipado

Objeto del análisis: **$ARGUMENTS**

Lo contrario de un postmortem: se supone que el fracaso ya ocurrió y se reconstruye su causa antes de comprometer recursos.

## Paso 1: Encuadre

Leer el plan y su contexto (documento del plan, CLAUDE.md del proyecto, ADR relacionados) y fijar:

1. Objetivo declarado.
2. Criterio de éxito: métrica, fecha o entregable.
3. Actores clave y qué da por hecho cada uno.
4. Recursos, dependencias externas y aprobaciones que requiere.
5. Punto de no retorno: el momento en que abortar cuesta más que continuar.

Si falta contexto, no rellenar en silencio: declarar los supuestos como "Asumido" y seguir. Preguntar solo si la ambigüedad cambia el análisis.

## Paso 2: Retrospectiva prospectiva

No preguntar "qué podría salir mal": produce respuestas cautelosas y genéricas. Usar el encuadre de Gary Klein:

> Han pasado seis meses. El proyecto fracasó de forma clara y costosa. ¿Qué ocurrió?

Ajustar el horizonte si el plan es más corto (un envío, un despliegue). Generar entre 5 y 8 modos de fracaso específicos de este plan:

```
[F-NN] Título

Cadena de eventos:
-> [desencadenante]
-> [escalada]
-> [punto de quiebre]
-> [consecuencia final]

Supuesto oculto: [lo que parecía tan obvio que nadie lo cuestionó]

Señales tempranas:
- [indicador observable y medible, visible antes del punto de no retorno]

Probabilidad: Alta / Media / Baja
Daño: Crítico / Alto / Medio
Base: Verificado (evidencia) / Inferido (lógica) / Asumido (sin datos)
```

Cubrir al menos un modo de cada tipo que aplique: técnico, de personas o adopción, de terceros, de costo o plazo, regulatorio o contractual.

## Paso 3: Síntesis

- **Fracaso más probable:** cuál y por qué.
- **Fracaso más peligroso:** el de mayor daño aunque sea menos probable.
- **Supuesto oculto crítico:** el que, si falla solo, hace colapsar el plan.
- **Dependencias fuera del control del equipo:** proveedores, aprobaciones, sistemas externos, presupuesto, personas específicas.

## Paso 4: Plan revisado

Versión ajustada del plan original que:

- mitiga los 3 modos de fracaso más importantes;
- convierte el supuesto oculto crítico en un requisito verificable;
- agrega hitos de validación antes del punto de no retorno;
- cambia lo mínimo necesario para que el plan sea defendible, sin sobreingeniería.

## Paso 5: Checklist de lanzamiento

Máximo 8 condiciones que deben ser verdaderas antes de ejecutar, cada una verificable con sí o no y con su responsable:

```
[ ] [condición verificable] - [responsable]
```

## Criterios de calidad

- Cada modo de fracaso es específico de este plan; si serviría para cualquier proyecto, sobra.
- Un supuesto oculto que suena evidente al leerlo no es un supuesto oculto.
- No atribuir cifras, fechas ni compromisos que no estén en el material revisado.
- No suavizar el análisis: su valor está en lo incómodo.

## Casos límite

- **Plan muy vago:** hacer explícitos los 3 supuestos más determinantes, marcarlos como "Asumido" y continuar.
- **Decisión administrativa o comunicación, no proyecto técnico:** el método es el mismo; los supuestos ocultos suelen ser de alineación entre personas, no técnicos.
- **Se pide análisis rápido:** entregar solo los pasos 2 y 3 en formato compacto.
- **El premortem cambia el plan de forma sustantiva:** volver a `/planificar` con el plan revisado antes de implementar.
