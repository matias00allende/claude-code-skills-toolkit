---
name: depurar
description: >
  Invocar ANTES de proponer una causa o un arreglo cuando algo falla, está lento
  o se comporta de forma inesperada (código, scripts, servidores, sistemas): el
  diagnóstico va en 4 fases (reproducir, analizar, hipótesis falseables, fix
  mínimo verificado), sin saltar a soluciones. Disparadores: "debug", "depurar",
  "no funciona", "hay un error", "falla", "bug", "está lento", "causa raíz",
  "qué está pasando", "por qué falla", "investiga el error", "diagnostica",
  "troubleshoot". No usar para revisar código sin un fallo concreto (usar
  /revisar-codigo) ni para auditar seguridad (usar /auditar).
argument-hint: "[síntoma o mensaje de error]"
model: sonnet
allowed-tools: Read Glob Grep Bash
---

# Depurar - Diagnóstico sistemático

Síntoma: **$ARGUMENTS**

Las 4 fases van en orden y cada una deja un entregable. El diagnóstico es de solo lectura: no se modifica producción, no se rotan credenciales y no se reintentan autenticaciones para probar (los reintentos bloquean cuentas).

## Fase 1 - Reproducir

Leer directamente el log, el código y la configuración involucrados. Pedir al usuario solo lo que no está al alcance: el mensaje exacto que vio, cuándo empezó, qué cambió.

1. Qué se esperaba y qué se observa.
2. En qué condiciones ocurre: siempre, a veces, con ciertos datos, en un solo entorno.
3. Cuándo empezó y qué cambió antes (despliegue, dependencia, configuración, datos, credenciales).
4. En logs, buscar el primer error, no el último síntoma. En un stack trace, ubicar la excepción original y el primer frame de código propio.
5. Reproducir de forma determinista con el caso más pequeño posible. Si no se logra, decirlo: todo lo que siga es hipótesis.

```
Síntoma: [qué pasa exactamente]
Condición: [cuándo ocurre]
Error exacto: [mensaje o stack trace literal, sin parafrasear]
Cambio previo: [qué cambió, o "no identificado"]
Reproducción: [comando o pasos] / No reproducido
```

## Fase 2 - Analizar

1. Leer solo la ruta de ejecución que falla, no todo el proyecto.
2. Identificar componentes: entrada, dependencias, servicios externos.
3. Contrastar con los patrones frecuentes:
   - valores nulos o no definidos; tipos o formatos inesperados;
   - asincronía: `await` faltante, condición de carrera, callback que no se llama;
   - alcance de variables: variable pisada en un loop o closure;
   - codificación: bytes frente a texto, UTF-8 frente a cp1252, BOM, em dash en scripts PowerShell;
   - permisos: IAM, sistema de archivos, red;
   - configuración: variable de entorno ausente o distinta entre entornos;
   - dependencias: versión incompatible o módulo no instalado;
   - estado externo: servicio caído, API que cambió, token o sesión MFA expirados;
   - caché con datos viejos;
   - diferencia entre el mock y el entorno real.
4. Verificar cada supuesto con datos: leer la configuración real, ejecutar la consulta real, revisar el log real. "Debería estar configurado así" no es análisis.

## Fase 3 - Hipótesis

Máximo 3, ordenadas de más a menos probable. Cada una es falseable: existe un comando o lectura que la confirma o la descarta.

```
H1: [causa específica] - [evidencia a favor] - Prueba: [comando o lectura]
H2: ...
H3: ...
```

Señales que reorientan el análisis:

- Solo en producción: diferencias de configuración, datos o red entre entornos.
- Intermitente: condición de carrera, timeout, dependencia de red o reloj.
- Apareció sin cambios de código: dependencias, infraestructura, datos externos o credenciales vencidas.
- El stack trace termina en una librería de terceros: revisar primero los argumentos que se le pasan.
- Hay infraestructura intermedia (CDN, proxy, WAF): reproducir sin ella para aislar la capa.

## Fase 4 - Fix y verificación

1. Aplicar el cambio mínimo que resuelve la hipótesis confirmada. Leer la sección exacta antes de editar.
2. Ejecutar la misma reproducción de la Fase 1 antes y después del fix. Un despliegue exitoso o un código de estado distinto no prueban que funcione.
3. Si no resuelve: revertir ese fix y pasar a la siguiente hipótesis. Nunca acumular fixes de varias hipótesis.
4. Revisar la ruta de código adyacente por efectos secundarios y buscar el mismo patrón en el resto del proyecto.
5. Cerrar con `/session-audit verificar` y actualizar la documentación del proyecto (sección de troubleshooting).

```
## Depuración completada
Problema: [descripción]
Causa raíz: [hipótesis confirmada, con evidencia]
Fix: [archivo:línea - cambio]
Verificación: [comando ejecutado y resultado]
Estado: VERIFICADO / PLAUSIBLE (no reproducido) / NO RESUELTO
Lección: [patrón a evitar, si aplica]
```

Si el fix no se pudo probar con una reproducción, el estado es PLAUSIBLE, no resuelto.

## Qué no hacer

- Probar fixes al azar.
- Declarar resuelto sin ejecutar la verificación.
- Confundir el síntoma con la causa: donde aparece el error no es necesariamente donde está el bug.
- Modificar producción para probar una hipótesis.

## Casos límite

- **No reproducible localmente:** comparar entornos con datos concretos (variables, versiones, red, datos reales frente a datos de prueba); no asumir que son iguales.
- **Varios fixes simultáneos hicieron desaparecer el problema:** está enmascarado. Revertir uno a uno hasta identificar el necesario y retirar el resto.
- **Tres hipótesis descartadas o el diagnóstico no converge:** detenerse, resumir lo descartado con su evidencia y fijar con el usuario un criterio de corte o un cambio de enfoque antes de seguir.
- **El problema es de la propia sesión de Claude Code** (hooks, permisos, MCP): el comando nativo de registro de depuración se llama igual que esta skill; indicar al usuario `claude --debug` o revisar `~/.claude/debug/`.
