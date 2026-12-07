# Diseño de Dark

- `manual-identidad-arkmapix.html`: manual de identidad de ARKMAPIX v2.0 (sistema «Petróleo y Cobre»). Es la fuente de verdad de colores, tipografía, marca y voz.
- Implementación en el frontend (ADR-0018):
  - `frontend/src/shared/design/tokens.css`: paleta del manual, tokens semánticos del registro oscuro, paleta de datos y tipografía. Ningún otro archivo define colores; `tokens.test.ts` lo verifica.
  - `frontend/src/shared/brand/`: símbolo ARKMAPIX (versión negativa), lockup «ARKMAPIX | Dark» y textos de marca.
  - `frontend/src/app/icon.svg`: favicon con la variante de 16 px.

Reglas que más se rompen (resumen del manual):
- Registro oscuro en todo el producto; no se mezcla con el claro dentro de una pantalla.
- Cobre claro solo para acciones: un botón primario por vista; links de tabla en hueso.
- Texto pequeño nunca en `#B87333` ni `#6E8480`: usar los tokens `--accent` y `--text-muted`.
- Estados con texto, forma y color (S-21); el color nunca va solo.
- Instrument Sans y JetBrains Mono, pesos 400 y 500; cifras, fechas y duraciones en mono tabular (clase `figure`).
- *Sentence case*; versales solo en kickers mono y en ARKMAPIX.
