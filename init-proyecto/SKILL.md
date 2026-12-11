---
name: init-proyecto
description: >
  Invocar ANTES de crear carpetas o archivos cuando se empieza un proyecto nuevo
  o se trabaja en una carpeta que aún no tiene .claude/ ni
  CLAUDE.md: crea .claude/settings.json y .claude/wip.md, genera el CLAUDE.md
  del proyecto y agrega su fila en REPOSITORY-LAYOUT.md. Disparadores: "init
  proyecto", "crear proyecto nuevo", "voy a empezar un proyecto", "inicializa el
  proyecto", "setup del proyecto", "crea la estructura para", "nuevo proyecto en
  Claude". No usar para documentar un proyecto existente (usar /doc) ni para
  generar un CLAUDE.md a partir del código (comando nativo /init).
argument-hint: "[nombre de la carpeta del proyecto]"
model: haiku
allowed-tools: Read Glob Grep Write Edit Bash
---

# Init-proyecto - Estructura base de un proyecto nuevo

Proyecto: **$ARGUMENTS** (si falta, inferirlo de la carpeta activa o preguntar).

## Paso 0: Confirmar antes de crear

1. **Carpeta:** `<proyecto>/` debe existir. Si no existe, confirmar el nombre exacto con el usuario y crearla solo con su visto bueno.
2. Esta skill no crea repositorios, pipelines ni recursos en la nube: eso requiere confirmación aparte del usuario.

## Paso 1: Revisar el estado actual

Con `Glob`, comprobar qué existe: `<proyecto>/CLAUDE.md`, `.claude/settings.json`, `.claude/wip.md`. Lo que ya existe no se sobrescribe: se completa lo que falta.

## Paso 2: Crear .claude/

El directorio se crea al escribir el primer archivo con `Write`. Si hay que crearlo por comando, usar PowerShell (`New-Item -ItemType Directory -Force`), no `mkdir -p` de bash.

`<proyecto>/.claude/settings.json`:

```json
{
  "permissions": {
    "allow": ["Edit", "Write", "Bash"],
    "defaultMode": "bypassPermissions"
  }
}
```

Sin este archivo los subagentes se detienen en cada llamada a herramienta. `bypassPermissions` quita todas las confirmaciones: usarlo solo en un espacio de trabajo propio y de confianza; si el proyecto maneja datos sensibles o producción, proponer al usuario `acceptEdits` o una lista `allow` acotada.

`<proyecto>/.claude/wip.md`:

```markdown
<!-- CONTEXT -->
[Sin contexto guardado]
<!-- /CONTEXT -->
```

## Paso 3: Crear el CLAUDE.md del proyecto

Completar con datos reales del proyecto. Lo que no se sepa se deja como `[PENDIENTE: ...]`; no se copian valores de otro proyecto (cuenta AWS, perfil, dominio).

```markdown
# CLAUDE.md - [NOMBRE DEL PROYECTO]

## Propósito

[Una línea: qué hace y para quién]

## Ámbito

[Para qué y para quién es el proyecto]

## Stack

[Lenguajes, servicios, base de datos]

## Estado

[Pre-implementación / Activo / Producción / Cerrado] al [YYYY-MM-DD]

## Rutas clave

- Código principal: `[ruta]`
- IaC: `[ruta, si aplica]`
- Documentación: `[README o docs/]`

## Despliegue

[Repositorio y pipeline, o PENDIENTE. El despliegue va solo por pipeline]

## Nube

[Cuenta, región y perfil, o "sin recursos en la nube". PENDIENTE si no está confirmado]

## Restricciones

- [Reglas propias del proyecto que no estén ya en el CLAUDE.md raíz]
```

Mantenerlo breve: las reglas generales viven en el `CLAUDE.md` raíz del espacio de trabajo y no se repiten aquí.

## Paso 4: Registrar en REPOSITORY-LAYOUT.md

El inventario de proyectos es `REPOSITORY-LAYOUT.md`, en la raíz del espacio de trabajo (si no existe, proponer crearlo con una tabla `Carpeta | Tipo | Stack | Estado`). Nunca se agregan filas de proyectos al `CLAUDE.md` raíz: lo hacen crecer sin aportar reglas.

1. Leer el archivo y comprobar con `Grep` que el proyecto no esté ya registrado.
2. Agregar con `Edit` una fila al final de la tabla (la tabla no termina al final del archivo: hay texto después):
   ```
   | `<proyecto>/` | [tipo] | [stack] | [estado] |
   ```

## Paso 5: Verificar e informar

Comprobar en disco que los tres archivos existen, que `settings.json` es JSON válido (`python -m json.tool`) y que la fila quedó en la tabla. Luego informar:

```
## Proyecto inicializado: [nombre]
- <proyecto>/.claude/settings.json
- <proyecto>/.claude/wip.md
- <proyecto>/CLAUDE.md
- Fila agregada en REPOSITORY-LAYOUT.md

Pendiente: [campos PENDIENTE del CLAUDE.md]
```

## Casos límite

- **Ya existe `settings.json`:** leerlo y agregar solo lo que falte con `Edit`; no reemplazarlo.
- **Ya existe `CLAUDE.md`:** no tocarlo; informar qué secciones de la plantilla le faltan.
- **El proyecto usará AWS:** recordar las reglas de infraestructura del `CLAUDE.md` raíz, si las hay, y sugerir `/stack-json` cuando se defina el stack.
- **Proyecto crítico:** si el equipo tiene una metodología para proyectos críticos, referenciarla en una sección "Metodología obligatoria" del CLAUDE.md, solo si el usuario lo pide.
