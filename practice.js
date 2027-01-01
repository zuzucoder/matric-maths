(() => {
  const questionRecords = new Map((window.ANNUITIES_QUESTION_DATA || []).map((question) => [question.title, question.pages]));
  if (!questionRecords.size) throw new Error('Annuities question crops are missing. Rebuild the question assets first.');
  const entries = [
    ['2025 - November - Paper 1 - Question 7 - Part 7.2', ['m01-01.jpg', 'm01-02.jpg'], 4, 4],
    ['2025 - November - Paper 1 - Question 7 - Part 7.3', ['m02-01.jpg', 'm02-02.jpg', 'm02-03.jpg'], 9, 9],
    ['2025 - May/June - Paper 1 - Question 7 - Part 7.2', ['m03-01.jpg', 'm03-02.jpg'], 5, 5],
    ['2025 - May/June - Paper 1 - Question 7 - Part 7.3', ['m04-01.jpg', 'm04-02.jpg'], 6, 6],
    ['2024 - November - Paper 1 - Question 7 - Part 7.3', ['m05-01.jpg', 'm05-02.jpg', 'm05-03.jpg', 'm05-04.jpg'], 9, 9],
    ['2024 - May/June - Paper 1 - Question 7 - Part 7.2', ['m06-01.jpg'], 4, 4],
    ['2024 - May/June - Paper 1 - Question 7 - Part 7.3', ['m07-01.jpg'], 6, 6],
    ['2023 - November - Paper 1 - Question 6 - Part 6.2', ['m08-01.jpg'], 6, 6],
    ['2023 - November - Paper 1 - Question 6 - Part 6.3', ['m09-01.jpg', 'm09-02.jpg'], 5, 5],
    ['2023 - May/June - Paper 1 - Question 6', ['m10-01.jpg', 'm10-02.jpg', 'm10-03.jpg'], 13, 13],
    ['2022 - May/June - Paper 1 - Question 7 - Part 7.2', ['m11-01.jpg', 'm11-02.jpg'], 11, 11],
    ['2022 - November - Paper 1 - Question 6 - Part 6.2 - 6.3', ['m12-01.jpg', 'm12-02.jpg'], 10, 10],
    ['2021 - May/June - Paper 1 - Question 7 - Part 7.2', ['m13-01.jpg', 'm13-02.jpg'], 9, 9],
    ['2021 - November - Paper 1 - Question 8 - Part 8.3', ['m14-01.jpg', 'm14-02.jpg', 'm14-03.jpg'], 9, 9],
    ['2020 - November - Paper 1 - Question 6 - Part 6.1', ['m15-01.jpg'], 6, 6],
    ['2020 - November - Paper 1 - Question 6 - Part 6.3', ['m16-01.jpg', 'm16-02.jpg'], 7, 7],
    ['2019 - May/June - Paper 1 - Question 6 - Part 6.2', ['m17-01.jpg', 'm17-02.jpg', 'm17-03.jpg'], 9, 9],
    ['2019 - November - Paper 1 - Question 6 - Part 6.2', ['m18-01.jpg', 'm18-02.jpg', 'm18-03.jpg', 'm18-04.jpg'], 9, 9],
    ["2026 - September (Western Cape) - Paper 1 - Question 7 - Part 7.2",["wc-2026-p1-7-2-1.jpg","wc-2026-p1-7-2-2.jpg"],9,9],
    ["2026 - September (Gauteng) - Paper 1 - Question 6 - Part 6.2",["2026-september-gp-p1-q6-1.jpg","2026-september-gp-p1-q6-2.jpg"],10,10],
    ["2025 - September (Mpumalanga) - Paper 1 - Question 6 - Part 6.2-6.3",["2025-september-mp-p1-q6-1.jpg","2025-september-mp-p1-q6-2.jpg"],15,15],
    ["2026 - September (Eastern Cape) - Paper 1 - Question 6 - Part 6.2-6.3",["2026-september-ec-p1-q6-1.jpg","2026-september-ec-p1-q6-2.jpg"],10,10],
    ["2024 - September (Eastern Cape) - Paper 1 - Question 7 - Part 7.2-7.3",["2024-september-ec-p1-q7-1.jpg","2024-september-ec-p1-q7-2.jpg"],13,13],
    ["2024 - September (Western Cape) - Paper 1 - Question 6 - Part 6.3",["2024-september-wc-p1-q6-1.jpg","2024-september-wc-p1-q6-2.jpg"],7,7],
    ["2024 - September (Gauteng) - Paper 1 - Question 7 - Part 7.2",["2024-september-gp-p1-q7-1.jpg","2024-september-gp-p1-q7-2.jpg"],10,10],
    ["2024 - September (KwaZulu-Natal) - Paper 1 - Question 6 - Part 6.2-6.3",["2024-september-kzn-p1-q6-1.jpg","2024-september-kzn-p1-q6-2.jpg"],11,11]
  ].map(([title, memos, questionMarks, memoMarks], index) => {
    const questionPages = questionRecords.get(title);
    if (!questionPages?.length) throw new Error(`Missing source crop for ${title}`);
    return { id: index + 1, title, questionPages, memos, questionMarks, memoMarks };
  });

  // Keep existing progress IDs stable while showing the newest paper first.
  entries.sort((a, b) => Number(b.title.slice(0, 4)) - Number(a.title.slice(0, 4)));

  const completed = new Set(JSON.parse(localStorage.getItem('maths-annuities-complete') || '[]'));
  const saved = new Set(JSON.parse(localStorage.getItem('maths-annuities-saved') || '[]'));
  let confirmedId = null;
  const cards = document.getElementById('cards');
  const escapeHtml = (value) => String(value).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const bookmarkIcon = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 4.8A1.8 1.8 0 0 1 7.8 3h8.4A1.8 1.8 0 0 1 18 4.8V21l-6-4-6 4z"/></svg>';
  const memoIcon = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13.5 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h7M13 3v5h5M8 12h7M8 15h5M15.5 18l2 2 4-5"/></svg>';
  function render() {
    const query = document.getElementById('search').value.trim().toLowerCase();
    const visible = entries.filter((item) => item.title.toLowerCase().includes(query));
    cards.innerHTML = visible.map((item) => `<article class="question-card" id="question-${item.id}">
      <header class="question-head"><div><h2>${escapeHtml(item.title)}</h2></div><div class="question-actions"><button class="status-button${completed.has(item.id) ? ' done' : ''}${confirmedId === item.id ? ' confirm-pulse' : ''}" type="button" data-complete="${item.id}" aria-pressed="${completed.has(item.id)}">${completed.has(item.id) ? '✓ Done' : 'Mark as done'}</button><button class="icon-button bookmark${saved.has(item.id) ? ' saved' : ''}" type="button" data-save="${item.id}" aria-label="${saved.has(item.id) ? 'Remove bookmark' : 'Bookmark question'}" aria-pressed="${saved.has(item.id)}">${bookmarkIcon}</button></div></header>
      <div class="question-paper"><span class="exam-tag">DBE · NSC</span>${item.questionPages.map((page, pageIndex) => `<figure class="question-page"><img class="question-image" src="${escapeHtml(page)}" alt="${escapeHtml(item.title)} question, page ${pageIndex + 1} of ${item.questionPages.length}" loading="lazy">${item.questionPages.length > 1 ? `<figcaption>Question page ${pageIndex + 1} of ${item.questionPages.length}</figcaption>` : ''}</figure>`).join('')}</div>
      <div class="question-footer"><button class="show-memo" type="button" data-memo="${item.id}" aria-expanded="false">${memoIcon}<span>Show memo</span><span class="chevron">⌄</span></button></div>
      <section class="memo-wrap" id="memo-${item.id}" hidden><div class="memo-reveal"><div class="memo-pages" aria-label="Memo solution pages">${item.memos.map((page, pageIndex) => `<figure class="memo-page"><img src="assets/recolored/memos/${page}" alt="${escapeHtml(item.title)} memo, page ${pageIndex + 1} of ${item.memos.length}" loading="lazy">${item.memos.length > 1 ? `<figcaption>Memo page ${pageIndex + 1} of ${item.memos.length}</figcaption>` : ''}</figure>`).join('')}</div></div></section>
    </article>`).join('');
    document.getElementById('empty').hidden = visible.length > 0;
    updateProgress();
  }
  function updateProgress() {
    const count = completed.size;
    document.getElementById('progress-count').textContent = `${count} of ${entries.length} complete`;
    document.getElementById('progress-bar').style.width = `${count / entries.length * 100}%`;
  }
  function setMemo(id, show) {
    const panel = document.getElementById(`memo-${id}`);
    const card = document.getElementById(`question-${id}`);
    if (show) {
      panel.hidden = false;
      requestAnimationFrame(() => panel.classList.add('is-open'));
    } else {
      panel.classList.remove('is-open');
      window.setTimeout(() => { if (!panel.classList.contains('is-open')) panel.hidden = true; }, matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 380);
    }
    card.querySelectorAll(`[data-memo="${id}"]`).forEach((button) => {
      button.setAttribute('aria-expanded', String(show));
      button.querySelector('span:not(.chevron)').textContent = show ? 'Hide memo' : 'Show memo';
      button.querySelector('.chevron').textContent = show ? '⌃' : '⌄';
    });
  }
  cards.addEventListener('click', (event) => {
    const memoButton = event.target.closest('[data-memo]');
    if (memoButton) {
      const id = Number(memoButton.dataset.memo);
      setMemo(id, document.getElementById(`memo-${id}`).hidden);
      return;
    }
    const completeButton = event.target.closest('[data-complete]');
    if (completeButton) {
      const id = Number(completeButton.dataset.complete);
      const isCompleting = !completed.has(id);
      if (isCompleting) { completed.add(id); confirmedId = id; }
      else { completed.delete(id); confirmedId = null; }
      localStorage.setItem('maths-annuities-complete', JSON.stringify([...completed]));
      render();
      if (isCompleting) window.setTimeout(() => { if (confirmedId === id) confirmedId = null; }, 620);
      return;
    }
    const saveButton = event.target.closest('[data-save]');
    if (saveButton) {
      const id = Number(saveButton.dataset.save);
      saved.has(id) ? saved.delete(id) : saved.add(id);
      localStorage.setItem('maths-annuities-saved', JSON.stringify([...saved]));
      render();
    }
  });
  document.getElementById('search').addEventListener('input', render);
  document.getElementById('print-page').addEventListener('click', async (event) => {
    const button = event.currentTarget;
    if (button.disabled) return;
    const panels = [...cards.querySelectorAll('.memo-wrap')].map((panel) => ({ panel, hidden: panel.hidden, open: panel.classList.contains('is-open') }));
    button.disabled = true;
    button.setAttribute('aria-busy', 'true');
    button.setAttribute('aria-label', 'Preparing questions and memos for print');
    button.title = 'Preparing print…';
    try {
      panels.forEach(({ panel }) => { panel.hidden = false; panel.classList.add('is-open'); });
      const images = [...cards.querySelectorAll('img')];
      images.forEach((image) => { image.loading = 'eager'; });
      await Promise.all(images.map((image) => image.complete ? Promise.resolve() : new Promise((resolve) => {
        image.addEventListener('load', resolve, { once: true });
        image.addEventListener('error', resolve, { once: true });
      })));
      await Promise.all(images.map((image) => image.decode ? image.decode().catch(() => {}) : Promise.resolve()));
      window.print();
    } finally {
      panels.forEach(({ panel, hidden, open }) => { panel.hidden = hidden; panel.classList.toggle('is-open', open); });
      button.disabled = false;
      button.removeAttribute('aria-busy');
      button.setAttribute('aria-label', 'Print questions and memos');
      button.title = 'Print questions and memos';
    }
  });
  render();
})();
