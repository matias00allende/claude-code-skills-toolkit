---
name: transcribir
description: >
  Invocar ANTES de procesar cualquier audio o video que haya que pasar a texto
  (archivo .mp3, .mp4, .wav, .m4a o una URL, por ejemplo de YouTube): transcribe
  con openai-whisper en local y, si la entrada es una URL, descarga antes el
  audio con yt-dlp. Disparadores: "transcribe este audio", "pasa a texto esta
  grabación", "transcribe el video de", "necesito la transcripción de", "saca
  los subtítulos de", "convierte este podcast o video a texto", el acta de una
  grabación. Solo genera la transcripción: resumir o redactar el acta es un paso
  posterior (con /redactar). No usar para documentos PDF, Word o Excel (usar
  /pdf).
model: haiku
disable-model-invocation: false
allowed-tools: Read Bash
---

# Transcribir - audio o video a texto con whisper

Transcribe: **$ARGUMENTS**

Script: `scripts/transcribir.py`, incluido en esta skill (ruta relativa a la carpeta de la skill). Motor: `openai-whisper`; requiere además `ffmpeg` y, para URLs, `yt-dlp`. Sin GPU NVIDIA whisper corre en CPU y `medium` es lento en grabaciones largas (empezar con `small` y subir si la calidad no alcanza). Con YouTube, `yt-dlp` avisa que le faltan formatos por no tener un runtime de JavaScript; el audio se descarga igual, y `--js-runtimes node` reduce el aviso. Si `import whisper` falla, no simular una transcripción: informarlo.

## Paso 1: ejecutar

```bash
# Archivo local
python scripts/transcribir.py "<ruta_archivo>" --modelo medium --idioma es

# URL: descarga el audio con yt-dlp y transcribe
python scripts/transcribir.py "<url>" --modelo medium --idioma es

# Subtítulos, o todos los formatos, en un directorio elegido
python scripts/transcribir.py "<ruta_o_url>" --formato srt --salida "<directorio>"
```

- `--modelo`: `tiny`, `base`, `small`, `medium`, `large`, `turbo`. Usar `medium` por defecto para reuniones en español; `large` solo si `medium` da un resultado pobre (más VRAM y más lento).
- `--idioma`: fijar `es` de forma explícita; la autodetección falla en audios cortos o con ruido.
- `--formato`: `txt`, `srt`, `vtt`, `json`, `all`. Usar `srt`, `vtt` o `json` cuando se vayan a citar minutos.
- `--salida`: directorio de salida; por defecto, junto al archivo de entrada.
- Traducción al inglés: el script no la expone. Si el usuario la pide, decirlo y acordar cómo hacerla; no improvisarla.

Las grabaciones largas tardan: ejecutarlas con Bash en segundo plano en vez de bloquear la conversación.

## Paso 2: verificar antes de entregar

- Confirmar que el archivo de salida existe en la ruta que imprime el script.
- Leer una muestra del inicio, del medio y del final: texto sin sentido, una frase repetida muchas veces o un idioma equivocado indican audio malo o silencio, y eso se informa; no se entrega como transcripción válida.
- Los nombres propios, siglas y cifras de una transcripción automática no son confiables: marcarlos como "por confirmar" si se van a usar en un documento formal.

## Uso posterior

- **Acta, minuta o resumen:** es redacción, no transcripción. Hacerlo en la conversación principal con `/redactar`, citando sesión y minuto de cada acuerdo (usar la salida `srt` o `json`). No atribuir frases a una persona sin que la grabación lo sustente.
- **Delegación:** ejecutar el script es mecánico y puede ir a un subagente de un modelo económico con verificación determinista (que el archivo exista y no esté vacío). La revisión del contenido y la redacción quedan en el modelo principal.

## Privacidad (sin excepciones)

Las grabaciones de reuniones, llamadas o capacitaciones pueden contener datos personales.

- Nunca copiar el contenido de una transcripción identificable a la memoria persistente del agente (`~/.claude/projects/*/memory/`) ni a registros de sesión. Si hay que registrar que se hizo, solo metadatos: fecha, tema y ruta del archivo.
- La transcripción queda en el directorio que indique el usuario; es la única copia.
- El audio y el texto no se envían a servicios externos: whisper corre en local.

## Troubleshooting

**`whisper`, `yt-dlp` o `ffmpeg` no encontrado:** verificar `pip show openai-whisper` y que `yt-dlp` y `ffmpeg` estén en el PATH. No instalar nada sin confirmar con el usuario.

**Transcripción muy lenta:** `python -c "import torch; print(torch.cuda.is_available())"`. Si responde `False` (sin GPU NVIDIA con CUDA): usar un modelo más chico o ejecutar en segundo plano. La build CUDA de torch solo aplica en un equipo con GPU NVIDIA.

**Una frase se repite en tramos cortos:** es un artefacto conocido de whisper, que empeora si se le pasa un `initial_prompt` con vocabulario genérico. No agregar ese parámetro; reportar el tramo afectado con su minuto.

**URL no soportada:** revisar `yt-dlp --list-extractors` antes de suponer un error del script.
