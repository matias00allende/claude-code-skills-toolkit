---
name: stack-json
description: >
  Diseña y genera un stack AWS nuevo en CloudFormation JSON aplicando un
  conjunto de estándares probados: mínimo privilegio, Secrets Manager, WAF con
  restricción geográfica, Cognito o IdP central, etiquetado canónico de costos,
  Change Set obligatorio y despliegue por pipeline. Usar cuando el usuario diga
  "stack-json", "genera el stack", "crea el CloudFormation", "nuevo stack
  AWS", "diseña la infraestructura", "genera el IaC" o "template
  CloudFormation para". Es la capa de estándares y decisiones de diseño: para
  validar un template (cfn-lint, cfn-guard), consultar propiedades de un
  recurso o diagnosticar un stack fallido se apoya en la skill
  aws-cloudformation. No usar para CDK ni Terraform (esta skill no los cubre) ni para
  pipelines (usar aws-deployment).
model: opus
disable-model-invocation: false
allowed-tools: Read Glob Grep Write
---

Diseña y genera el stack CloudFormation JSON para: **$ARGUMENTS**

## Reparto con las skills de AWS

| Tarea | Dónde |
|---|---|
| Decisiones de diseño, estándares, estructura del template, script de Change Set | Esta skill |
| Validación (cfn-lint, cfn-guard, validación previa al despliegue), nombres y tipos de propiedades, diagnóstico de un stack fallido | `aws-cloudformation` (skills oficiales del Agent Toolkit de AWS; si no están instaladas, usar la documentación oficial de cada servicio) |
| CodePipeline V2, `buildspec.yml`, CodeBuild | `aws-deployment` |
| Lambda y API Gateway, contenedores, mensajería, alarmas | `aws-serverless`, `aws-containers`, `aws-messaging-and-streaming`, `aws-observability` |

Cuando una recomendación de esas skills choca con un estándar de esta skill, manda el estándar: JSON y no YAML ni CDK, Change Set siempre (sin modo Express ni `update-stack` directo en entornos con usuarios) y despliegue por pipeline.

## Fase 1: contexto antes de escribir

1. **Cuenta y entorno.** Confirmar cuenta, región, perfil de AWS CLI y clave de etiqueta de costos. Los valores de `reference/standards.md` son ejemplos de referencia; los de cada cuenta se preguntan, no se asumen.
2. **Stack existente.** Si el proyecto ya tiene un stack, leer su `CLAUDE.md` y el template del repositorio y modificar ese archivo. No crear un stack paralelo ni editar a partir de `get-template` (corrompe los caracteres no ASCII).
3. **Reutilizar antes de crear.** Verificar si un recurso compartido ya cumple (ACL de WAF compartida, cola de correo, rol de servicio). Un solo template activo por stack, sin copias numeradas.
4. **Lecciones.** Consultar el registro de lecciones de IaC del equipo, si existe, para los servicios involucrados.

### Patrón base

| Patrón | Servicios base |
|---|---|
| API serverless | API Gateway HTTP, Lambda, rol IAM |
| API con datos | más DynamoDB o Aurora Serverless v2 |
| API con usuarios | más Cognito (User Pool y App Client) o IdP central |
| Frontend y API | más S3, CloudFront y WAF |
| Worker por eventos | EventBridge o SQS, Lambda, DLQ |
| Contenedor persistente | ECS Fargate, ALB, ECR |

### Decisiones de diseño

- Usuarios autenticados: Cognito o el IdP central; no autenticación propia.
- Interfaz web pública: S3 privado, CloudFront y WAF con regla geográfica en prioridad 0.
- Datos personales: cifrado en reposo, PITR o respaldos, protección de borrado y retención definida.
- Valores sensibles: Secrets Manager con `{{resolve:secretsmanager:...}}`; nunca en parámetros `String` ni en variables de entorno en texto plano.
- Correo saliente: SES detrás de SQS y Lambda; no SNS directo a casillas.
- API detrás de CloudFront: proteger el origen con un Custom Origin Header secreto validado en el backend (no con una CloudFront Function). WAF regional no cubre de forma directa una HTTP API ni WebSocket: verificar el tipo de recurso asociable en la documentación vigente antes de diseñar con esa asociación.
- Red privada: `VpcConfig` solo si la función necesita recursos dentro de la VPC.
- Lambda en VPC que usa endpoints compartidos, o cambio sobre un stack compartido con otros proyectos: (1) cada endpoint de VPC admite ingreso desde el security group de la función nueva, no solo desde los ya existentes; (2) lo que el proyecto agrega a un recurso compartido es un recurso aditivo propio (importado si ya existe), sin reescribir el del otro stack; (3) no pasar `--tags` al actualizar un stack compartido; (4) probar el efecto real tras desplegar, porque un endpoint sin ingreso falla por timeout y sin error visible.
- Auditoría: log groups explícitos con retención; CloudTrail es de nivel de cuenta (confirmar que existe, no duplicarlo en el stack).

## Fase 2: estándares obligatorios

Aplicar completos los de [reference/standards.md](reference/standards.md): seguridad, resiliencia, observabilidad, etiquetado, restricciones conocidas de CloudFront y WAF, y lista de control final.

## Fase 3: template

JSON estricto: sin comentarios, y funciones intrínsecas en forma larga (`{"Ref": "X"}`, `{"Fn::GetAtt": ["X", "Arn"]}`, `{"Fn::Sub": "..."}`); las formas `!Ref` y `!Sub` son de YAML.

