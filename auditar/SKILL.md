---
name: auditar
description: >
  Invocar ANTES de responder o de leer archivos cuando se pida evaluar qué tan
  seguro está un proyecto, sistema o componente, aunque no se diga "auditar":
  fija el método y el formato de los hallazgos. Cubre identidad y acceso,
  secretos, red y exposición, datos, logging, IaC y dependencias; entrega
  hallazgos priorizados con severidad, evidencia, impacto y recomendación.
  Disparadores: "auditar", "audit", "hallazgos de seguridad", "revisar
  seguridad", "análisis de vulnerabilidades", "busca vulnerabilidades en", "qué
  tan seguro está", "compliance", "CIS", "NIST". Para una auditoría exhaustiva
  con artefactos en disco delega en un subagente dedicado. No usar para
  revisión de calidad de código (usar /revisar-codigo) ni para riesgos de un
  plan (usar /premortem).
argument-hint: "[proyecto, sistema o componente]"
model: sonnet
allowed-tools: Read Glob Grep
---

# Auditar - Postura de seguridad

Objetivo: **$ARGUMENTS**

La auditoría es de solo lectura: no modifica infraestructura, no elimina recursos, no rota credenciales, no ejecuta pruebas intrusivas y no lee el valor de ningún secreto.

## Paso 0 - Alcance y modo

1. Confirmar el perímetro: qué proyecto, qué archivos y qué recursos. Si el nombre no corresponde a una carpeta, pedir la ruta.
2. Confirmar los accesos: se usan solo la cuenta y las credenciales autorizadas para esta auditoría.
3. Elegir el modo:
   - **Acotada (por defecto):** un proyecto o componente, en esta conversación, con los pasos de esta skill.
   - **Exhaustiva:** varias fases, recolección en la nube y artefactos persistidos (inventarios, hallazgos, plan de remediación, backup y rollback). Lanzar un subagente de solo lectura con `model: sonnet` y un prompt autocontenido: proyecto, ruta absoluta, cuenta y perfil de nube autorizados, restricciones y qué debe devolver. Es costosa: proponerla y ejecutarla solo si el usuario la pide. Al terminar, cruzar el informe del agente con hechos ya verificados antes de presentarlo.
4. Si el destinatario es un auditor externo, usar el formato de evidencia sin juicio (ver Paso 3).

## Paso 1 - Reconocimiento

Leer directamente lo que esté en disco; pedir al usuario solo lo que no se pueda localizar.

1. Tipo de sistema: Lambda, contenedor, EC2, aplicación web, script, IaC, servidor on-prem.
2. `CLAUDE.md` y documentación del proyecto, plantillas de IaC, puntos de entrada, manifiestos de dependencias, configuración de ejemplo (`.env.example`; el `.env` real no se copia al informe).
3. Hallazgos previos: `docs/SEGURIDAD_HALLAZGOS.md` o equivalente.
4. Para dominios públicos, sugerir `/ssllabs`; para el detalle del código, `/revisar-codigo`.

## Paso 2 - Análisis por dominio

Revisar lo que aplique al tipo de sistema:

- **Credenciales y secretos:** valores en código o configuración versionada; parámetros de CloudFormation sin `NoEcho`; secretos fuera de Secrets Manager.
- **Identidad y acceso:** políticas IAM con comodines o administrativas; recursos sin autenticación; MFA ausente en operaciones críticas; cuentas de servicio con privilegios de más.
- **Red y exposición:** Security Groups abiertos a `0.0.0.0/0`; puertos innecesarios; TLS ausente u obsoleto; buckets o endpoints públicos no intencionales; WAF y restricción geográfica cuando correspondan.
- **Datos:** cifrado en tránsito y en reposo; datos personales sin enmascarar; retención y eliminación; transferencias a terceros.
- **Aplicación:** validación de entrada; manejo de errores que filtra información; dependencias con vulnerabilidades conocidas (indicar versión y fuente del aviso).
- **CI/CD y cadena de suministro:** despliegues fuera de pipeline; permisos del rol de build; dependencias sin fijar.
- **Observabilidad:** logging de acciones críticas; retención; alertas ante eventos de seguridad.
- **Resiliencia:** respaldos, recuperación probada, `DeletionPolicy`.
- **IA, si el sistema usa modelos:** guardrails; datos enviados al modelo; inyección de prompt; trazabilidad de las llamadas.

Marcos de referencia según pertinencia: ISO/IEC 27001 y 27002, NIST CSF, CIS Controls, OWASP, MITRE ATT&CK, AWS Well-Architected (pilar de seguridad). Citar el control solo cuando el hallazgo corresponde de verdad.

## Paso 3 - Hallazgos

```
[ID] SEVERIDAD - Título
Evidencia: [archivo:línea, recurso o salida de comando, con fecha]
Impacto: [qué puede ocurrir]
Causa: [confirmada / hipótesis]
Recomendación: [acción concreta]
Responsable sugerido: [rol o equipo, si se conoce]
Marco: [control, si corresponde]
Estado: Nuevo / Conocido (ref) / Corregido desde la auditoría anterior
Base: Verificado / Inferido
```

Severidades: CRÍTICO, ALTO, MEDIO, BAJO, INFORMATIVO.

Reglas de evidencia:

- Todo hallazgo tiene evidencia observable. Sin evidencia no es hallazgo: va en una sección aparte de "riesgos potenciales por verificar".
- Las buenas prácticas sin desviación observada van como "Recomendado", fuera del conteo.
- Un hallazgo previo no se repite como abierto por figurar en un documento: contrastarlo con el código y el recurso actuales. La ficha puede estar desactualizada en ambos sentidos.
- En el informe los secretos se citan por ubicación, con el valor enmascarado.
- **Formato para auditor externo:** solo hechos con fuente, fecha y comando por cada control; sin etiquetas de cumplimiento, semáforos ni sección de brechas. El auditor aplica su criterio.

## Paso 4 - Resumen ejecutivo

1. Conteo por severidad, obtenido de la lista de hallazgos.
2. Las 3 acciones más urgentes.
3. Cambios respecto de la auditoría anterior: nuevos, corregidos, persistentes.
4. Cobertura: qué se revisó, qué no y por qué (bloqueado por herramienta o por entorno).
5. Riesgo residual estimado (ALTO, MEDIO o BAJO) con su fundamento.

Si el usuario pide guardar el resultado, el destino es `docs/SEGURIDAD_HALLAZGOS.md` del proyecto, agregando una entrada con fecha en vez de reescribir el historial. Las remediaciones no se ejecutan desde esta skill: pasan por `/planificar`.

## Casos límite

- **Binarios o archivos de estado (`.tfstate`):** analizar por referencia; no volcar su contenido.
- **Sin acceso a la cuenta o al servidor:** auditar lo que hay en disco y declarar la cobertura parcial; no inferir el estado real de la nube.
- **Servidores:** inspección de solo lectura por el canal ya autorizado; no copiar scripts al servidor ni cambiar configuración.
- **Hallazgo crítico con explotación en curso o datos expuestos:** detener la auditoría y avisar al usuario de inmediato; pasa a ser respuesta a incidente.
