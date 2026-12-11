---
name: calidad-codigo
description: >
  Guía la escritura de código nuevo o la modificación de código existente con
  criterio de ingeniería: diseño mínimo suficiente, principios aplicados sin
  dogma, manejo de errores, contratos, pruebas que detectan fallos reales y
  prevención de los defectos típicos del código generado por IA. Usar cuando el
  usuario diga "implementa", "escribe el código de", "agrega la función",
  "refactoriza", "TDD", "cómo diseño este módulo", "que el código quede
  mantenible", o antes de programar algo no trivial. No usar para revisar
  código ya escrito (usar /revisar-codigo), planificar tareas (usar
  /planificar) ni depurar un fallo (usar /depurar).
argument-hint: "[funcionalidad o módulo a construir]"
model: sonnet
allowed-tools: Read Glob Grep Write Edit Bash
---

# Calidad de código al escribir

Objetivo: **$ARGUMENTS**. Esta skill se aplica antes y durante la escritura; la revisión posterior es `/revisar-codigo` y el cierre es `/session-audit verificar`.

## Antes de escribir

1. Leer el código vecino, las convenciones del proyecto y su `CLAUDE.md`. Usar lo que ya existe antes de crear algo nuevo.
2. Fijar criterios de aceptación observables (entrada concreta, salida esperada, error esperado). Sin criterio no hay forma de saber que terminó.
3. Elegir la solución más simple que los cumpla. Cambios pequeños, reversibles y verificables; no reemplazar arquitecturas ni reiniciar módulos sin evidencia.

## Principios, con criterio

SOLID, DRY, KISS, YAGNI y separación de responsabilidades son herramientas de decisión, no reglas:

- **Abstraer en la tercera repetición real**, no en la primera. Dos usos parecidos que pueden divergir son dos funciones.
- **Una interfaz con una sola implementación y sin razón de cambio previsible no se crea.** Tampoco el parámetro "por si acaso" ni la configuración que nadie pide.
- **Cohesión antes que fragmentación:** no partir una función de 40 líneas legibles en 8 de 5 líneas que obligan a saltar entre archivos.
- **Dependencias:** cada una nueva se justifica; verificar que existe con ese nombre exacto en el registro oficial (`pip index versions`, `npm view`) antes de declararla. Una dependencia sugerida por un modelo y no declarada se confirma con el usuario.
- **Fitness functions donde sea barato:** si una regla de arquitectura importa (capa A no importa capa B, ruta X exige rol), expresarla como prueba o chequeo automático y no solo como texto.
- **Harness antes que instrucciones:** lo que pueda comprobarse objetivamente va en una prueba, un hook o un gate, no solo en un texto; las instrucciones persistentes se mantienen cortas y se corrigen cuando una regla se incumple.

## Defectos típicos del código generado, que se evitan

Comentarios que repiten el código; abstracciones y funciones "genéricas" sin segundo uso; código muerto y `TODO` presentados como terminados; placeholders; valores fijos que deberían ser configuración; `except: pass` o capturas amplias que ocultan errores; lógica duplicada; pruebas que reimplementan la lógica; solución temporal entregada como definitiva; llamadas a modelos de IA sin `temperature` explícita.

## Núcleo backend que no se negocia

- Validar entradas y salidas en el borde, con tipos, rangos y tamaños; rechazar por defecto.
- Un solo estilo de error por capa; no devolver detalles internos al usuario; no fallar abierto en controles de seguridad.
- Consultas parametrizadas; ninguna construcción de SQL, comandos ni rutas por concatenación con datos externos.
- Operaciones con efecto repetible: idempotencia o clave de deduplicación; transacciones que cubren lo que debe ser atómico; migraciones reproducibles y reversibles.
- Autorización en el servidor sobre cada recurso (no solo en la interfaz); pertenencia verificada del objeto al solicitante.
- Secretos fuera del código; registros sin datos personales ni credenciales; configuración por entorno.
- **Contrato primero:** para una API o integración, definir el esquema (entradas, salidas, errores, versión) antes de implementar y probar contra él. Entregar un corte vertical mínimo de punta a punta (entrada, lógica, almacenamiento, prueba) antes de ampliar a lo ancho. Un cambio incompatible exige nueva versión.
- **Concurrencia y fallos:** el patrón "verificar y luego actuar" sobre datos compartidos se protege con restricción única, bloqueo o transacción; timeouts explícitos y reintentos con límite en llamadas externas; registros estructurados con identificador de correlación.
- **Salida de modelo y tareas programadas:** lo que un modelo de IA produce y se persiste pasa antes por una validación determinista (esquema, rangos, lista de valores prohibidos) y se guarda con la marca de su origen; una tarea programada define la métrica de efecto esperado y alerta cuando el resultado es cero.
- **Portabilidad:** sin rutas absolutas, usuarios ni dependencias del equipo del autor; todo lo que cambia por entorno es configuración.

## Pruebas que sirven

- Prueba primero cuando el comportamiento es conocido y comprobable (un contrato, un error que se reproduce): escribirla, verla fallar por la razón correcta y recién entonces implementar. Correr antes la suite existente para tener línea base. No imponer el ciclo TDD estricto sobre todo el diseño: con un agente puede multiplicar el costo sin mejorar la calidad.
- Una prueba es útil si falla cuando el comportamiento se rompe. Comprobarlo rompiendo a propósito el código y viendo que cae, o con una herramienta de mutación si el proyecto la tiene; si no cae, no prueba nada.
- Sensores y guías: las pruebas y verificaciones de contrato son los sensores, y las especificaciones y ejemplos las guías. Con un modelo económico conviene correr los sensores de forma continua; con un modelo grande basta una verificación independiente como puerta final. En ambos casos conviene invertir en especificaciones y ejemplos claros.
- Cubrir caso normal, bordes, error y autorización (usuario sin permiso, recurso de otro usuario). Pruebas de propiedades o fuzzing para parsers y validadores.
- Nunca modificar una prueba para que pase ni bajar una aserción sin explicar por qué el requisito cambió.
- Interfaces: verificar en navegador real (script `playwright` primero), no solo que compila.

## Cierre

Documentar la decisión no obvia (por qué, no qué) en el README o `docs/` del proyecto. Ejecutar las pruebas y los escáneres pertinentes (`/herramientas-seguridad`) y declarar el resultado con evidencia (`/session-audit verificar`). Si algo no pudo ejecutarse, decirlo; no declarar terminado por haber compilado.
