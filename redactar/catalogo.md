# Catálogo de patrones editoriales (resumen operativo)

La lista autoritativa de lo que detecta el linter sale de `python scripts/linter_redaccion.py reglas`. Prioridad = utilidad para revisar calidad, no probabilidad de autoría.

| Familia | IDs | Qué buscar | Corrección típica |
|---|---|---|---|
| Integridad | P11 P12 P45 P46 P47 P43 P44 | Datos o citas inventados, experiencia sintética, marcadores `[NOMBRE]`, marcadores técnicos de una herramienta de generación (P47: `utm_source=chatgpt.com`, `oaicite`, `INSERT_..._HERE`, fechas `2026-XX-XX`), residuos de chat | Verificar o retirar; completar el marcador; borrar el andamiaje |
| Evidencia | P02 P04 P05 P06 P07 P10 C01 | Atribución nebulosa, impacto sin línea base, causalidad sin diseño, certeza sin informe | Fuente, cifra, periodo, alcance; bajar el verbo |
| Inflación | P01 P03 P24 P28 C04 P08 | "Hito", "antes y después", "refleja compromiso", gerundios de cierre, verbos abstractos sin objeto | Qué cambió, cuánto, quién, cómo se mide |
| Argumento | P09 P13 P14 P15 P17 P18 P19 P20 P21 P22 P23 | "No es X sino Y", tríadas, solo conectores aditivos, equilibrio falso, cierres que repiten, no recomendar cuando se pidió | Decir Y directo; dar la relación lógica; cerrar con decisión |
| Léxico y tono | P25 P26 P27 P29 P30 P31 P32 P33 C02 C03 | Apalancar, sinergias, "juega un rol clave", elogio automático, "cabe destacar", doble incertidumbre, calcos | Verbo simple, objeto concreto, empezar por el dato |
| Ritmo y formato | P35 P36 P37 P38 P39 P40 P41 P42 | Aperturas repetidas, párrafos clonados, rayas largas, emojis en títulos, negritas en todo, listas en un correo de 4 líneas | Variar, simplificar, jerarquía real |

Los patrones sin regla automática (P02, P05, P06, P11, P18, P22, P23, P29, P37, P42, P46) requieren lectura humana: el linter solo lista DOI, URL y citas para verificar.

## Hipótesis para español profesional de Chile (no validadas estadísticamente)

Nominalizaciones ("la realización de la implementación"), verbos abstractos sin objeto, muletillas ejecutivas (hito, estratégico, ecosistema, alineamiento), falsa certeza institucional ("garantiza", "cumple íntegramente"), calcos del inglés, respuestas desproporcionadas al género (prólogo y tres subtítulos en un correo de 4 líneas), cortesía sintética. Riesgo alto de falso positivo en escritura jurídica, administrativa y de consultoría: usar `--genero administrativo` y comparar con textos del mismo sector.

## Formato de hallazgo por fragmento

```yaml
id: P04
fragmento: "Diversos especialistas coinciden en que..."
familia: evidencia
severidad_calidad: alta
efecto_en_el_lector: "No puede verificar quién lo dice ni dónde"
accion: "Citar la fuente concreta o retirar la afirmación"
indicio_autoria_ia: no_concluyente
```

## Lo que NO se debe concluir

Que una frase formal o impecable sea artificial; que añadir errores o informalidad "humanice"; que bajar los hallazgos pruebe autoría humana; que una cifra de un detector sea prueba disciplinaria; que estudios en inglés fijen porcentajes para otro idioma.
