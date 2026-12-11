#!/usr/bin/env python3
"""
linter_redaccion.py - linter editorial para texto que otra persona va a leer.

Implementa un catalogo de patrones editoriales (reglas P01 a P55) y cuatro hipotesis
para espanol (C01 a C04). La lista vigente se obtiene con el subcomando "reglas".

PRINCIPIOS (no negociables):
  - Mide CALIDAD de lectura y riesgos de integridad. NO mide ni afirma autoria
    humana o artificial. No existe puntaje de "probabilidad de IA".
  - Una senal de estilo se corrige solo si perjudica al lector; un problema
    comprobable (cifra sin respaldo, cita inexistente, marcador sin sustituir)
    pesa mas que una senal cosmetica.
  - Mejorar el estilo nunca puede perder ni inventar hechos: el subcomando
    "fidelidad" compara original y editado (cifras, fechas, citas, negaciones).
  - No sirve para "pasar detectores". Reducir hallazgos no prueba nada sobre autoria.

USO
  python linter_redaccion.py analizar ARCHIVO [--genero correo|mensaje|informe|
        presentacion|tecnico|administrativo|auto] [--formato texto|json]
        [--ignorar P16,P31] [--max 25]
  python linter_redaccion.py fidelidad ORIGINAL EDITADO [--estricto]
  python linter_redaccion.py reglas

ARCHIVO puede ser .md, .txt, .html, .eml, o .docx/.pptx/.xlsx/.pdf (se convierte con
markitdown-wrapper.py). "-" lee de la entrada estandar. Una linea con el texto
"redaccion:ok" queda excluida del analisis.

Como modulo: analizar(texto, genero="auto", ignorar=(), sin_guiones=False) y
fidelidad(original, editado).
"""
import argparse
import json
import os
import re
import statistics
import subprocess
import sys
import tempfile

EM_DASH = chr(0x2014)
EN_DASH = chr(0x2013)

SEV_ORDEN = {"critica": 0, "alta": 1, "media": 2, "baja": 3}
GENEROS = ("auto", "correo", "mensaje", "informe", "presentacion", "tecnico", "administrativo")
EXT_CONVERTIR = {".docx", ".pptx", ".xlsx", ".pdf"}
WRAPPER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "markitdown-wrapper.py")

MARCADORES_CITA = re.compile(
    r"\([A-ZÁÉÍÓÚÑ][\w\-áéíóúñ]+(?:\s+(?:et\s+al\.?|y\s+[A-ZÁÉÍÓÚÑ][\w\-áéíóúñ]+))?,?\s+\d{4}[a-z]?\)"
    r"|\[\d+(?:[,-]\s*\d+)*\]|https?://|\bdoi\b|\bseg[uú]n\s+[A-ZÁÉÍÓÚÑ]|\bfuente:",
    re.I,
)

# --------------------------------------------------------------------------
# CATALOGO DE REGLAS
# (id, familia, severidad, patron, por_que, accion, opciones)
# opciones: sin_cifra (no marcar si la oracion trae una cifra), sin_cita (no marcar si
# la oracion trae cita o enlace), min (marcar solo si hay al menos N coincidencias en
# el documento), ajustes {genero: severidad | None (suprimir)}.
# --------------------------------------------------------------------------
_R = []


def regla(rid, familia, sev, patron, por_que, accion, **opts):
    _R.append({
        "id": rid, "familia": familia, "sev": sev,
        "re": re.compile(patron, re.I | re.U),
        "por_que": por_que, "accion": accion, "opts": opts,
    })


# --- Integridad (criticas) ---
regla("P45", "integridad", "critica",
      r"\[(?:NOMBRE|INSERTAR|FUENTE|FECHA|COMPLETAR|CARGO|EMPRESA|DESTINATARIO|TODO|XXX|AQU[IÍ]|PENDIENTE)[^\]\n]{0,60}\]"
      r"|\blorem\s+ipsum\b|\bXXX+\b|\bTBD\b|\{\{[^}\n]{1,40}\}\}",
      "Marcador sin sustituir: borrador sin revisar.",
      "Completar con el dato real o eliminar el marcador antes de entregar.")
regla("P47", "integridad", "critica",
      r"utm_source=(?:chatgpt\.com|openai|claude\.ai|copilot)|contentReference\[oaicite|\boaicite:\d+|"
      r"\bINSERT_[A-Z_]{2,30}_HERE\b|\b(?:19|20)\d\d-XX-XX\b|\bturn\d+(?:search|view|news)\d+\b",
      "Marcador tecnico dejado por una herramienta de generacion (parametro de seguimiento, cita interna o fecha sin completar).",
      "Quitar el marcador y verificar la cita o el enlace en su fuente original.")
regla("P44", "residuo_chat", "critica",
      r"\bespero\s+que\s+(te|le|les|os)\s+(sirva|ayude|guste)\b|\bpuedo\s+ayud(arte|arle|arlos)\b"
      r"|\b[¿]?(quieres|quiere|deseas|desea)\s+que\s+(te|le)\s+(prepare|redacte|genere|ajuste|haga)\b"
      r"|\bclaro,?\s+aqu[ií]\s+(tienes|tiene|est[aá])\b|\baqu[ií]\s+(tienes|tiene)\s+(el|la|un|una|los|las)\b"
      r"|\bno\s+dudes?\s+en\s+(pedirme|consultarme|contactarme)\b|\bcomo\s+(un\s+)?(modelo\s+de\s+lenguaje|asistente\s+de\s+ia|ia)\b",
      "Residuo de interfaz de chatbot dentro de un documento.",
      "Eliminar la frase: el documento no debe hablar con quien lo pidio.")
regla("P43", "residuo_chat", "alta",
      r"\ba\s+continuaci[oó]n\s+(te\s+|le\s+|les\s+)?(presento|comparto|dejo|incluyo)\b"
      r"|\b(a\s+continuaci[oó]n\s+)?(encontrar[aá]s|encontrar[aá]|encuentras)\s+(un|una|el|la)\s+(documento|informe|resumen|borrador)\b"
      r"|\bhe\s+(preparado|redactado|elaborado|generado)\s+(un|una|el|la)\s+(documento|informe|resumen|borrador|correo)\b",
      "El texto habla de su propia redaccion en vez de entregar el contenido.",
      "Borrar el anuncio y partir por el contenido.",
      ajustes={"informe": "media", "administrativo": "media"})
