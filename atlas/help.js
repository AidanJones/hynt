// Native dialogs provide focus containment, Escape and return to the opener.
export function bindHelp({onOpen, onStart}) {
  const open = id => {
    if (document.querySelector('dialog[open]')) return;
    onOpen();
    document.getElementById(id).showModal();
  };
  document.querySelectorAll('[data-open-guide]').forEach(button => {
    button.addEventListener('click', () => open(button.dataset.openGuide));
  });
  document.querySelectorAll('[data-close-guide]').forEach(button => {
    button.addEventListener('click', () => button.closest('dialog').close());
  });
  document.getElementById('help-start').addEventListener('click', () => {
    document.getElementById('help').close();
    onStart();
    if (document.getElementById('map-controls').hidden) document.getElementById('controls-toggle').click();
    document.getElementById('technology-package').focus();
  });
  document.addEventListener('keydown', event => {
    if (event.key !== '?' || event.repeat || event.ctrlKey || event.metaKey || event.altKey) return;
    if (event.target.closest?.('input, textarea, select, [contenteditable]:not([contenteditable="false"])')) return;
    if (document.querySelector('dialog[open]')) return;
    event.preventDefault();
    open('help');
  });
}
