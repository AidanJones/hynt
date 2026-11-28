/**
 * ESLint flat config for the atlas.
 *
 * The rule set is deliberately small and concerned with mistakes rather than
 * taste: an undefined name, an unused binding, a duplicate key, a fallthrough.
 * The viewer is hand-written and its style is deliberate, so the rules that
 * would rewrite it are not selected.
 *
 * The published atlas has no runtime dependencies. This file and the
 * devDependencies in package.json are for the checks in CI only.
 */

const browserGlobals = {
  Blob: 'readonly',
  CompressionStream: 'readonly',
  CustomEvent: 'readonly',
  DOMParser: 'readonly',
  DecompressionStream: 'readonly',
  Element: 'readonly',
  Event: 'readonly',
  Headers: 'readonly',
  HTMLElement: 'readonly',
  Image: 'readonly',
  IntersectionObserver: 'readonly',
  MutationObserver: 'readonly',
  Node: 'readonly',
  OffscreenCanvas: 'readonly',
  Request: 'readonly',
  ResizeObserver: 'readonly',
  Response: 'readonly',
  TextDecoder: 'readonly',
  TextEncoder: 'readonly',
  URL: 'readonly',
  URLSearchParams: 'readonly',
  Worker: 'readonly',
  alert: 'readonly',
  cancelAnimationFrame: 'readonly',
  clearInterval: 'readonly',
  clearTimeout: 'readonly',
  confirm: 'readonly',
  console: 'readonly',
  crypto: 'readonly',
  devicePixelRatio: 'readonly',
  document: 'readonly',
  fetch: 'readonly',
  history: 'readonly',
  localStorage: 'readonly',
  location: 'readonly',
  maplibregl: 'readonly',
  matchMedia: 'readonly',
  navigator: 'readonly',
  performance: 'readonly',
  queueMicrotask: 'readonly',
  requestAnimationFrame: 'readonly',
  screen: 'readonly',
  self: 'readonly',
  sessionStorage: 'readonly',
  setInterval: 'readonly',
  setTimeout: 'readonly',
  structuredClone: 'readonly',
  window: 'readonly',
};

const nodeGlobals = {
  Buffer: 'readonly',
  process: 'readonly',
};

export default [
  {
    // Nothing here is ours to lint: the vendored MapLibre bundle, the
    // installed packages and the Python environment's own scripts.
    ignores: [
      'node_modules/**',
      '.venv/**',
      '.tools/**',
      'atlas/vendor/**',
      'test-results/**',
    ],
  },
  {
    files: ['atlas/**/*.js'],
    languageOptions: {
      ecmaVersion: 2024,
      sourceType: 'module',
      globals: browserGlobals,
    },
    rules: {
      'no-async-promise-executor': 'error',
      'no-cond-assign': 'error',
      'no-constant-condition': 'error',
      'no-debugger': 'error',
      'no-dupe-args': 'error',
      'no-dupe-class-members': 'error',
      'no-dupe-else-if': 'error',
      'no-dupe-keys': 'error',
      'no-duplicate-case': 'error',
      'no-empty': ['error', {allowEmptyCatch: true}],
      'no-fallthrough': 'error',
      'no-func-assign': 'error',
      'no-irregular-whitespace': 'error',
      'no-obj-calls': 'error',
      'no-self-assign': 'error',
      'no-setter-return': 'error',
      'no-sparse-arrays': 'error',
      'no-template-curly-in-string': 'error',
      'no-undef': 'error',
      'no-unmodified-loop-condition': 'error',
      'no-unreachable': 'error',
      'no-unsafe-finally': 'error',
      'no-unsafe-negation': 'error',
      'no-unsafe-optional-chaining': 'error',
      'no-unused-vars': ['error', {args: 'none', varsIgnorePattern: '^_'}],
      'use-isnan': 'error',
      'valid-typeof': 'error',
    },
  },
  {
    files: ['tests/**/*.js'],
    languageOptions: {
      ecmaVersion: 2024,
      sourceType: 'module',
      globals: {...browserGlobals, ...nodeGlobals},
    },
    rules: {
      'no-async-promise-executor': 'error',
      'no-constant-condition': 'error',
      'no-dupe-keys': 'error',
      'no-duplicate-case': 'error',
      'no-empty': ['error', {allowEmptyCatch: true}],
      'no-fallthrough': 'error',
      'no-irregular-whitespace': 'error',
      'no-self-assign': 'error',
      'no-sparse-arrays': 'error',
      'no-undef': 'error',
      'no-unreachable': 'error',
      'no-unsafe-negation': 'error',
      'no-unused-vars': ['error', {args: 'none', varsIgnorePattern: '^_'}],
      'use-isnan': 'error',
      'valid-typeof': 'error',
    },
  },
];