regla("P30", "tono", "media",
      r"\b(excelente|muy\s+buena|gran|buen[ií]sima)\s+(pregunta|observaci[oó]n|punto|an[aá]lisis)\b"
      r"|\bt[uú]\s+(tienes|llevas)\s+toda\s+la\s+raz[oó]n\b|\babsolutamente\s+(brillante|correcto|cierto)\b",
      "Elogio automatico que diluye la objecion o la decision.",
      "Eliminar el elogio y responder el contenido.")

# --- Sustancia y evidencia (altas) ---
regla("P04", "evidencia", "alta",
      r"\b(diversos|numerosos|m[uú]ltiples|distintos|varios)\s+(estudios|expertos|especialistas|investigaciones|autores|analistas|organismos)\b"
      r"|\b(los\s+)?(expertos|especialistas|analistas)\s+(coinciden|destacan|señalan|advierten|sostienen|afirman)\b"
      r"|\bse\s+ha\s+(demostrado|comprobado|probado)\s+que\b"
      r"|\b(es|ha\s+sido)\s+ampliamente\s+(reconocid[oa]|aceptad[oa]|documentad[oa])\b"
      r"|\bseg[uú]n\s+(los\s+)?(expertos|especialistas)\b"
      r"|\bestudios\s+(recientes\s+)?(demuestran|indican|muestran|señalan|sugieren)\b",
      "Atribucion nebulosa: no se puede verificar quien lo dice ni donde.",
      "Citar la fuente concreta (autor, ano, documento) o retirar la afirmacion.",
      sin_cita=True)
regla("P07", "evidencia", "alta",
      r"\b(gener[oó]|genera|produjo|produce|implic[oó]|supuso|conllev[oó])\s+un[a]?\s+(cambio|impacto|avance|mejora|aumento|reducci[oó]n)\s+(significativ[oa]|sustancial|notable|importante|relevante|positivo|considerable)\b"
      r"|\bimpacto\s+(significativo|positivo|transformador|sustancial)\b"
      r"|\bmejora\s+(significativa|sustancial|notable|considerable)\b"
      r"|\bavances?\s+(significativos?|sustanciales|notables)\b",
      "Impacto declarado sin medirlo: confunde actividad con resultado.",
      "Dar la cifra, el periodo y la linea base, o decir que aun no esta medido.",
      sin_cifra=True)
regla("P10", "evidencia", "alta",
      r"\bdemuestra\s+(que|la\s+importancia|el\s+compromiso|la\s+necesidad)\b"
      r"|\bevidencia\s+(la\s+importancia|el\s+compromiso|la\s+necesidad)\b"
      r"|\bgracias\s+a\s+(esta|la)\s+(estrategia|iniciativa|implementaci[oó]n)\b"
      r"|\bse\s+debe\s+(principalmente\s+)?a\s+(la|el)\s+(estrategia|iniciativa|gesti[oó]n)\b",
      "Causalidad o demostracion afirmada sin respaldo visible.",
      "Mostrar el dato que lo sostiene o bajar el verbo a 'sugiere' / 'coincide con'.")
regla("C01", "evidencia", "media",
      r"\bcumple\s+([ií]ntegramente|totalmente|plenamente|al\s+100)\b|\basegura\s+el\s+cumplimiento\b"
      r"|\bgarantiza(ndo)?\s+(el\s+cumplimiento|la\s+seguridad|la\s+protecci[oó]n|la\s+continuidad)\b"
      r"|\b(sin\s+duda(\s+alguna)?|indudablemente|innegablemente)\b",
      "Certeza institucional sin informe, fecha ni alcance que la respalde.",
      "Indicar que lo acredita (informe, fecha, alcance) o matizar.")
regla("P12", "integridad", "media",
      r"\ben\s+nuestra\s+experiencia\b|\bhe\s+(visto|comprobado|constatado)\s+(c[oó]mo|que)\b|\bseg[uú]n\s+mi\s+experiencia\b",
      "Experiencia personal: solo vale si proviene de una vivencia real del autor.",
      "Confirmar con el autor; si no es real, eliminar.")
regla("P09", "argumento", "alta",
      r"\ba\s+pesar\s+de\s+los\s+desaf[ií]os\b|\bdesaf[ií]os\s+y\s+oportunidades\b|\boportunidades\s+y\s+desaf[ií]os\b"
      r"|\bretos\s+y\s+oportunidades\b",
      "Pros y contras genericos en lugar de riesgos concretos.",
      "Nombrar cada riesgo y cada oportunidad con su efecto.")

# --- Inflacion y significado sin mecanismo ---
regla("P01", "inflacion", "alta",
      r"\b(hito|momento|paso|avance)\s+(fundamental|trascendental|hist[oó]rico|decisivo)\b"
      r"|\bmarca(n|r|ndo)?\s+un\s+antes\s+y\s+un\s+despu[eé]s\b|\bpunto\s+de\s+inflexi[oó]n\b"
      r"|\bsin\s+precedentes\b|\b(redefine|redefinir|revoluciona|revolucionar)\b|\btrascendental(es)?\b",
      "Importancia proclamada en vez de medida.",
      "Reemplazar por que cambio, cuanto y desde cuando.")
regla("P24", "inflacion", "media",
      r"\b(subraya|pone\s+de\s+relieve|pone\s+de\s+manifiesto|refleja|evidencia|resalta)\s+(el|la|un|una)\s+(compromiso|importancia|relevancia|necesidad|car[aá]cter)\b",
      "Describe una intencion, no una accion comprobable.",
      "Nombrar la accion y su resultado.")
regla("C04", "inflacion", "media",
      r"\b(fortalecer|fortaleciendo|fortalece|impulsar|impulsando|articular|potenciar|consolidar)\s+(las\s+|los\s+|la\s+|el\s+)?"
      r"(capacidades|sinergias|el\s+ecosistema|la\s+cultura|la\s+cooperaci[oó]n|la\s+colaboraci[oó]n|la\s+gobernanza)\b",
      "Verbo abstracto sin actor, mecanismo ni indicador.",
      "Decir en quien, mediante que y como se medira.")
