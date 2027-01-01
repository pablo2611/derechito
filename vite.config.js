export default { base: './', build: { target: 'es2022', chunkSizeWarningLimit: 1500, rollupOptions: { input: ['index.html', 'en/index.html'] } }, worker: { format: 'es' } };
