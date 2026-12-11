---
name: diseno-interfaces
description: >
  Estándar de calidad para diseñar y revisar interfaces web: arquitectura de
  información, jerarquía, formularios, tablas, estados de carga, error y vacío,
  accesibilidad WCAG 2.2 AA, responsive y verificación en navegador, evitando
  la estética genérica de plantilla. Complementa al plugin frontend-design,
  que aporta la dirección estética. Usar cuando el usuario diga "diseña la
  pantalla", "mejora la interfaz", "revisa la accesibilidad", "formulario",
  "tabla de datos", "se ve genérico", "UX", "revisa el frontend". No usar para
  aplicar el manual de marca de una organización ni para decidir
  arquitectura de un backend.
argument-hint: "[pantalla, componente o proyecto]"
model: sonnet
allowed-tools: Read Glob Grep Write Edit Bash
---

# Diseño de interfaces

Objetivo: **$ARGUMENTS**.

## Precedencia (resolver antes de diseñar)

1. El `CLAUDE.md` y los documentos de diseño del proyecto mandan sobre esta skill y sobre cualquier otra skill o plugin de diseño.
2. Si la organización tiene manual de marca o sistema de diseño propio, ese manda sobre las preferencias estéticas de esta skill.
3. Esta skill fija el piso de calidad funcional y de accesibilidad; no impone una estética. Una herramienta interna de trabajo es sobria: no se parece a una landing comercial ni a un dashboard genérico.

## Proceso

1. Nombrar quién usa la pantalla, qué tarea hace y con qué frecuencia. Diseñar el flujo de trabajo antes que el aspecto.
2. Definir la dirección visual en una frase y sostenerla: una o dos familias tipográficas con jerarquía clara, paleta contenida con tokens (colores, espacios, tipografía) en un solo lugar, un único momento de énfasis. Reutilizar componentes existentes del proyecto antes de crear otros.
3. Construir, verificar en navegador real (script `playwright` primero; MCP solo como último recurso) en escritorio y móvil, con teclado solamente, y con zoom al 200 %. Evidencia visual mínima: un script de Playwright que genere capturas en 375, 768 y 1280 px e informe desborde horizontal, errores de consola y el tamaño en px del texto más chico que se dibuja; abrir las capturas con Read y mirarlas antes de afirmar que la pantalla está bien.

## Piso funcional

- **Jerarquía:** un título de página, secciones con encabezados reales y orden de lectura coherente con el visual. La acción principal se distingue de las secundarias.
- **Formularios:** etiqueta visible por campo, no solo placeholder; ayuda y formato esperado antes del error; mensajes de error junto al campo, específicos y con salida; no vaciar lo ingresado al fallar; tipos y `autocomplete` correctos.
- **Tablas y datos:** columnas alineadas por tipo de dato (números a la derecha), orden y filtros solo si el usuario los necesita, paginación o virtualización para listas largas, identificador estable en cada fila.
- **Estados:** cada vista define cargando, vacío (con la acción siguiente), error (con reintento) y éxito. Acciones destructivas piden confirmación que nombra lo que se afectará.
- **Texto:** claro, en el idioma del usuario, sin etiquetas ni textos redundantes.
- **Rendimiento:** apuntar a los umbrales "buenos" de Core Web Vitals en el percentil 75 (LCP hasta 2,5 s, INP hasta 200 ms, CLS hasta 0,1); imágenes con dimensiones declaradas y carga diferida bajo el pliegue; nada que bloquee el primer render sin necesidad. Medir con el navegador, no suponer.

## Gráficos y visualización de datos

La forma, el color y las marcas los decide la skill de visualización de datos que se use (por ejemplo `dataviz`, incluida en Claude Code); este piso se aplica encima. Un gráfico se lee en teléfono: en 390 px ningún texto (etiquetas, valores, ejes) queda bajo 11 px reales. Un SVG con `viewBox` fijo se achica entero, texto incluido; en pantalla angosta hay que reorganizar (barras horizontales con la etiqueta sobre la barra, menos marcas en el eje, tamaños en px que no escalan) o dar una vista alternativa. Comprobarlo con capturas a 390 y 1280 px midiendo el tamaño real de cada texto, y corregir antes de entregar.

## Accesibilidad (WCAG 2.2, nivel AA)

Contraste de texto 4,5:1 (3:1 para texto grande y componentes); todo operable con teclado, foco visible y sin trampas; objetivos táctiles de al menos 24x24 px; nombres accesibles en controles, `alt` en imágenes informativas; estructura semántica nativa antes que ARIA; no transmitir información solo por color; reflujo sin scroll horizontal a 320 px. Recomendado, aunque no sea exigencia AA: respetar `prefers-reduced-motion` con una alternativa que conserve el cambio de estado (no basta apagar todo el movimiento si con eso se pierde la señal de que algo ocurrió). Al informar una prueba táctil o de pantalla pequeña, decir qué produjo la evidencia (viewport emulado, toque sintetizado o dispositivo físico) y qué quedó sin probar. Verificar con el navegador y revisión manual; las herramientas automáticas detectan solo una parte.

## Señales de interfaz genérica a corregir

Gradientes y vidrio sin función, tarjetas anidadas por defecto, radios y sombras uniformes, íconos decorativos, animaciones sin propósito, espacio vacío excesivo, insignias que no informan, cifras de relleno. No están prohibidos: lo que se evita es usarlos sin una razón funcional o de marca.

## Cierre

Capturas o evidencia de la verificación en navegador, lista de lo que no se pudo probar (lectores de pantalla, dispositivos) y decisiones de diseño que se apartan del sistema existente, con su razón.