regla("P08", "inflacion", "media",
      r",\s+(impulsando|fomentando|fortaleciendo|promoviendo|potenciando|consolidando|garantizando|asegurando|contribuyendo|"
      r"demostrando|reflejando|evidenciando|reforzando|posicionando|destacando|subrayando)\b",
      "Gerundio de cierre que acumula efectos no demostrados.",
      "Cortar el gerundio o convertirlo en una afirmacion con dato.")
regla("P28", "inflacion", "media",
      r"\ben\s+(el|un)\s+(panorama|mundo|contexto|escenario|entorno)\s+(actual|cada\s+vez\s+m[aá]s|en\s+constante|din[aá]mico|cambiante)\b"
      r"|\ben\s+la\s+era\s+(digital|actual|de\s+la\s+informaci[oó]n)\b|\bhoy\s+m[aá]s\s+que\s+nunca\b|\bvivimos\s+en\s+(un\s+mundo|una\s+era)\b",
      "Introduccion aplicable a cualquier tema.",
      "Partir por el hecho o la decision concreta.")

# --- Argumentacion y discurso ---
regla("P13", "argumento", "alta",
      r"\bno\s+(es|son|se\s+trata\s+de|se\s+limita\s+a)\s+(solo|s[oó]lo|simplemente|[uú]nicamente|meramente|tan\s+solo)\b[^.\n]{0,100}?[;,]?\s*\b(sino|es|son)\b"
      r"|\bno\s+se\s+trata\s+(solo|s[oó]lo|simplemente|[uú]nicamente)\s+de\b[^.\n]{0,100}?\bsino\b",
      "Contraste prefabricado: opone algo que nadie planteo.",
      "Decir directamente lo que si es.")
regla("P14", "argumento", "media",
      r"\bno\s+(solo|s[oó]lo|[uú]nicamente)\b[^.\n]{0,100}?\bsino\s+(que\s+)?(tambi[eé]n|adem[aá]s)\b",
      "Estructura 'no solo X sino tambien Y' que alarga sin precisar.",
      "Usar una frase directa o lista breve.",
      min=2)
regla("P15", "ritmo", "media",
      r"\b\w+(?:ci[oó]n|dad|encia|ancia|miento|ismo|ez|aje),\s+(?:(?:la|el|las|los)\s+)?\w+(?:ci[oó]n|dad|encia|ancia|miento|ismo|ez|aje)"
      r"\s+y\s+(?:(?:la|el|las|los)\s+)?\w+(?:ci[oó]n|dad|encia|ancia|miento|ismo|ez|aje)\b",
      "Triada de abstractos: simetria retorica sin necesidad analitica.",
      "Dejar solo los terminos que se puedan sostener con evidencia.",
      min=2)
regla("P16", "metadiscurso", "media",
      r"\ben\s+(este|el\s+presente)\s+(documento|informe|art[ií]culo|correo|apartado|secci[oó]n|texto)(\s+se)?\s+(analiz|present|explor|abord|describ|expon|revis)\w*"
      r"|\b(a\s+continuaci[oó]n|en\s+las\s+siguientes\s+l[ií]neas)\s+(se\s+)?(present|analiz|expon|describ|revis)\w*"
      r"|\b(este|el\s+presente)\s+(documento|informe|correo)\s+tiene\s+(como|por)\s+(objetivo|prop[oó]sito|finalidad)\b",
      "El texto anuncia lo que va a hacer en vez de hacerlo.",
      "Empezar por el diagnostico, la decision o el pedido.",
      ajustes={"correo": "alta", "mensaje": "alta", "presentacion": "media",
               "informe": "baja", "tecnico": "baja", "administrativo": None})
regla("P19", "argumento", "media",
      r"\balgunos\s+(podr[ií]an|pensar[ií]an|dir[ií]an|argumentar[ií]an|objetar[ií]an)\b"
      r"|\b(podr[ií]a|se\s+podr[ií]a)\s+(pensarse|objetarse|argumentarse|argumentar|objetar)\s+que\b",
      "Objecion imaginaria: debate con alguien que nadie nombro.",
      "Citar la objecion real y quien la plantea, o eliminar.")
regla("P20", "argumento", "media",
      r"\ben\s+(conclusi[oó]n|resumen|definitiva|s[ií]ntesis),?\s+(este|esta|esto|lo\s+anterior|el|la)\b"
      r"|\ben\s+[uú]ltima\s+instancia\b"
      r"|\besto\s+(demuestra|evidencia|pone\s+de\s+manifiesto|subraya|resalta)\s+(la\s+importancia|que\s+es\s+fundamental)\b",
      "Cierre que repite lo dicho en vez de resolver o decidir.",
      "Cerrar con la decision, el pedido o el siguiente paso.")
regla("P21", "argumento", "media",
      r"\bel\s+futuro\s+(ya\s+)?(comenz[oó]|est[aá]\s+aqu[ií]|es\s+hoy|nos\s+espera)\b|\bun\s+viaje\s+(de|hacia)\s+(la\s+)?(transformaci[oó]n|innovaci[oó]n|madurez)\b",
      "Aforismo publicitario: sensacion de profundidad sin contenido.",
      "Eliminar o reemplazar por el hecho que se queria sugerir.")

# --- Lexico y registro ---
regla("P25", "lexico", "media",
      r"\b(apalanc(ar|ando|amiento|a)|robustecer|robustecimiento|sinergias?|poner\s+en\s+valor|puesta\s+en\s+valor)\b",
      "Lexico de prestigio que abstrae por encima del hecho.",
      "Usar el verbo y el objeto concretos (usar, reforzar, combinar, destacar).")
regla("P26", "lexico", "media",
      r"\bse\s+(erige|posiciona|consolida)\s+como\b|\bjuega\s+un\s+(rol|papel)\b"
      r"|\b(papel|rol|factor|elemento|aspecto|pieza|actor|pilar|eje|componente)\s+(clave|crucial|fundamental|estrat[eé]gico|angular|vital)\b",
      "Verbo simple reemplazado por una forma mas pesada y vaga.",
      "Usar 'es', 'tiene', 'hace' y nombrar la funcion y quien la cumple.")
regla("P27", "lexico", "media",
      r"\b(paisaje|panorama|tapiz|tejido|mosaico)\s+(complejo|din[aá]mico|cambiante|vibrante|rico|digital)\b"
      r"|\becosistema\s+(vibrante|din[aá]mico|robusto|innovador|digital|institucional)\b"
      r"|\bperspectiva\s+(hol[ií]stica|integral)\b|\benfoque\s+hol[ií]stico\b",
      "Metafora generica que no aporta modelo explicativo.",
      "Nombrar los sistemas, actores o dimensiones reales.")
