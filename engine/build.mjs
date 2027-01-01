// Compiles the engine for the browser: node engine/build.mjs
import { execFileSync } from 'node:child_process'; import { copyFileSync, statSync } from 'node:fs'; import { homedir } from 'node:os'; import { join } from 'node:path';
execFileSync('cargo', ['build', '--release', '--target', 'wasm32-unknown-unknown', '--manifest-path', 'engine/Cargo.toml'], { stdio: 'inherit', env: { ...process.env, PATH: join(homedir(), '.cargo/bin') + (process.platform === 'win32' ? ';' : ':') + process.env.PATH } });
copyFileSync('engine/target/wasm32-unknown-unknown/release/derechito_engine.wasm', 'src/engine.wasm'); console.log('engine.wasm', statSync('src/engine.wasm').size, 'bytes');
