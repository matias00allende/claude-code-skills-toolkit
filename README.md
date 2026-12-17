# Claude Code Skills Toolkit

Colección de [Skills de Claude Code](https://docs.claude.com/en/docs/claude-code/skills)
de uso general: planificación, depuración, revisión de código, calidad,
documentación, redacción, análisis de documentos y diseño de interfaces. Cada
skill es una carpeta autocontenida con su `SKILL.md` y, cuando aplica, uno o
dos archivos de apoyo, lista para copiar a tu directorio de skills.

Todas son de propósito general, sin dependencias de ningún contexto,
credencial ni dato de una organización específica. Están escritas en español.

## Qué es una Skill de Claude Code

Una skill es un archivo `SKILL.md` con frontmatter YAML (`name`, `description`,
`model`, `allowed-tools`) más instrucciones en Markdown. Claude Code la carga
cuando el `description` calza con lo que el usuario pide, o cuando el usuario
la invoca con `/nombre-skill`. El campo `description` lista disparadores
explícitos (frases que el usuario diría) para que la detección automática
funcione bien.

## Catálogo

### Antes y durante el desarrollo

| Skill | Modelo sugerido | Qué hace |
|---|---|---|
| [`brainstorm`](brainstorm/) | sonnet | Encuadra un problema, genera 2 a 4 opciones realmente distintas, analiza trade-offs y entrega una recomendación, sin implementar. Incluye plantilla de ADR. |
| [`premortem`](premortem/) | sonnet | Supone que un plan ya fracasó y reconstruye por qué: cadenas de eventos, supuestos ocultos, señales tempranas, plan revisado y checklist de lanzamiento. |
| [`planificar`](planificar/) | sonnet | Descompone una implementación ya decidida en tareas atómicas verificables, con orden, dependencias, reversión y aprobación antes de escribir código. |
| [`calidad-codigo`](calidad-codigo/) | sonnet | Guía la escritura de código nuevo: diseño mínimo suficiente, manejo de errores, contratos, pruebas que detectan fallos reales y los defectos típicos del código generado por IA. |
| [`depurar`](depurar/) | sonnet | Diagnóstico en 4 fases: reproducir, analizar, hipótesis falseables y fix mínimo verificado, sin saltar a soluciones. |
| [`stack-json`](stack-json/) | opus | Diseña un stack AWS en CloudFormation JSON con estándares de mínimo privilegio, secretos, WAF, etiquetado de costos y Change Set obligatorio. |

### Revisión

| Skill | Modelo sugerido | Qué hace |
|---|---|---|
| [`revisar-codigo`](revisar-codigo/) | sonnet | Revisión de seguridad, correctitud y calidad con hallazgos por severidad, evidencia en `archivo:línea` y veredicto. |
| [`auditar`](auditar/) | sonnet | Evalúa la postura de seguridad de un proyecto o sistema: identidad y acceso, secretos, red, datos, logging, IaC y dependencias. |
| [`diseno-interfaces`](diseno-interfaces/) | sonnet | Estándar para diseñar y revisar interfaces web: jerarquía, formularios, tablas, estados, accesibilidad WCAG 2.2 AA, responsive y verificación en navegador. |

### Documentos y texto

| Skill | Modelo sugerido | Qué hace |
|---|---|---|
| [`pdf`](pdf/) | haiku | Convierte PDF, DOCX, XLSX, PPTX, HTML o CSV a Markdown para analizarlo como texto, con 70 a 90 % menos tokens que la lectura por visión. Incluye script. |
| [`transcribir`](transcribir/) | haiku | Transcribe audio o video con `openai-whisper` en local; si la entrada es una URL, descarga antes el audio con `yt-dlp`. Incluye script. |
| [`doc`](doc/) | sonnet | Escribe o actualiza README y documentación técnica contrastando cada dato con el código y los recursos reales. |
| [`redactar`](redactar/) | (hereda) | Redacta o revisa cualquier texto que otra persona va a leer, sin relleno ni prosa genérica y sin perder ni inventar datos. Incluye un linter editorial con más de 40 reglas. |

### Inicio de sesión y de proyecto

| Skill | Modelo sugerido | Qué hace |
|---|---|---|
| [`arrancar`](arrancar/) | haiku | Briefing de inicio de sesión: lee la memoria persistente y las notas de trabajo y resume proyectos activos, trabajo interrumpido y pendientes. |
| [`init-proyecto`](init-proyecto/) | haiku | Crea la estructura base de un proyecto nuevo: `.claude/settings.json`, notas de trabajo, `CLAUDE.md` y su fila en el inventario de proyectos. |

## Cambios respecto de la versión anterior

Tres skills se renombraron para no chocar con comandos nativos de Claude Code
y dos pasaron a ser subcomandos de `session-audit`, que ahora vive en su
propio repo:

| Nombre anterior | Ahora |
|---|---|
| `plan` | `planificar` |
| `debug` | `depurar` |
| `review` | `revisar-codigo` |
| `verificar` | `/session-audit verificar` |
| `contexto` | `/session-audit contexto` |

Si tenías instaladas las anteriores, borra sus carpetas antes de copiar las
nuevas para que no compitan por los mismos disparadores.

## Instalación

### Como plugin

Este repo es también un marketplace de plugins de Claude Code. Desde una
sesión:

```
/plugin marketplace add matias00allende/claude-code-skills-toolkit
/plugin install skills-toolkit@matias-allende
```

Instaladas así, las skills llevan el prefijo del plugin: `/skills-toolkit:depurar`.
El mismo marketplace ofrece los demás plugins del autor; cada uno se instala
con `/plugin install <nombre>@matias-allende`:

| Plugin | Contenido | Repo |
|---|---|---|
| `skills-toolkit` | Las 15 skills de este repo | este |
| `security-skills` | 4 skills de seguridad | [`claude-code-security-skills`](https://github.com/matias00allende/claude-code-security-skills) |
| `control-escritorio` | Operación de aplicaciones de escritorio de Windows | [`control-escritorio-skill`](https://github.com/matias00allende/control-escritorio-skill) |
| `hooks-aviso` | 5 hooks de aviso, registrados al instalar | [`claude-code-hooks`](https://github.com/matias00allende/claude-code-hooks) |
| `php-patch` | Remediación de PHP en servidores Linux | [`php-patch`](https://github.com/matias00allende/php-patch) |
| `agentin` | 11 skills para contenido de LinkedIn | [`linkedin-agent-skill`](https://github.com/matias00allende/linkedin-agent-skill) |
| `consumo-bedrock` | Tablero de consumo de la sesión | [`consumo-bedrock`](https://github.com/matias00allende/consumo-bedrock) |
| `dictado` | Botón de dictado por voz con whisper local (Windows) | [`dictado-claude-code`](https://github.com/matias00allende/dictado-claude-code) |
| `session-audit` | Cierre de sesión con auditoría; skill, hook y agente | [`session-audit-skill`](https://github.com/matias00allende/session-audit-skill) |
| `finops-framework` | 3 skills y un agente de madurez FinOps | [`finops-framework-skills-agents`](https://github.com/matias00allende/finops-framework-skills-agents) |
| `presentaciones` | Crear, diseñar, editar y validar presentaciones PPTX | [`presentaciones-skill`](https://github.com/matias00allende/presentaciones-skill) |
| `video` | Producir y validar video, de la preproducción a la entrega | [`video-skill`](https://github.com/matias00allende/video-skill) |

### Por copia

Cada skill es independiente. Copia la carpeta completa de la skill que quieras
usar a tu directorio de skills de Claude Code:

```bash
# Windows (Git Bash)
cp -r nombre-skill/ "$USERPROFILE/.claude/skills/nombre-skill/"

# macOS / Linux
cp -r nombre-skill/ "$HOME/.claude/skills/nombre-skill/"
```

Claude Code detecta cualquier carpeta con un `SKILL.md` válido en ese
directorio. Si la skill no aparece, reinicia Claude Code.

`pdf`, `transcribir` y `redactar` traen un script Python en `scripts/`; las
rutas `scripts/...` de cada `SKILL.md` son relativas a la carpeta de la skill.
`pdf` requiere `markitdown`; `transcribir` requiere `openai-whisper`, `ffmpeg`
y, para URLs, `yt-dlp`; el linter de `redactar` usa solo la biblioteca
estándar. El resto son solo instrucciones y no requieren instalar nada.

## Convenciones de esta colección

- **`allowed-tools` mínimo:** cada skill declara solo las herramientas que
  necesita.
- **`model` sugerido por costo y complejidad:** las mecánicas apuntan a modelos
  económicos y las que requieren razonamiento, a modelos de mayor capacidad.
  Ajusta según los modelos disponibles en tu configuración.
- **Casos de fallo documentados:** cada `SKILL.md` incluye los fallos conocidos
  y cómo resolverlos, no solo el camino feliz.
- **Evidencia antes que afirmación:** las skills de análisis distinguen lo
  verificado de lo inferido.
- **Convenciones opcionales del espacio de trabajo:** algunas skills mencionan
  `CLAUDE.md`, `.claude/wip.md` (notas de la tarea en curso) o
  `REPOSITORY-LAYOUT.md` (inventario de proyectos). Si no existen, la skill lo
  dice y sigue con lo que haya.
- **Skills de otros repos:** varias cierran con `/session-audit verificar` o
  derivan a `/herramientas-seguridad` y `/seguridad-ia-agentes`. Son opcionales
  y están en los repos de abajo.

## Skills relacionadas, en repos separados

Las skills con muchos archivos o de un dominio específico tienen repo propio:

- [`session-audit-skill`](https://github.com/matias00allende/session-audit-skill) -
  cierre de sesión con auditoría basada en evidencia; incluye scripts, hook y
  agente auditor.
- [`control-escritorio-skill`](https://github.com/matias00allende/control-escritorio-skill) -
  operación de aplicaciones de escritorio de Windows.
- [`claude-code-security-skills`](https://github.com/matias00allende/claude-code-security-skills) -
  escáneres, TLS/SSL, seguridad de aplicaciones con IA e ingeniería reversa de
  sistemas heredados.
- [`claude-code-hooks`](https://github.com/matias00allende/claude-code-hooks) -
  hooks de aviso, entre ellos los dos que acompañan a `redactar`.
- [`finops-framework-skills-agents`](https://github.com/matias00allende/finops-framework-skills-agents) -
  evaluación de madurez FinOps.
- [`php-patch`](https://github.com/matias00allende/php-patch) - remediación de
  PHP vulnerable u obsoleto en servidores Linux.

## Autor

Matías Allende
[LinkedIn](https://www.linkedin.com/in/matiasallende/) · [GitHub](https://github.com/matias00allende)

## Licencia

MIT. Ver [LICENSE](LICENSE).