regla("P31", "lexico", "media",
      r"\bcabe\s+(destacar|señalar|mencionar|resaltar|subrayar)\s+que\b"
      r"|\bes\s+(importante|relevante|fundamental|necesario)\s+(destacar|señalar|mencionar|resaltar|notar|tener\s+en\s+cuenta|considerar)\s+que\b"
      r"|\bresulta\s+(importante|fundamental|crucial|esencial|relevante)\s+(destacar|señalar|considerar)\b"
      r"|\bvale\s+la\s+pena\s+(destacar|mencionar|señalar)\b",
      "Precaucion o enfasis de relleno: el dato importa por si mismo.",
      "Empezar la oracion por el dato.")
regla("C02", "lexico", "media",
      r"\bpodr[ií]a\s+(potencialmente|eventualmente|posiblemente|quiz[aá]s?)\b|\b(potencialmente|posiblemente)\s+podr[ií]a\b",
      "Doble incertidumbre: dos matices para la misma duda.",
      "Usar un solo nivel de incertidumbre y decir de que depende.")
regla("P32", "lexico", "baja",
      r"\ben\s+t[eé]rminos\s+de\b|\ba\s+nivel\s+de\b|\brol\s+pivotal\b|\bexperiencia\s+de\s+usuario\b",
      "Calco del ingles o muletilla: reduce espontaneidad (no exclusivo de IA).",
      "Reemplazar por la preposicion o verbo simple.",
      min=3)
regla("C03", "lexico", "baja",
      r"\b(la\s+)?(realizaci[oó]n|ejecuci[oó]n|implementaci[oó]n|efectuaci[oó]n)\s+de\s+(la|el)\s+(implementaci[oó]n|ejecuci[oó]n|realizaci[oó]n|desarrollo|gesti[oó]n)\b",
      "Nominalizacion doble: oculta quien hizo que.",
      "Usar el verbo con su sujeto ('se implemento', 'el equipo implemento').",
      ajustes={"administrativo": None})

regla("P48", "ritmo", "media",
      r"\b(dicho\s+esto|dicho\s+lo\s+anterior|ahora\s+bien|en\s+este\s+sentido|por\s+otro\s+lado|por\s+otra\s+parte|"
      r"en\s+este\s+contexto|en\s+esta\s+l[ií]nea|pasemos\s+a(?:l|\s+la)?|as[ií]\s+las\s+cosas|en\s+ese\s+orden\s+de\s+ideas)\b",
      "Transiciones mecanicas: el texto avanza por formulas y no por la relacion entre las ideas.",
      "Borrar la formula o decir la relacion real (causa, contraste, consecuencia).",
      min=3)
regla("P52", "tono", "media",
      r"\bse\s+(?:procedi[oó]|procede|proceder[aá])\s+a\s+(?:la\s+)?\w+ci[oó]n\b"
      r"|\bse\s+(?:efectu[oó]|realiz[oó]|llev[oó]\s+a\s+cabo)\s+la\s+\w+ci[oó]n\s+de\b"
      r"|\bse\s+deja\s+constancia\s+de\b|\bse\s+informa\s+que\s+se\b",
      "Tono impersonal: pasiva refleja con nominalizacion; no se sabe quien hizo que.",
      "Usar el verbo con su sujeto ('revise la configuracion', 'el equipo actualizo').",
      min=2, ajustes={"administrativo": None})
regla("P53", "tono", "media",
      r"\bpor\s+medio\s+de\s+la\s+presente\b|\bjunto\s+con\s+saludar\b|\btengo\s+a\s+bien\b"
      r"|\ben\s+virtud\s+de\s+lo\s+(?:anteriormente\s+)?expuesto\b|\bponer\s+en\s+(?:su\s+)?conocimiento\b"
      r"|\bse\s+ha\s+estimado\s+pertinente\b|\bme\s+permito\s+(?:informar|señalar|solicitar|recordar)\b",
      "Formalidad artificial: formula de oficio en un texto que no la necesita.",
      "Decir el pedido o el hecho directamente.",
      ajustes={"administrativo": None})
regla("P56", "inflacion", "media",
      r"\bes\s+un\s+tema\s+(?:muy\s+)?(?:relevante|importante|complejo)\b|\ben\s+la\s+actualidad\b|\bhoy\s+en\s+d[ií]a\b"
      r"|\bexisten\s+(?:muchos|diversos|m[uú]ltiples|varios)\s+factores\b"
      r"|\bcada\s+(?:organizaci[oó]n|caso|empresa|instituci[oó]n|proyecto)\s+es\s+(?:distint[oa]|[uú]nic[oa]|diferente)\b"
      r"|\bcada\s+caso\s+en\s+particular\b|\bdepende\s+de\s+(?:muchos|diversos|m[uú]ltiples)\s+factores\b",
      "Parrafo generico: afirmaciones validas para cualquier tema, sin dato ni decision.",
      "Reemplazar por el hecho, la cifra o la decision del caso, o borrar el parrafo.",
      min=2)

# Reglas de formato por linea (se evaluan aparte)
_EMOJI_RE = re.compile(r"^\s*(?:#{1,6}\s*)?[\U0001F300-\U0001FAFF✅❌⭐⚡]")
_BOLD_RE = re.compile(r"\*\*[^*\n]{2,}\*\*")

_ADITIVO_INICIAL = re.compile(r"\s*(?:adem[aá]s|asimismo|adicionalmente|tambi[eé]n|igualmente|de\s+igual\s+(?:modo|manera|forma)|por\s+a[ñn]adidura)\b", re.I)
_ADJ_PROMO = re.compile(
    r"\b(?:robust[oa]s?|innovador(?:a|es|as)?|integral(?:es)?|eficientes?|escalables?|flexibles?|intuitiv[oa]s?|"
    r"excepcional(?:es)?|[uú]nic[oa]s?|modern[oa]s?|potentes?|vanguardista|revolucionari[oa]s?|disruptiv[oa]s?)\b", re.I)
