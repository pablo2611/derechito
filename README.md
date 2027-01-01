# Derechito

**Fotos de tus documentos, un solo PDF.** Endereza las fotos, les quita las sombras y las junta en un PDF del tamaño que te piden. Los documentos no salen de tu aparato.

Abrir: https://pablo2611.github.io/derechito/

- Encuentra el papel en la foto; si duda, te pide revisar las esquinas.
- Junta fotos y PDF, y pone el frente y el reverso de un carné en la misma hoja.
- Ajusta la calidad para no pasar del tamaño máximo y avisa si no cabe.
- Sin cuenta, sin servidor propio, sin cookies. Una vez abierta, funciona sin conexión.

No detecta sola si una página está de lado: se gira con un botón.

## English

**Photos of your documents, one single PDF.** It straightens the photos, removes the shadows and joins them into one PDF at the size you were asked for. Documents never leave your device.

Open: https://pablo2611.github.io/derechito/en/

## Desarrollo / Development

```bash
npm install
npm run dev
npm test
```

`src/vision.js` finds and straightens the paper, `src/pdf.js` builds the PDF. `samples/` makes simulated photos with Blender and measures the detection against the known corners. All sample documents are made up.

Uses [pdf-lib](https://pdf-lib.js.org) (MIT), [PDF.js](https://mozilla.github.io/pdf.js/) (Apache-2.0) and [Atkinson Hyperlegible Next](https://www.brailleinstitute.org/freefont/) (OFL-1.1).
