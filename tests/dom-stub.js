/**
 * A very small stand-in for the browser API that `atlas/panel.js` uses.
 *
 * It is deliberately not a general DOM implementation: only `createElement`,
 * `querySelector`, `append`, `replaceChildren`, `hidden`, `textContent`,
 * `className`, `setAttribute` and `onclick` are modelled, because that is the
 * whole surface the panel builder touches. Anything wider would be a DOM
 * emulator to maintain.
 */
export function installDom(ids = ['#details']) {
  const created = [];

  class StubElement {
    constructor(tag) {
      this.tagName = String(tag).toUpperCase();
      this.children = [];
      this.attributes = new Map();
      this.textContent = '';
      this.className = '';
      this.hidden = false;
      this.onclick = null;
      created.push(this);
    }
    setAttribute(name, value) { this.attributes.set(name, String(value)); }
    getAttribute(name) { return this.attributes.has(name) ? this.attributes.get(name) : null; }
    append(...nodes) { this.children.push(...nodes); }
    replaceChildren(...nodes) { this.children = [...nodes]; }
    click() { if (typeof this.onclick === 'function') this.onclick(); }
    get text() { return this.textContent; }
  }

  const byId = new Map();
  for (const id of ids) byId.set(id, new StubElement('div'));

  const stub = {
    createElement: tag => new StubElement(tag),
    querySelector: selector => byId.get(selector) ?? null,
  };
  const previous = globalThis.document;
  globalThis.document = stub;
  return {
    document: stub,
    byId,
    created,
    StubElement,
    restore() {
      if (previous === undefined) delete globalThis.document;
      else globalThis.document = previous;
    },
  };
}
