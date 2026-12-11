# Patrones inseguros por lenguaje

Lista de búsqueda para la sección 2.3 de `/revisar-codigo`. Cada patrón es un punto de partida: se reporta solo si el código leído lo confirma.

## Python

- `subprocess` con `shell=True` y entrada del usuario: inyección de comandos.
- `eval()`, `exec()`, `pickle.loads()` con datos externos: ejecución arbitraria.
- `assert` usado para validaciones de seguridad: se desactiva con `-O`.
- SQL crudo con f-strings o concatenación en vez de parámetros: SQLi.
- `requests` con `verify=False`: desactiva la verificación TLS.
- `re.sub` con una cadena de reemplazo que puede traer backslashes (JSON, rutas Windows): interpreta `\n` y `\t`; usar una función como reemplazo.
- Caché perezoso con `""` como centinela de "no intentado": reintenta en cada llamada; usar `None`.

## JavaScript / TypeScript

- `innerHTML`, `document.write()` o `dangerouslySetInnerHTML` con datos del usuario: XSS.
- `JSON.parse()` sin `try/catch` sobre entrada de red: caída no controlada.
- `require()` o `import()` con ruta controlada por el usuario: path traversal.
- Dependencias con versiones antiguas o rangos abiertos: reportar la versión exacta encontrada.

## PowerShell

- `Invoke-Expression` con cadenas dinámicas: inyección de comandos.
- `-ExecutionPolicy Bypass` sin necesidad.
- `ConvertTo-SecureString -AsPlainText` con texto fijo en el script: secreto expuesto.
- Em dash o en dash en el script: rompen el parser.
- `ConvertFrom-Json` y `ConvertTo-Json` para editar archivos de configuración: reformatean y pueden alterar el contenido.

## Bash / Shell

- Variables sin comillas (`rm $var`): word splitting e inyección.
- `eval` con entrada del usuario.
- Permisos excesivos (`chmod 777`, scripts escribibles por todos).
- `curl ... | bash` desde fuentes no fijadas.

## Rust

- Bloques `unsafe` sin comentario que explique el invariante.
- `unwrap()` o `expect()` en rutas críticas: pánico en producción.
- Dependencias con `*` como versión.

## SQL / IaC

- Consultas con interpolación directa de variables: SQLi.
- CloudFormation: secretos como parámetros sin `NoEcho` o escritos en la plantilla en vez de `{{resolve:secretsmanager:...}}`; recursos con datos sin cifrado declarado ni `DeletionPolicy`; recursos sin la etiqueta de proyecto.
- IAM: `"*"` en `Action` o `Resource` sin justificación documentada.
- Security Groups con `0.0.0.0/0` en puertos de administración.

## Llamadas a modelos de IA

- Llamada a Bedrock (`converse`, `invoke_model`) o al SDK de Anthropic sin `temperature` explícita.
- Salida del modelo usada sin verificar: URLs, citas, cifras o nombres de paquetes.
- Entrada de terceros concatenada al prompt de sistema sin delimitar: inyección de prompt.
- Datos personales o credenciales enviados al modelo sin necesidad.
