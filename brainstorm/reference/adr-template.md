# Plantilla ADR (Architecture Decision Record)

Guardar en: `<proyecto>/docs/ADR-<NNN>-<descripcion>.md`

## Formato

```markdown
# ADR-NNN: [título de la decisión]
Fecha: [YYYY-MM-DD]
Estado: Propuesta / Aprobada / Reemplazada por ADR-MMM
Decide: [quién aprobó]

## Contexto
[Por qué era necesario decidir; restricciones vigentes]

## Decisión
[Qué se decidió]

## Opciones evaluadas
[Lista con ventajas y desventajas resumidas, incluida la opción descartada más cercana]

## Justificación
[Por qué se eligió esta opción]

## Consecuencias
[Qué implica a futuro: costos, riesgos aceptados, qué haría revisar la decisión]
```

## Cuándo crear un ADR

Crear cuando la decisión:

- tiene efectos de mediano o largo plazo (más de 3 meses de vida operativa);
- cambia la arquitectura de un componente en producción;
- selecciona una tecnología o servicio difícil de reemplazar después;
- establece un patrón que otros proyectos seguirán.

No crear para decisiones de implementación reversibles o de alcance local a una sesión.

Un ADR aprobado no se reescribe: si la decisión cambia, se crea uno nuevo y el anterior queda como "Reemplazada por".