_INTENSIF = re.compile(r"\b(?:altamente|sumamente|verdaderamente|extremadamente|incre[ií]blemente|absolutamente)\b", re.I)
_TRIADA = re.compile(r"\b[\wáéíóúñ]+,\s+[\wáéíóúñ]+\s+y\s+[\wáéíóúñ]+\s*[.;:!?]", re.I)
_REFORMULA = re.compile(
    r"\b(?:es\s+decir|o\s+sea|lo\s+cual\s+significa\s+que|en\s+otras\s+palabras|b[aá]sicamente|en\s+t[eé]rminos\s+generales|"
    r"dicho\s+de\s+otro\s+modo|para\s+que\s+se\s+entienda)\b", re.I)

ADITIVOS = re.compile(
    r"\b(adem[aá]s|asimismo|adicionalmente|por\s+otro\s+lado|por\s+otra\s+parte|igualmente|del\s+mismo\s+modo|de\s+igual\s+(forma|manera))\b", re.I)
CAUSALES = re.compile(
    r"\b(porque|por\s+lo\s+tanto|por\s+eso|por\s+esto|dado\s+que|ya\s+que|debido\s+a|en\s+consecuencia|sin\s+embargo|aunque|"
    r"a\s+menos\s+que|siempre\s+que|si\s+no|de\s+modo\s+que|por\s+consiguiente|pese\s+a)\b", re.I)
VOCAB_SATURADO = re.compile(
    r"\b(estrat[eé]gic[oa]s?|fundamental(?:es)?|crucial(?:es)?|integral(?:es)?|innovador(?:a|es|as)?|transformaci[oó]n|"
    r"transformador(?:a|es|as)?|sostenible(?:s)?|hito(?:s)?|ecosistema(?:s)?|clave(?:s)?)\b", re.I)
APERTURAS_VIGILADAS = {"esto", "este", "esta", "estos", "estas", "ello", "además", "adicionalmente", "asimismo", "también"}


# --------------------------------------------------------------------------
# Preparacion del texto
# --------------------------------------------------------------------------
def _blank(m):
    return re.sub(r"[^\n]", " ", m.group(0))


def _limpiar(texto):
    """Quita lo que no es prosa (front matter, codigo, URLs, HTML) manteniendo numeros de linea."""
    t = texto.replace("\r\n", "\n").replace("\r", "\n")
    if t.startswith("---\n"):
        fin = t.find("\n---", 4)
        if fin > 0:
            t = _blank(re.match(r"(?s).{%d}" % (fin + 4), t)) + t[fin + 4:]
    salida, en_codigo = [], False
    for linea in t.split("\n"):
        s = linea.strip()
        if s.startswith("```") or s.startswith("~~~"):
            en_codigo = not en_codigo
            salida.append(" " * len(linea))
            continue
        if en_codigo or "redaccion:ok" in linea:
            salida.append(" " * len(linea))
            continue
        salida.append(linea)
    t = "\n".join(salida)
    if re.search(r"<(?:html|body|p|div|h[1-6])\b", t, re.I):
        t = re.sub(r"(?is)<(script|style)\b.*?</\1>", _blank, t)
        t = re.sub(r"<[^>]+>", _blank, t)
    t = re.sub(r"`[^`\n]+`", _blank, t)
    t = re.sub(r"https?://\S+|www\.\S+", _blank, t)
    return t


def _sentencia(texto, s, e):
    cortes_ini = [texto.rfind(c, 0, s) for c in (".", "\n", "?", "!")]
    ini = max(cortes_ini) + 1
    cortes_fin = [i for i in (texto.find(c, e) for c in (".", "\n", "?", "!")) if i >= 0]
    fin = min(cortes_fin) + 1 if cortes_fin else len(texto)
    return texto[ini:fin]


def _fragmento(texto, s, e, margen=40):
    ini, fin = max(0, s - margen), min(len(texto), e + margen)
    frag = re.sub(r"\s+", " ", texto[ini:fin]).strip()
    return ("..." if ini > 0 else "") + frag + ("..." if fin < len(texto) else "")


def _oraciones(parrafo):
    return [x.strip() for x in re.split(r"(?<=[.!?…])\s+(?=[A-ZÁÉÍÓÚÑ¿¡\"«(\[])", parrafo) if x.strip()]


def _es_prosa(linea):
    s = linea.lstrip()
    return bool(s) and not s.startswith(("|", "#", "-", "*", ">", "```")) and not re.match(r"\d+[.)]\s", s)


def _genero_auto(texto, palabras, ext=""):
    if ext == ".eml" or palabras < 150:
        return "correo"
    return "informe"


