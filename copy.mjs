// Fonts and character maps that some PDFs need
import { cpSync } from 'node:fs'; for (const d of ['cmaps', 'standard_fonts', 'wasm']) cpSync(`node_modules/pdfjs-dist/${d}`, `public/pdfjs/${d}`, { recursive: true });
