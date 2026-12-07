# ADR-0018: Identidad visual «Dark» de ARKMAPIX en registro oscuro, con tokens CSS y fuentes autoalojadas

- **Estado:** Aceptado
- **Fecha:** 2026-12-06
- **Requerimientos relacionados:** RNF-27, RNF-28, RNF-29, S-20, S-21, S-22

## Contexto
El portal es un producto de ARKMAPIX y se llamará **Dark**. ARKMAPIX tiene un manual de identidad (sistema «Petróleo y Cobre», v2.0) en `docs/design/manual-identidad-arkmapix.html`. Ese manual:
- fija nueve colores de núcleo y cuatro de soporte; un color que no figure en él no existe;
- asigna el **registro oscuro** (fondo petróleo profundo) a producto, demos y documentación técnica, y prohíbe mezclar registros dentro de una pieza;
- define Instrument Sans (400 y 500) para leer y JetBrains Mono para medir (cifras, etiquetas);
- exige WCAG 2.1 AA, foco visible de 2 px en cobre y que el color nunca sea el único portador de significado;
- define las submarcas como *lockup*: símbolo + ARKMAPIX + filete + descriptor, sin símbolos ni colores propios.

El frontend usaba una paleta genérica azul definida a mano en `globals.css`. El manual no define colores de estado (correcto, advertencia, error) para el registro oscuro, y los de su paleta de datos (`#1D7A72`, `#A8781C`, `#A8402A`) no alcanzan 4.5:1 como texto sobre `#0A2426`.

## Decisión
- **Nombre y marca:** el portal se presenta como «Dark», con el lockup del manual: símbolo ARKMAPIX (versión negativa), «ARKMAPIX», filete de 0.5 px y «Dark» como descriptor. El título del documento es «Dark · Portal maestro de datos».
- **Registro:** todo el portal usa el registro oscuro: fondo `#0A2426`, superficies `#103235`, bordes `#1E4A4C`, texto `#F4F1EA` y `#8FA5A1`, acento `#D99A4E`.
- **Tokens:** los valores viven solo en `frontend/src/shared/design/tokens.css`, como variables CSS: paleta del manual, tokens semánticos del registro oscuro, paleta de datos y rampa secuencial. Los componentes usan los tokens semánticos y nunca valores sueltos. Una prueba unitaria verifica que `globals.css` y los componentes no contengan colores hexadecimales fuera de `tokens.css`.
- **Estados:** chip con fondo teñido del color de estado del manual (verde serie 1, ocre serie 3, rojo tierra; mezcla con la superficie), texto en hueso, borde en el color de estado y **una forma distinta por estado** (círculo, triángulo, cuadrado, anillo) además de la etiqueta. El texto cumple AA; color y forma son señales redundantes (manual §04 y §07).
- **Acciones:** botón primario en cobre claro (`#D99A4E`) con texto petróleo profundo (6.7:1); un solo botón primario por vista. Links en cobre claro. Foco: anillo de 2 px en cobre claro con 2 px de separación.
- **Tipografía:** Instrument Sans y JetBrains Mono autoalojadas con paquetes `@fontsource` (licencia OFL); solo pesos 400 y 500; cifras comparables en monoespaciada tabular; *sentence case*; versales solo en kickers mono de 11 px y en ARKMAPIX.
- **Forma:** radio de 8 px en controles y 12 px en tarjetas; bordes de 0.5–1 px; sin sombras difusas ni degradados.
- **Íconos:** el favicon (`app/icon.svg`) usa la variante de 16 px del manual (sin trayectoria) sobre petróleo.

## Consecuencias
- (+) Identidad coherente con ARKMAPIX y lista para la demo de H1; el registro oscuro es el que el manual asigna a producto.
- (+) Fuentes servidas por el propio portal: sin peticiones a Google en tiempo de ejecución ni en el build (privacidad, CSP estricta, builds sin red externa).
- (+) Cambiar la paleta se hace en un solo archivo y la prueba evita colores sueltos.
- (−) Los colores de estado teñidos son mezclas derivadas de colores del manual, no valores del manual: deben validarse con el responsable de marca (S-21).
- (−) El símbolo es la reconstrucción geométrica del manual, no el vectorial definitivo; se reemplaza cuando exista el paquete aplanado (S-22).
- (−) Los usuarios de FONCODES ven la marca del proveedor; si FONCODES exige su identidad institucional, hará falta un tema adicional y un ADR nuevo.

## Alternativas consideradas
- Registro claro (hueso): el manual lo reserva para propuestas, contratos y comité, no para producto.
- `next/font/google`: descarga las fuentes en el build desde Google; falla en builds sin acceso a internet y añade una dependencia externa al pipeline.
- Tailwind u otra librería de componentes: más dependencias para un portal con pocas pantallas; las variables CSS bastan y siguen el formato de tokens del manual (§11).
- Colores de estado de otra paleta (por ejemplo, verdes y rojos saturados): violan la regla de que un color fuera del manual no existe.