# --------------------------------------------------------------------------
# Analisis
# --------------------------------------------------------------------------
def analizar(texto, genero="auto", ignorar=(), sin_guiones=False, ext=""):
    ignorar = {x.strip().upper() for x in ignorar if x.strip()}
    limpio = _limpiar(texto)
    palabras = len(re.findall(r"\w+", limpio))
    if genero not in GENEROS:
        genero = "auto"
    if genero == "auto":
        genero = _genero_auto(limpio, palabras, ext)

    hallazgos = []
    por_regla = {}

    def agregar(rid, familia, sev, linea, frag, por_que, accion):
        if rid in ignorar:
            return
        hallazgos.append({"id": rid, "familia": familia, "severidad": sev, "linea": linea,
                          "fragmento": frag, "por_que": por_que, "accion": accion})

    for r in _R:
        if r["id"] in ignorar:
            continue
        sev = r["sev"]
        ajustes = r["opts"].get("ajustes")
        if ajustes and genero in ajustes:
            sev = ajustes[genero]
            if sev is None:
                continue
        coincidencias = []
        for m in r["re"].finditer(limpio):
            s, e = m.span()
            sent = _sentencia(limpio, s, e)
            if r["opts"].get("sin_cifra") and re.search(r"\d", sent):
                continue
            if r["opts"].get("sin_cita") and MARCADORES_CITA.search(sent):
                continue
            coincidencias.append((s, e))
        minimo = r["opts"].get("min", 1)
        if len(coincidencias) < minimo:
            continue
        for s, e in coincidencias:
            linea = limpio.count("\n", 0, s) + 1
            agregar(r["id"], r["familia"], sev, linea, _fragmento(limpio, s, e), r["por_que"], r["accion"])

    # Guiones largos (rompen el parser de PowerShell y algunas consolas)
    if not sin_guiones and "P38" not in ignorar:
        for n, linea in enumerate(limpio.split("\n"), 1):
            if EM_DASH in linea or EN_DASH in linea:
                agregar("P38", "formato", "alta", n, re.sub(r"\s+", " ", linea.strip())[:110],
                        "Raya larga o media (U+2014/U+2013): evitarla en archivos de trabajo: usar guion simple.",
                        "Reemplazar por '-' o ':'.")

    # Formato por linea y por parrafo
    lineas = limpio.split("\n")
    for n, linea in enumerate(lineas, 1):
        if _EMOJI_RE.match(linea) and "P39" not in ignorar:
            agregar("P39", "formato", "media", n, linea.strip()[:100],
                    "Emoji o adorno al inicio de linea o titulo en un documento profesional.",
                    "Titulo sobrio que diga el contenido.")
    parrafos, actual, ini = [], [], 1
    for n, linea in enumerate(lineas + [""], 1):
        if linea.strip():
            if not actual:
                ini = n
            actual.append(linea)
        elif actual:
            parrafos.append((ini, actual))
            actual = []
    for ini, bloque in parrafos:
        texto_p = " ".join(bloque)
        npal = len(re.findall(r"\w+", texto_p))
        negritas = len(_BOLD_RE.findall(texto_p))
        if "P40" not in ignorar and negritas >= 3 and (negritas / max(npal, 1)) > 0.04 and npal >= 25:
            agregar("P40", "formato", "media", ini, texto_p[:100],
                    "Negritas en casi cada oracion: la jerarquia visual pierde sentido.",
                    "Dejar en negrita solo lo que el lector no puede perderse.")
        # Aperturas repetidas (solo prosa)
        if "P36" not in ignorar and all(_es_prosa(x) for x in bloque):
            ors = _oraciones(texto_p)
            racha, previo = 1, None
            for o in ors:
                w = (re.findall(r"[\wáéíóúñ]+", o.lower()) or [""])[0]
                if w == previo and w in APERTURAS_VIGILADAS:
                    racha += 1
                else:
                    racha = 1
                previo = w
                if racha == 3:
                    agregar("P36", "ritmo", "media", ini, texto_p[:100],
                            "Tres oraciones seguidas abren con '{}': cadencia mecanica.".format(w),
                            "Variar la construccion o fusionar las oraciones.")
                    break

        # Patrones por parrafo y por oracion (P49 a P51, P54 y P55; solo prosa)
        if all(_es_prosa(x) for x in bloque):
            ors_p = _oraciones(texto_p)
            if "P49" not in ignorar:
                ad_ini = [o for o in ors_p if _ADITIVO_INICIAL.match(o)]
                if len(ad_ini) >= 3:
                    agregar("P49", "ritmo", "media", ini, texto_p[:100],
                            "{} oraciones del parrafo abren con un conector aditivo: las ideas se apilan.".format(len(ad_ini)),
                            "Quitar el conector o decir la relacion real entre las ideas.")
            if "P50" not in ignorar:
                for o in ors_p:
                    if len(_ADJ_PROMO.findall(o)) + len(_INTENSIF.findall(o)) >= 4:
                        agregar("P50", "inflacion", "media", ini, o.strip()[:100],
                                "Adjetivacion excesiva: cuatro o mas calificativos de venta en una oracion.",
                                "Dejar el atributo que se puede demostrar y dar el dato que lo respalda.")
                        break
            if "P51" not in ignorar and len(_TRIADA.findall(texto_p)) >= 3:
                agregar("P51", "ritmo", "baja", ini, texto_p[:100],
                        "Tres o mas enumeraciones de tres terminos en un parrafo: simetria retorica.",
                        "Enumerar solo lo que se va a desarrollar, con la cantidad real de elementos.")
            if "P54" not in ignorar and len(_REFORMULA.findall(texto_p)) >= 3:
                agregar("P54", "ritmo", "media", ini, texto_p[:100],
                        "Explicacion redundante: tres o mas reformulaciones de la misma idea en un parrafo.",
                        "Decirlo una vez, con el dato o el paso concreto.")
            if "P55" not in ignorar and len(ors_p) >= 4:
                cuenta = {}
                for o in ors_p:
                    w = re.findall(r"[\wáéíóúñ]+", o.lower())
                    for tri in {" ".join(w[i:i + 3]) for i in range(len(w) - 2)}:
                        cuenta[tri] = cuenta.get(tri, 0) + 1
                rep = [t for t, c in cuenta.items() if c >= 4]
                if rep:
                    agregar("P55", "ritmo", "media", ini, texto_p[:100],
                            "Estructura repetida: '{}' aparece en cuatro o mas oraciones del parrafo.".format(sorted(rep)[0]),
                            "Fusionar en una lista o tabla, o variar la construccion.")

    # Lista excesiva en mensajes cortos
    if genero in ("correo", "mensaje") and palabras >= 30 and "P41" not in ignorar:
        no_vacias = [x for x in lineas if x.strip()]
        listas = [x for x in no_vacias if re.match(r"\s*([-*]|\d+[.)])\s", x)]
        if len(no_vacias) >= 6 and len(listas) / len(no_vacias) > 0.6:
            agregar("P41", "formato", "media", 1, "{} de {} lineas son vinetas".format(len(listas), len(no_vacias)),
                    "Mensaje corto sobre-estructurado.",
                    "Escribir en prosa corta; reservar listas para pasos o datos comparables.")

    # Metricas de documento (solo si hay volumen)
    metricas = {}
    if palabras >= 120:
        ad = len(ADITIVOS.findall(limpio))
        ca = len(CAUSALES.findall(limpio))
        metricas["conectores_aditivos"] = ad
        metricas["conectores_causales"] = ca
        if "P17" not in ignorar and ad >= 4 and ad > 2 * ca and (ad * 1000 / palabras) >= 5:
            agregar("P17", "argumento", "alta", 1, "{} conectores aditivos frente a {} causales/contrastivos".format(ad, ca),
                    "Las ideas se enumeran, pero no se relacionan (causa, prioridad, contraste).",
                    "Reemplazar 'ademas/asimismo' por la relacion real o eliminar el conector.")
        sat = {}
        for m in VOCAB_SATURADO.finditer(limpio):
            sat[m.group(0).lower()] = sat.get(m.group(0).lower(), 0) + 1
        total = sum(sat.values())
        metricas["vocabulario_vigilado"] = total
        if "P33" not in ignorar and (total * 1000 / palabras >= 8 and total >= 5 or any(v >= 4 for v in sat.values())):
            top = ", ".join("{} x{}".format(k, v) for k, v in sorted(sat.items(), key=lambda kv: -kv[1])[:4])
            agregar("P33", "lexico", "media", 1, top,
                    "Terminos de prestigio repetidos: saturan sin informar.",
                    "Dejar uno por idea y respaldarlo con un dato; 'clave' o 'integral' pueden ser exactos en su contexto.")
        longitudes = []
        for _, bloque in parrafos:
            if all(_es_prosa(x) for x in bloque):
                longitudes += [len(re.findall(r"\w+", o)) for o in _oraciones(" ".join(bloque))]
        if len(longitudes) >= 10:
            media = statistics.mean(longitudes)
            cv = statistics.pstdev(longitudes) / media if media else 0
            metricas["variacion_longitud_oraciones"] = round(cv, 2)
            if "P35" not in ignorar and cv < 0.28:
                agregar("P35", "ritmo", "baja", 1, "coeficiente de variacion {:.2f} en {} oraciones".format(cv, len(longitudes)),
                        "Longitud de oraciones muy homogenea (indicador descriptivo, no de autoria).",
                        "Alternar frases breves con una mas larga donde haya una explicacion.")

    # Elementos a verificar (nunca se verifican solos: lo hace una persona)
    verificar = {
        "dois": sorted(set(re.findall(r"\b10\.\d{4,9}/[^\s\"<>)]+", texto))),
        "urls": sorted(set(u.rstrip(".,;)") for u in re.findall(r"https?://[^\s\"<>)\]]+", texto))),
        "citas": sorted(set(re.findall(r"\([A-ZÁÉÍÓÚÑ][\w\-áéíóúñ]+(?:\s+(?:et\s+al\.?|y\s+[A-ZÁÉÍÓÚÑ][\w\-áéíóúñ]+))?,?\s+\d{4}[a-z]?\)", texto))),
        "cifras_porcentaje_o_monto": len(re.findall(r"\d[\d.,]*\s?(?:%|UF|USD|CLP|\$)", limpio)),
    }

    hallazgos.sort(key=lambda h: (SEV_ORDEN[h["severidad"]], h["linea"]))
    conteo = {s: sum(1 for h in hallazgos if h["severidad"] == s) for s in SEV_ORDEN}
    return {"genero": genero, "palabras": palabras, "conteo": conteo, "hallazgos": hallazgos,
            "metricas": metricas, "verificar": verificar}


