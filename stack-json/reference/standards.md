# Estándares obligatorios para stacks CloudFormation JSON

Origen: estándares y lecciones de operación real de stacks en AWS. Los valores marcados "ejemplo" son de referencia; en cada cuenta se confirman con el usuario.

## Seguridad

- **IAM de mínimo privilegio:** acciones y recursos acotados. Un `"Resource": "*"` solo cuando el servicio no admite ARN, y se justifica en el README del stack (JSON no admite comentarios). Una ManagedPolicy tiene un límite duro de 6.144 caracteres: consolidar statements o repartir entre políticas.
- **Secretos:** Secrets Manager y `{{resolve:secretsmanager:...}}`. Nunca en parámetros `String`, en variables de entorno en texto plano ni en el repositorio.
- **Cifrado:** en tránsito (TLS en todos los endpoints) y en reposo (`aws:kms` o `AES256` en S3, DynamoDB, Aurora, SQS).
- **S3:** `PublicAccessBlockConfiguration` con los cuatro valores en `true`, `BucketEncryption` y `VersioningConfiguration`. Una regla de lifecycle de versiones no actuales sin versionado activo es una regla huérfana.
- **Autenticación:** Cognito o el IdP central.
- **Logs:** log groups creados en el template con retención explícita (90 días como mínimo); no dejar que Lambda los cree sin retención.

### WAF con restricción geográfica

Todo WebACL (scope `CLOUDFRONT` o `REGIONAL`) lleva en prioridad 0 una regla que bloquea los países fuera del alcance real del servicio. Una excepción (por ejemplo, un servicio externo que llama de vuelta) se resuelve con una regla Allow por IP en una prioridad anterior y se documenta. Ejemplo para un servicio cuyo alcance es un solo país (Chile):

```json
{
  "Name": "BlockNonChile",
  "Priority": 0,
  "Action": { "Block": {} },
  "Statement": {
    "NotStatement": {
      "Statement": {
        "GeoMatchStatement": { "CountryCodes": ["CL"] }
      }
    }
  },
  "VisibilityConfig": {
    "SampledRequestsEnabled": true,
    "CloudWatchMetricsEnabled": true,
    "MetricName": "BlockNonChile"
  }
}
```

La lista de países se define con el usuario según dónde están los usuarios reales del servicio; si el servicio es global, la regla no aplica y se deja constancia.

- Un WebACL de scope `CLOUDFRONT` se crea en `us-east-1`.
- Una ACL compartida nueva, o una regla gestionada nueva, parte en modo Count, se mide y después pasa a Block junto con su alarma.
- La `Description` de WAFv2 no admite paréntesis.

## Resiliencia

- DynamoDB: `PointInTimeRecoveryEnabled: true` y `DeletionProtectionEnabled: true`.
- Aurora: `DeletionProtection: true` y `BackupRetentionPeriod` de 7 días como mínimo.
- Recursos con datos (DynamoDB, Aurora, S3 con datos): `DeletionPolicy: Retain` y `UpdateReplacePolicy: Retain`.
- Lambda: `ReservedConcurrentExecutions` si hay riesgo de desborde; DLQ en los consumidores asíncronos.
- Código Lambda: clave S3 versionada por commit (con una clave fija CloudFormation no detecta el cambio) y dependencias con versión exacta.
- Infraestructura temporal (evento de pocos días): diseñar el teardown desde el inicio, sin `Retain` innecesarios y con runbook de eliminación.

## Observabilidad

- Alarmas de CloudWatch para errores de Lambda, 5xx de API Gateway y DLQ no vacía.
- Notificación de alarmas a casillas de correo: SNS hacia Lambda y la cola de correo, no SNS directo.

## Etiquetado de costos

Una sola clave de proyecto, canónica y con la misma capitalización en todos los recursos y stacks. No mezclar variantes (`Project`, `Proyecto`, `proyecto`): fragmentan Cost Explorer y pueden pisarse en silencio. Ejemplo: clave canónica `Proyecto`. Si un recurso ya usa otra variante por diseño, agregar la canónica en paralelo.

```json
"Tags": [
  { "Key": "Proyecto", "Value": { "Ref": "ProjectTagValue" } },
  { "Key": "Environment", "Value": { "Ref": "Environment" } },
  { "Key": "ManagedBy", "Value": "CloudFormation" }
]
```

- Las etiquetas van en la propiedad `Tags` de cada recurso del template, no en scripts externos.
- Los cost allocation tags no separan el gasto de invocaciones de modelos de IA: para eso se usa una identidad IAM por herramienta y los logs de invocación.

## Restricciones conocidas (causaron rollbacks reales)

- `AllowedMethods` de CloudFront admite solo tres combinaciones: GET y HEAD; esas más OPTIONS; o los siete métodos.
- El `Comment` de una Response Headers Policy tiene un máximo de 128 caracteres.
- Usar solo ASCII en los campos `Description`.
- En API Gateway HTTP con rutas explícitas, cada endpoint nuevo necesita su `Route` en el template.
- Un GSI de DynamoDB no permite cambiar su proyección: se crea uno nuevo con otro nombre.
- `AWS::CodeCommit::Repository` no admite importación de recursos.
- Importar recursos existentes: un Change Set de tipo IMPORT con la configuración viva exacta y `Retain`, y un segundo Change Set con las correcciones.

## Lista de control antes de entregar

- [ ] JSON válido, sin comentarios ni formas cortas de YAML.
- [ ] Sin cuenta, región ni ARNs literales.
- [ ] Parámetros para todo lo que cambia entre entornos; ningún secreto en parámetros.
- [ ] `DeletionPolicy` y `UpdateReplacePolicy` en `Retain` en los recursos con datos.
- [ ] WAF asociado al recurso correcto, con la regla geográfica en prioridad 0 o su excepción documentada.
- [ ] Log groups con retención y alarmas mínimas.
- [ ] Clave de etiqueta canónica en todos los recursos.
- [ ] Sin `DependsOn` innecesarios ni dependencias circulares.
- [ ] `Outputs` completos para scripts y pipeline.
- [ ] cfn-lint sin errores (vía `aws-cloudformation`).
- [ ] Change Set revisado sin `--include-property-values` y sin reemplazos en recursos críticos.
