// Only the reviewed provincial imports qualify. Older Studyclix pages and
// unknown sources stay unbranded, including the numbered Annuities files.
function addMemoWatermark(image) {
  const path = image.getAttribute('src');
  const provincial = /^assets\/topic-practice\/[^/]+\/(?:2024-september-(?:ec|gp|kzn|wc)-p[12]|2025-september-mp-p[12]|2026-september-(?:ec-p[12]|gp-p1|kzn-p2|wc-p1))\/memos\//;
  const annuity = /^assets\/recolored\/memos\/(?:2024-september-(?:ec|gp|kzn|wc)-p1-q[67]|2025-september-mp-p1-q6|2026-september-(?:ec|gp)-p1-q[67]|wc-2026-p1-7-2)-[12]\.jpg$/;
  if (!provincial.test(path) && !annuity.test(path)) return;

  const mark = new Image();
  mark.className = 'memo-watermark';
  mark.alt = 'studybase.co.za';
  mark.src = 'assets/studybase-url.svg';
  image.after(mark);
}

// Both practice views pass the full topic, independent of the on-screen filter.
function setupQuestionPrinting(topic, entries) {
  const trigger = document.getElementById('print-page');
  trigger.disabled = !entries.length;
  trigger.setAttribute('aria-haspopup', 'dialog');
  const dialog = document.createElement('dialog');
  dialog.className = 'print-dialog';
  dialog.setAttribute('aria-labelledby', 'print-heading');
  dialog.innerHTML = `
    <header><h2 id="print-heading">Print questions</h2>
      <button class="icon-button" aria-label="Close" data-close>×</button>
    </header>
    <div data-options>
      <button class="print-choice" data-all></button>
      <button class="print-choice" data-pick>Print specific questions</button>
    </div>
    <section hidden>
      <input type="search" placeholder="Search by year, session or question…" aria-label="Search questions to print">
      <div class="print-list"></div>
      <div class="print-summary"><span aria-live="polite"></span><button data-clear>Clear selection</button></div>
    </section>
    <label class="print-memos"><input type="checkbox"> Include memos</label>
    <div role="status"></div>
    <div class="print-actions" hidden><button data-back>Back</button><button data-print>Print selected</button></div>`;
  document.body.append(dialog);
  const find = selector => dialog.querySelector(selector);
  const options = find('[data-options]');
  const picker = find('section');
  const actions = find('.print-actions');
  const search = find('[type=search]');
  const list = find('.print-list');
  const status = find('[role=status]');
  const include = find('.print-memos input');
  const all = find('[data-all]');
  const print = find('[data-print]');
  const clear = find('[data-clear]');
  all.textContent = 'Print All ' + topic + ' questions';
  const boxes = entries.map(item => {
    const row = document.createElement('label');
    const box = document.createElement('input');
    box.type = 'checkbox';
    row.append(box, item.title);
    list.append(row);
    return box;
  });

  function update() {
    const count = boxes.filter(box => box.checked).length;
    find('.print-summary span').textContent = count + ' of ' + entries.length + ' selected';
    print.disabled = clear.disabled = !count;
  }
  function showPicker(active) {
    options.hidden = active;
    actions.hidden = picker.hidden = !active;
    find('h2').textContent = active ? 'Print specific questions' : 'Print questions';
    status.textContent = '';
    if (active) (boxes.find(box => !box.parentElement.hidden) || search).focus();
    else all.focus();
  }
  search.oninput = () => {
    const query = search.value.trim().toLowerCase();
    boxes.forEach((box, i) => {
      box.parentElement.hidden = !entries[i].title.toLowerCase().includes(query);
    });
    status.textContent = boxes.every(box => box.parentElement.hidden) ? 'No matching questions' : '';
  };
  list.onchange = update;
  clear.onclick = () => {
    boxes.forEach(box => { box.checked = false; });
    update();
  };
  trigger.onclick = () => {
    dialog.showModal();
    showPicker(false);
    update();
  };
  find('[data-close]').onclick = () => dialog.close();
  find('[data-pick]').onclick = () => showPicker(true);
  find('[data-back]').onclick = () => showPicker(false);
  all.onclick = () => prepare(entries);
  print.onclick = () => prepare(entries.filter((_, i) => boxes[i].checked));

  // Use a separate print layout so search, progress and revealed memos stay intact.
  const sheet = document.createElement('div');
  sheet.className = 'print-sheet';
  // iOS can fire afterprint before AirPrint finishes rendering its preview.
  // Keep the selected pages available until the student interacts with the site again.
  function releaseSheet() {
    document.body.classList.remove('printing-questions');
    sheet.remove();
    sheet.replaceChildren();
    document.removeEventListener('pointerdown', releaseSheet, true);
    document.removeEventListener('keydown', releaseSheet, true);
  }
  let pending;
  dialog.onclose = () => {
    pending = null;
    [options, picker, actions, include].forEach(el => { el.inert = false; });
  };
  async function prepare(items) {
    const job = pending = {};
    const pages = [];
    for (const item of items) {
      function add(paths, type) {
        paths.forEach((path, index) => {
          const figure = document.createElement('figure');
          const caption = document.createElement('figcaption');
          caption.textContent = topic + ' · ' + item.title + ' · ' + type +
            (paths.length > 1 ? ' ' + (index + 1) + '/' + paths.length : '');
          const image = new Image();
          image.src = path;
          figure.append(caption, image);
          if (type === 'Memo') addMemoWatermark(image);
          pages.push(figure);
        });
      }
      add(item.questionPages, 'Question');
      if (include.checked) add(item.memoPages, 'Memo');
    }
    status.textContent = 'Preparing print…';
    [options, picker, actions, include].forEach(el => { el.inert = true; });
    try {
      await Promise.all(pages.flatMap(page => [...page.querySelectorAll('img')]).map(image => {
        return new Promise((resolve, reject) => {
          image.onload = resolve;
          image.onerror = reject;
          if (image.complete) image.naturalWidth ? resolve() : reject();
        });
      }));
    } catch {
      if (pending === job) status.textContent = 'A page failed to load. Please try again.';
      return;
    } finally {
      if (pending === job || !pending) {
        [options, picker, actions, include].forEach(el => { el.inert = false; });
      }
    }
    if (pending !== job || !dialog.open) return;
    sheet.replaceChildren(...pages);
    document.body.append(sheet);
    document.body.classList.add('printing-questions');
    dialog.close();
    // Let the browser apply the print state before taking a snapshot.
    await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    document.addEventListener('pointerdown', releaseSheet, true);
    document.addEventListener('keydown', releaseSheet, true);
    window.print();
  }
}
