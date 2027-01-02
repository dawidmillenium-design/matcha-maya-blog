/* Optional progressive filtering: without JavaScript every directory link remains visible. */
(() => {
  'use strict';
  const normalize = text => text.normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim();
  document.querySelectorAll('.mm-filter[data-target]').forEach(panel => {
    const list = document.getElementById(panel.dataset.target);
    const input = panel.querySelector('input');
    const clear = panel.querySelector('button');
    const status = panel.querySelector('[role="status"]');
    const empty = document.getElementById(panel.dataset.empty);
    if (!list || !input || !clear || !status || !empty) return;
    const entries = Array.from(list.children).filter(item => item.matches('a[href],li'));
    if (!entries.length) return;
    const names = entries.map(item => normalize(item.textContent));
    const noun = panel.dataset.noun || 'results';
    const filter = () => {
      const terms = normalize(input.value).split(' ').filter(Boolean);
      let shown = 0;
      entries.forEach((item,i) => {
        const match = terms.every(term => names[i].includes(term));
        item.hidden = !match;
        if (match) shown += 1;
      });
      status.textContent = `${shown} of ${entries.length} ${noun}`;
      empty.hidden = shown !== 0;
      clear.disabled = input.value.length === 0;
    };
    input.addEventListener('input',filter);
    clear.addEventListener('click',() => {input.value='';filter();input.focus();});
    input.addEventListener('keydown',event => {
      if(event.key==='Escape' && input.value){event.preventDefault();input.value='';filter();}
    });
    panel.hidden = false;
    filter();
  });
})();
