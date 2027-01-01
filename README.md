# Derechito

**Fotos de tus documentos, un solo PDF.** Endereza las fotos, les quita las sombras y las junta en un PDF del tamaño que te piden. Los documentos no salen de tu aparato.

Abrir: https://pablo2611.github.io/derechito/

- Escáner en vivo: la cámara encuentra la hoja, la sigue y dispara sola cuando está quieta.
- También encuentra el papel en tus fotos; si duda, te pide revisar las esquinas.
- Marca de uso: escribe encima de cada página para qué es la copia.
- Ves tus propias hojas en 3D, sobre un escritorio de noche, mientras se enderezan y se limpian.
- Recorte de foto de siempre: marco con esquinas y lados, medidas fijas (Carta, A4, carné), enderezar y deshacer. Mientras la página se rehace, una tijera 3D corta por ese marco.
- Copia un trozo de una página a otra.
- Guía en la propia página, ayuda del paso en el que estás y documentos inventados para practicar.
- Coloca recortes, fotos y texto sobre cualquier hoja. Las fotos van al hueco libre y el texto se alinea con las líneas.
- Lee el texto (OCR) en el propio aparato, para copiarlo o para que se pueda buscar en el PDF.
- Música y sonido de papel, solo si los activas.
- Junta fotos y PDF, y pone el frente y el reverso de un carné en la misma hoja.
- Ajusta la calidad para no pasar del tamaño máximo y avisa si no cabe.
- Sin cuenta, sin servidor propio, sin cookies. Una vez abierta, funciona sin conexión; el lector de texto se descarga (unos 5 MB) la primera vez que se usa.

No detecta sola si una página está de lado: se gira con un botón.

## English

**Photos of your documents, one single PDF.** It straightens the photos, removes the shadows and joins them into one PDF at the size you were asked for. Documents never leave your device.

Open: https://pablo2611.github.io/derechito/en/

The live scanner finds and follows the page and shoots by itself. A purpose mark can be written across every page, so a copy is hard to reuse elsewhere. Your own sheets are shown in 3D while they are straightened and cleaned.

Cropping works as in any photo app: a frame with corners and sides, fixed shapes, straightening and undo; 3D scissors cut along it while the page is made again. There is a guide, help for the step you are on, and made-up documents to practise with. Pieces, photos and text can be placed on any page. Text is read on the device (OCR), to copy it or to make the PDF searchable; the reader, about 5 MB, is downloaded the first time it is used.

## Desarrollo / Development

```bash
npm install
npm run dev
npm test
```

| Part | Made with |
|---|---|
| `engine/` finds, follows, flattens and cleans the page | Rust, no dependencies, compiled to WebAssembly (170 KB) |
| `src/desk.js` the desk with your sheets, lit live | Three.js |
| `src/scissors.js` scissors and paper that opens along the crop | Three.js |
| `src/crop.js`, `src/ocr.js`, `src/place.js`, `src/studio.js` cropping, reading, placing and the page editor | Tesseract (WebAssembly), JavaScript |
| `samples/room.py` desk, leather pad, lamp and objects, with their light worked out beforehand | Blender (Cycles) |
| `src/camera.js`, `src/pdf.js` scanner and PDF | JavaScript |
| Build, tests and film | Node.js |

The compiled engine is included. To rebuild it: `node engine/build.mjs` (needs Rust with the `wasm32-unknown-unknown` target). There is no server on purpose: one would mean uploading the documents.

`samples/` also makes simulated photos with Blender and measures the detection against the known corners. All sample documents are made up.

Uses [pdf-lib](https://pdf-lib.js.org) (MIT), [PDF.js](https://mozilla.github.io/pdf.js/) (Apache-2.0), [Tesseract.js](https://github.com/naptha/tesseract.js) (Apache-2.0), [Three.js](https://threejs.org) (MIT), [Anybody](https://github.com/Etcetera-Type-Co/Anybody) and [Instrument Sans](https://github.com/Instrument/instrument-sans) (OFL-1.1). The music, the walnut picture and the voice in the video were generated with Artlist; they are not covered by the MIT licence.