def debe_avisar(res):
    """Umbral del hook: avisar solo si hay algo que valga la pena corregir."""
    c = res["conteo"]
    return c["critica"] >= 1 or c["alta"] >= 2 or (c["alta"] + c["media"]) >= 5


# --------------------------------------------------------------------------
# Fidelidad: que se perdio o se agrego entre original y editado
# --------------------------------------------------------------------------
_MESES = r"(?:enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|setiembre|octubre|noviembre|diciembre)"


def _norm_num(x):
    x = x.strip().lower().replace(" ", "").rstrip(".,")
    m = re.match(r"^(\d{1,3}(?:\.\d{3})+)(.*)$", x)
    if m:
        x = m.group(1).replace(".", "") + m.group(2)
    return x.replace(",", ".")


def _extraer(texto):
    t = _limpiar(texto)
    out = {}
    out["cifras"] = [_norm_num(x) for x in re.findall(r"\d[\d.,]*\s?(?:%|UF|USD|CLP)?", t)]
    out["fechas"] = [re.sub(r"\s+", " ", x.lower()) for x in re.findall(
        r"\b\d{1,2}\s+de\s+" + _MESES + r"(?:\s+de\s+\d{4})?\b|\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b|\b\d{4}-\d{2}-\d{2}\b", t, re.I)]
    out["urls"] = [u.rstrip(".,;)").lower() for u in re.findall(r"https?://[^\s\"<>)\]]+", texto)]
    out["dois"] = [d.lower() for d in re.findall(r"\b10\.\d{4,9}/[^\s\"<>)]+", texto)]
    out["correos"] = [c.lower() for c in re.findall(r"[\w.+-]+@[\w-]+\.[\w.-]+", texto)]
    out["citas"] = re.findall(r"\([A-ZÁÉÍÓÚÑ][\w\-áéíóúñ]+(?:\s+(?:et\s+al\.?|y\s+[A-ZÁÉÍÓÚÑ][\w\-áéíóúñ]+))?,?\s+\d{4}[a-z]?\)", texto)
    out["siglas"] = re.findall(r"\b[A-ZÁÉÍÓÚÑ]{2,}(?:[-/][A-Z0-9]+)*\b", t)
    entidades = []
    for p in re.split(r"\n+", t):
        for o in _oraciones(p):
            resto = o.split(" ", 1)[1] if " " in o else ""
            entidades += re.findall(r"\b[A-ZÁÉÍÓÚÑ][a-záéíóúñ]{2,}(?:\s+(?:de|del|la|los|las|y)\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+|\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)*", resto)
    out["entidades"] = entidades
    out["negaciones"] = [w.lower() for w in re.findall(r"\b(?:no|nunca|jam[aá]s|sin|ni|tampoco|nadie|ninguno|ninguna)\b", t, re.I)]
    out["modalidad"] = [w.lower() for w in re.findall(
        r"\b(?:deber[aá]n?|debe[n]?|obligatori[oa]s?|prohib\w+|podr[aá]n?|exclusivamente|solo|s[oó]lo|al\s+menos|"
        r"como\s+m[aá]ximo|m[aá]ximo|m[ií]nimo|todos|todas|siempre)\b", t, re.I)]
    return out


def _multiset_diff(a, b):
    cnt = {}
    for x in a:
        cnt[x] = cnt.get(x, 0) + 1
    for x in b:
        cnt[x] = cnt.get(x, 0) - 1
    perdidos = sorted(k for k, v in cnt.items() if v > 0)
    agregados = sorted(k for k, v in cnt.items() if v < 0)
    return perdidos, agregados


