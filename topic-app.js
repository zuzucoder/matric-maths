(() => {
  const topics = window.TOPIC_DATA || [];
  const slug = new URLSearchParams(location.search).get('topic');
  const topic = topics.find((item) => item.id === slug);
  const subjectNames = { maths: 'Maths', 'physical-sciences': 'Physical Sciences', 'life-sciences': 'Life Sciences' };
  const titleNode = document.getElementById('topic-title');
  const cardsNode = document.getElementById('cards');
  const escapeHtml = (value) => String(value).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const bookmarkIcon = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 4.8A1.8 1.8 0 0 1 7.8 3h8.4A1.8 1.8 0 0 1 18 4.8V21l-6-4-6 4z"/></svg>';
  const memoIcon = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13.5 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h7M13 3v5h5M8 12h7M8 15h5M15.5 18l2 2 4-5"/></svg>';

  if (!topic) {
    titleNode.textContent = 'Topic not found';
    document.getElementById('breadcrumbs').innerHTML = '<a href="index.html">Home</a><span>›</span><span>Topic not found</span>';
    cardsNode.hidden = true;
    document.getElementById('empty').hidden = false;
    document.querySelector('#empty h2').textContent = 'Choose a topic from the home page';
    document.querySelector('#empty p').textContent = 'Select a subject and topic to see its practice questions.';
    return;
  }

  const entries = topic.questions || [];
  const key = `grade12-topic-${topic.id}`;
  const completed = new Set(JSON.parse(localStorage.getItem(`${key}-complete`) || '[]'));
  const saved = new Set(JSON.parse(localStorage.getItem(`${key}-saved`) || '[]'));
  let confirmedId = null;
  document.title = `${topic.title} · StudyBase`;
  titleNode.textContent = topic.title;
  const subjectName = subjectNames[topic.subject] || 'Subject';
  const subjectHref = `subject.html?subject=${encodeURIComponent(topic.subject || 'maths')}`;
  document.getElementById('breadcrumbs').innerHTML = `<a href="index.html">Home</a><span>›</span><a href="${subjectHref}">${escapeHtml(subjectName)}</a><span>›</span><span>${escapeHtml(topic.title)}</span>`;
  const allTopicsLink = document.querySelector('.top-actions .header-link');
  if (allTopicsLink) { allTopicsLink.href = subjectHref; allTopicsLink.textContent = `All ${subjectName} topics`; }
  document.getElementById('entry-count').innerHTML = `<strong>${entries.length}</strong> questions`;
  document.getElementById('source-note').textContent = 'Question pages and memo continuations are paired by their original paper and question references.';

  function updateProgress() {
    const count = completed.size;
    document.getElementById('progress-count').textContent = `${count} of ${entries.length} complete`;
    document.getElementById('progress-bar').style.width = `${entries.length ? count / entries.length * 100 : 0}%`;
  }

  function render() {
    const query = document.getElementById('search').value.trim().toLowerCase();
    const visible = entries.filter((item) => item.title.toLowerCase().includes(query));
    cardsNode.innerHTML = visible.map((item) => {
      const index = entries.indexOf(item) + 1;
      const id = item.id || `${topic.id}-${index}`;
      const qPages = item.questionPages.map((page, pageIndex) => `<figure class="question-page"><img class="question-image" src="${escapeHtml(page)}" alt="${escapeHtml(item.title)} question page ${pageIndex + 1} of ${item.questionPages.length}" loading="lazy">${item.questionPages.length > 1 ? `<figcaption>Question page ${pageIndex + 1} of ${item.questionPages.length}</figcaption>` : ''}</figure>`).join('');
      const mPages = item.memoPages.map((page, pageIndex) => `<figure class="memo-page"><img src="${escapeHtml(page)}" alt="${escapeHtml(item.title)} memo page ${pageIndex + 1} of ${item.memoPages.length}" loading="lazy">${item.memoPages.length > 1 ? `<figcaption>Memo page ${pageIndex + 1} of ${item.memoPages.length}</figcaption>` : ''}</figure>`).join('');
      const hasMemo = item.memoPages.length > 0;
      const memoControl = hasMemo ? `<button class="show-memo" type="button" data-memo="${index}" aria-expanded="false">${memoIcon}<span>Show memo</span><span class="chevron">⌄</span></button>` : '<span class="memo-review" role="status">Memo being checked</span>';
      const memoPanel = hasMemo ? `<section class="memo-wrap" id="memo-${index}" hidden><div class="memo-reveal"><div class="memo-pages" aria-label="Memo solution pages">${mPages}</div></div></section>` : '';
      return `<article class="question-card" id="question-${index}"><header class="question-head"><div><h2>${escapeHtml(item.title)}</h2></div><div class="question-actions"><button class="status-button${completed.has(id) ? ' done' : ''}${confirmedId === id ? ' confirm-pulse' : ''}" type="button" data-complete="${id}" aria-pressed="${completed.has(id)}">${completed.has(id) ? '✓ Done' : 'Mark as done'}</button><button class="icon-button bookmark${saved.has(id) ? ' saved' : ''}" type="button" data-save="${id}" aria-label="${saved.has(id) ? 'Remove bookmark' : 'Bookmark question'}" aria-pressed="${saved.has(id)}">${bookmarkIcon}</button></div></header><div class="question-paper">${qPages}</div><div class="question-footer">${memoControl}</div>${memoPanel}</article>`;
    }).join('');
    document.getElementById('empty').hidden = visible.length > 0;
    updateProgress();
  }

  document.getElementById('search').addEventListener('input', render);
  cardsNode.addEventListener('click', (event) => {
    const memoButton = event.target.closest('[data-memo]');
    if (memoButton) {
      const panel = document.getElementById(`memo-${memoButton.dataset.memo}`);
      const open = panel.hidden;
      if (open) {
        panel.hidden = false;
        requestAnimationFrame(() => panel.classList.add('is-open'));
      } else {
        panel.classList.remove('is-open');
        window.setTimeout(() => { if (!panel.classList.contains('is-open')) panel.hidden = true; }, matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 380);
      }
      memoButton.setAttribute('aria-expanded', String(open));
      memoButton.querySelector('span:nth-of-type(1)').textContent = open ? 'Hide memo' : 'Show memo';
      memoButton.querySelector('.chevron').textContent = open ? '⌃' : '⌄';
      return;
    }
    const doneButton = event.target.closest('[data-complete]');
    if (doneButton) {
      const id = doneButton.dataset.complete;
      const isCompleting = !completed.has(id);
      if (isCompleting) { completed.add(id); confirmedId = id; }
      else { completed.delete(id); confirmedId = null; }
      localStorage.setItem(`${key}-complete`, JSON.stringify([...completed]));
      render();
      if (isCompleting) window.setTimeout(() => { if (confirmedId === id) confirmedId = null; }, 620);
      return;
    }
    const saveButton = event.target.closest('[data-save]');
    if (saveButton) {
      const id = saveButton.dataset.save;
      saved.has(id) ? saved.delete(id) : saved.add(id);
      localStorage.setItem(`${key}-saved`, JSON.stringify([...saved]));
      render();
    }
  });
  document.getElementById('print-page').addEventListener('click', async (event) => {
    const button = event.currentTarget;
    if (button.disabled) return;
    const panels = [...cardsNode.querySelectorAll('.memo-wrap')].map((panel) => ({ panel, hidden: panel.hidden, open: panel.classList.contains('is-open') }));
    button.disabled = true;
    button.setAttribute('aria-busy', 'true');
    button.setAttribute('aria-label', 'Preparing questions and memos for print');
    button.title = 'Preparing print…';
    try {
      panels.forEach(({ panel }) => { panel.hidden = false; panel.classList.add('is-open'); });
      const images = [...cardsNode.querySelectorAll('img')];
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