```json
{
  "AWSTemplateFormatVersion": "2010-09-09",
  "Description": "Proyecto - proposito del stack (solo ASCII)",
  "Parameters": {
    "AppName": { "Type": "String" },
    "Environment": { "Type": "String", "AllowedValues": ["dev", "prod"] },
    "ProjectTagValue": { "Type": "String" }
  },
  "Resources": {},
  "Outputs": {}
}
```

Orden de los recursos, por dependencia: IAM, secretos, datos, colas, Lambda, API Gateway, Cognito, S3, CloudFront, WAF y su asociación, Route53, alarmas.

- Parámetros para todo lo que cambia entre entornos; sin cuenta, región ni ARNs literales (`AWS::AccountId`, `AWS::Region`, `AWS::Partition`).
- Sin `DependsOn` cuando `Ref` o `Fn::GetAtt` ya crean la dependencia. Vigilar dependencias circulares (cfn-lint E3004).
- `Outputs` con ARN, URL e ID de lo que consumen los scripts y el pipeline.
- Límites: 500 recursos por stack (sobre eso, stacks anidados) y 51.200 bytes para `--template-body` (sobre eso, subir a S3 y usar `--template-url`).
- No inventar nombres de propiedades: ante la duda, usar el procedimiento de consulta de propiedades de `aws-cloudformation` o la documentación oficial.

## Fase 4: salida

1. **`stack-<nombre>.json`**, en el repositorio del proyecto (fuente de verdad).
2. **Validación**, con `aws-cloudformation`: cfn-lint y, si está disponible, cfn-guard. `validate-template` solo comprueba sintaxis.
3. **`stack-deploy.sh`**, que crea el Change Set y no lo ejecuta:

```bash
#!/bin/bash
set -euo pipefail
STACK_NAME="stack-<nombre>"
TEMPLATE="stack-<nombre>.json"
PROFILE="<perfil>"
REGION="<region>"
CFN_ROLE_ARN="<arn del rol de servicio de CloudFormation>"
CHANGESET="deploy-$(date +%Y%m%d-%H%M%S)"

aws cloudformation validate-template --template-body "file://$TEMPLATE" \
  --profile "$PROFILE" --region "$REGION" > /dev/null

if aws cloudformation describe-stacks --stack-name "$STACK_NAME" \
     --profile "$PROFILE" --region "$REGION" > /dev/null 2>&1; then
  TYPE=UPDATE
else
  TYPE=CREATE
fi

aws cloudformation create-change-set --stack-name "$STACK_NAME" \
  --change-set-name "$CHANGESET" --change-set-type "$TYPE" \
  --template-body "file://$TEMPLATE" --capabilities CAPABILITY_NAMED_IAM \
  --role-arn "$CFN_ROLE_ARN" --profile "$PROFILE" --region "$REGION"

aws cloudformation wait change-set-create-complete --stack-name "$STACK_NAME" \
  --change-set-name "$CHANGESET" --profile "$PROFILE" --region "$REGION"

aws cloudformation describe-change-set --stack-name "$STACK_NAME" \
  --change-set-name "$CHANGESET" --profile "$PROFILE" --region "$REGION" \
  --query 'Changes[*].ResourceChange.[Action,LogicalResourceId,ResourceType,Replacement]' \
  --output table

echo "Revisar la tabla. Para ejecutar:"
echo "aws cloudformation execute-change-set --stack-name $STACK_NAME --change-set-name $CHANGESET --profile $PROFILE --region $REGION"
```

4. **Resumen en el chat:** diagrama ASCII, recursos por tipo y nombre lógico, parámetros que el usuario debe completar, qué falta para producción y, solo si hay precios de fuente oficial, el costo estimado (si no, decir que no se estimó).

### Reglas del Change Set

- Revisarlo siempre con `describe-change-set` **sin** `--include-property-values`: ese flag puede omitir en silencio cambios de evaluación dinámica. Sirve solo para ver el detalle de un recurso ya listado.
- Rechazar `Replacement: True` en recursos con datos o compartidos (tablas, buckets, distribuciones, ACL de WAF).
- Pasar un rol de servicio con `--role-arn` en cada Change Set: con credenciales de sesión MFA, CloudFormation falla con "security token invalid" en escrituras diferidas. El rol queda fijado en el stack; no borrar un rol temporal sin re-fijar antes el permanente.
- No pasar `--tags` en un Change Set sobre un stack compartido: reetiqueta todo el stack.
- Un `CREATE` fallido deja el stack en `ROLLBACK_COMPLETE`: hay que eliminarlo antes de reintentar.
- No mezclar en un mismo Change Set cambios al rol de servicio de CloudFormation y a la política que le da permisos sobre sí mismo.
- Con un proyecto bajo CI/CD, el template entra por el repositorio y lo despliega el pipeline; este script es para el stack inicial o para infraestructura sin pipeline. Ejecutar el Change Set requiere la confirmación del usuario. No se crean repositorios ni pipelines sin esa confirmación.

## Cierre

Reflejar el stack nuevo o modificado en el README o `docs/` del proyecto (recursos, parámetros, cómo desplegar y cómo revertir) antes de dar la tarea por terminada.

## Troubleshooting

**El despliegue falla aunque el template valida:** usar el procedimiento de diagnóstico de `aws-cloudformation` (eventos de fallo del stack) y clasificar la causa como de template o de entorno (IAM, cuotas, estado de un recurso).

**Rollback por CloudFront o WAF:** revisar las restricciones conocidas en `reference/standards.md` (combinaciones de `AllowedMethods`, descripción de WAFv2, largo del comentario de una Response Headers Policy).

**Una propiedad falla en CloudFormation y se aplicó por CLI:** dejar el template con el estado deseado y documentar el drift conocido en el `CLAUDE.md` del proyecto; no reintentar el mismo Change Set sin una causa distinta.