def fidelidad(original, editado):
    a, b = _extraer(original), _extraer(editado)
    res = {"categorias": {}, "criticas_con_cambio": 0}
    for cat in a:
        perdidos, agregados = _multiset_diff(a[cat], b[cat])
        res["categorias"][cat] = {"perdidos": perdidos, "agregados": agregados}
        if cat in ("cifras", "fechas", "urls", "dois", "correos", "citas") and (perdidos or agregados):
            res["criticas_con_cambio"] += len(perdidos) + len(agregados)
    return res


# --------------------------------------------------------------------------
# Entrada / salida
# --------------------------------------------------------------------------
def leer_texto(ruta):
    if ruta == "-":
        return sys.stdin.read(), ""
    ext = os.path.splitext(ruta)[1].lower()
    if ext in EXT_CONVERTIR:
        with tempfile.TemporaryDirectory() as td:
            salida = os.path.join(td, "salida.md")
            r = subprocess.run([sys.executable, WRAPPER, ruta, "--no-header", "--output", salida],
                               capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
            if not os.path.isfile(salida):
                raise RuntimeError("No se pudo convertir {}: {}".format(ruta, (r.stderr or r.stdout)[:300]))
            with open(salida, "r", encoding="utf-8", errors="replace") as f:
                return f.read(), ".md"
    with open(ruta, "r", encoding="utf-8-sig", errors="replace") as f:
        return f.read(), ext


def _imprimir_analisis(res, maximo):
    c = res["conteo"]
    print("Genero: {} | Palabras: {} | Hallazgos: {} critica, {} alta, {} media, {} baja".format(
        res["genero"], res["palabras"], c["critica"], c["alta"], c["media"], c["baja"]))
    print("Esto mide calidad de lectura e integridad. NO indica quien escribio el texto.")
    for h in res["hallazgos"][:maximo]:
        print("\n[{}] {} (linea {}, {})".format(h["id"], h["severidad"].upper(), h["linea"], h["familia"]))
        print("  Texto : {}".format(h["fragmento"]))
        print("  Motivo: {}".format(h["por_que"]))
        print("  Accion: {}".format(h["accion"]))
    if len(res["hallazgos"]) > maximo:
        print("\n... {} hallazgos mas (usar --max o --formato json).".format(len(res["hallazgos"]) - maximo))
    if res["metricas"]:
        print("\nMetricas descriptivas: " + json.dumps(res["metricas"], ensure_ascii=False))
    v = res["verificar"]
    print("\nA verificar por una persona (el linter no comprueba que existan): {} DOI, {} URL, {} citas, {} cifras con % o monto.".format(
        len(v["dois"]), len(v["urls"]), len(v["citas"]), v["cifras_porcentaje_o_monto"]))


def _imprimir_fidelidad(res):
    hay = False
    for cat, d in res["categorias"].items():
        if d["perdidos"] or d["agregados"]:
            hay = True
            print("\n[{}]".format(cat))
            if d["perdidos"]:
                print("  Perdido (estaba en el original): " + "; ".join(d["perdidos"][:15]))
            if d["agregados"]:
                print("  Agregado (no estaba en el original): " + "; ".join(d["agregados"][:15]))
    if not hay:
        print("Sin diferencias en cifras, fechas, enlaces, citas, siglas, entidades, negaciones ni modalidad.")
    print("\nHeuristica: revisar a mano cada diferencia. Un cambio puede ser legitimo; una cifra o fecha nueva es posible invencion.")


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] not in ("analizar", "fidelidad", "reglas", "-h", "--help"):
        argv.insert(0, "analizar")
    ap = argparse.ArgumentParser(description="Linter editorial de redaccion (calidad e integridad, no autoria).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("analizar")
    a.add_argument("archivo")
    a.add_argument("--genero", default="auto", choices=GENEROS)
    a.add_argument("--formato", default="texto", choices=("texto", "json"))
    a.add_argument("--ignorar", default="")
    a.add_argument("--max", type=int, default=25)
    f = sub.add_parser("fidelidad")
    f.add_argument("original")
    f.add_argument("editado")
    f.add_argument("--estricto", action="store_true", help="salir con codigo 2 si cambian cifras, fechas, enlaces o citas")
    f.add_argument("--formato", default="texto", choices=("texto", "json"))
    sub.add_parser("reglas")
    args = ap.parse_args(argv)

    if args.cmd == "reglas":
        for r in sorted(_R, key=lambda x: x["id"]):
            print("{}\t{}\t{}\t{}".format(r["id"], r["sev"], r["familia"], r["por_que"]))
        print("P17\talta\targumento\tConectores aditivos sin relacion logica (metrica de documento)")
        print("P33\tmedia\tlexico\tVocabulario de prestigio repetido (metrica de documento)")
        print("P35\tbaja\tritmo\tLongitud de oraciones homogenea (metrica de documento)")
        print("P36\tmedia\tritmo\tAperturas de oracion repetidas")
        print("P38\talta\tformato\tRaya larga o media")
        print("P39\tmedia\tformato\tEmoji o adorno en titulos")
        print("P40\tmedia\tformato\tNegritas omnipresentes")
        print("P41\tmedia\tformato\tLista excesiva en mensaje corto")
        print("P49\tmedia\tritmo\tTres o mas oraciones del parrafo abren con conector aditivo")
        print("P50\tmedia\tinflacion\tAdjetivacion excesiva: cuatro o mas calificativos de venta en una oracion")
        print("P51\tbaja\tritmo\tTres o mas enumeraciones de tres terminos en un parrafo")
        print("P54\tmedia\tritmo\tExplicacion redundante: tres o mas reformulaciones en un parrafo")
        print("P55\tmedia\tritmo\tEstructura repetida en cuatro o mas oraciones del parrafo")
        return 0
    if args.cmd == "analizar":
        texto, ext = leer_texto(args.archivo)
        res = analizar(texto, args.genero, args.ignorar.split(","), ext=ext)
        if args.formato == "json":
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            _imprimir_analisis(res, args.max)
        return 0
    o, _ = leer_texto(args.original)
    e, _ = leer_texto(args.editado)
    res = fidelidad(o, e)
    if args.formato == "json":
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        _imprimir_fidelidad(res)
    return 2 if (args.estricto and res["criticas_con_cambio"]) else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:
        sys.exit(0)
    except Exception as exc:  # error operativo, no hallazgo
        sys.stderr.write("linter_redaccion: {}\n".format(exc))
        sys.exit(1)
