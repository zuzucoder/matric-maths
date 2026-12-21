(() => {
  const data = window.TOPIC_DATA || [];
  const subjectId = new URLSearchParams(location.search).get('subject');
  const subjects = {
    maths: { title: 'Maths', eyebrow: 'GRADE 12 · PAPER 1 & PAPER 2', intro: 'Choose a topic to practise questions and reveal matching memos.' },
    'physical-sciences': { title: 'Physical Sciences', eyebrow: 'GRADE 12 · PHYSICS & CHEMISTRY', intro: 'Choose a paper or topic to practise questions with their matching memos.' },
    'life-sciences': { title: 'Life Sciences', eyebrow: 'GRADE 12 · LIFE SCIENCES', intro: 'Choose a Paper 1 or Paper 2 topic, then practise questions and review its memos.' }
  };
  const info = subjects[subjectId];
  const sectionsNode = document.getElementById('subject-sections');
  if (!info) {
    document.querySelector('.subject-hero').hidden = true;
    sectionsNode.hidden = true;
    document.getElementById('subject-empty').hidden = false;
    return;
  }

  document.title = `${info.title} · Grade 12 StudyBase`;
  document.querySelector('.subject-hero').classList.add(`subject-hero-${subjectId}`);
  document.getElementById('subject-title').textContent = info.title;
  document.getElementById('subject-eyebrow').textContent = info.eyebrow;
  document.getElementById('subject-intro').textContent = info.intro;
  document.getElementById('subject-breadcrumbs').innerHTML = `<a href="index.html">Home</a><span>›</span><span>${info.title}</span>`;

  const topics = data.filter((topic) => topic.subject === subjectId && topic.questions?.length);
  const groups = new Map();
  for (const topic of topics) {
    if (!groups.has(topic.section)) groups.set(topic.section, []);
    groups.get(topic.section).push(topic);
  }

  const makeCard = (topic) => `<a class="subject-topic-card" href="topic.html?topic=${encodeURIComponent(topic.id)}"><span class="subject-topic-copy"><strong>${topic.title}</strong><small>${topic.questions.length} questions</small></span><span class="topic-arrow" aria-hidden="true">↗</span></a>`;
  const renderPaperCard = (title, detail, items, extra = '') => `<section class="life-paper-card"><header class="life-paper-header"><h2>${title}</h2><span>${detail}</span></header><div class="life-paper-content"><div class="subject-topic-list">${items.map(makeCard).join('')}${extra}</div></div></section>`;
  const annuityCard = `<a class="subject-topic-card annuity-subtopic" href="annuities.html"><span class="subject-topic-copy"><strong>Annuities</strong><small>18 questions</small></span><span class="topic-arrow" aria-hidden="true">↗</span></a>`;
  const renderGroup = ([section, items]) => {
    return `<section class="subject-topic-group"><header class="subject-group-heading"><h2>${section}</h2><span class="group-count">${items.length} ${items.length === 1 ? 'topic' : 'topics'}</span></header><div class="subject-topic-list">${items.map(makeCard).join('')}</div></section>`;
  };
  if (subjectId === 'life-sciences') {
    const byId = new Map(topics.map((topic) => [topic.id, topic]));
    const paperUnits = [
      {
        title: 'Paper 1',
        detail: '150 marks · 2½ hours',
        units: [
          ['Reproduction in Vertebrates', ['vertebrate-reproductive-strategies']],
          ['Human Reproduction', ['female-reproductive-system', 'male-reproductive-system', 'menstrual-cycle-fertilisation-pregnancy']],
          ['Responding to the Environment (Humans)', ['human-ear', 'human-eye', 'nervous-system']],
          ['Endocrine System & Homeostasis', ['endocrine-system', 'homeostasis']],
          ['Responding to the Environment (Plants)', ['plant-hormones']],
          ['Scientific Method', ['scientific-method'], 'Shared skill · appears in both papers']
        ]
      },
      {
        title: 'Paper 2',
        detail: '150 marks · 2½ hours',
        units: [
          ['DNA: The code of Life', ['dna-rna', 'protein-synthesis']],
          ['Meiosis', ['meiosis-abnormal-meiosis']],
          ['Genetics and Inheritance', ['concepts-in-inheritance', 'genetic-engineering', 'genetic-lineages', 'monohybrid-dihybrid-crosses', 'mutations', 'sex-determination-inheritance']],
          ['Evolution', ['evolution-present-times', 'general-evolution', 'human-evolution', 'lamarckism-darwinism-punctuated-equilibrium', 'speciation']],
          ['Scientific Method', ['scientific-method'], 'Shared skill · appears in both papers']
        ]
      }
    ];
    sectionsNode.classList.add('life-sciences-paper-sections');
    sectionsNode.innerHTML = `<div class="life-paper-grid">${paperUnits.map((paper) => `<section class="life-paper-card"><header class="life-paper-header"><h2>${paper.title}</h2><span>${paper.detail}</span></header><div class="life-paper-content">${paper.units.map(([unit, ids, note]) => {
      const items = ids.map((id) => byId.get(id)).filter(Boolean);
      if (!items.length) return '';
      return `<section class="life-paper-unit"><div class="life-paper-unit-heading"><h3>${unit}</h3>${note ? `<span>${note}</span>` : ''}</div><div class="subject-topic-list">${items.map(makeCard).join('')}</div></section>`;
    }).join('')}</div></section>`).join('')}</div>`;
    return;
  }
  let output = '';
  if (subjectId === 'maths') {
    sectionsNode.classList.add('maths-paper-sections');
    output = `<div class="life-paper-grid">${renderPaperCard('Paper 1', '150 marks · 3 hours', groups.get('Paper 1') || [], annuityCard)}${renderPaperCard('Paper 2', '150 marks · 3 hours', groups.get('Paper 2') || [])}</div>`;
  } else if (subjectId === 'physical-sciences') {
    sectionsNode.classList.add('physical-sciences-sections');
    const definitions = groups.get('Definitions');
    const paper1 = groups.get('Paper 1 - Physics');
    const paper2 = groups.get('Paper 2 - Chemistry');
    output = `<div class="physical-sciences-columns"><div class="physical-sciences-column">${definitions ? renderPaperCard('Definitions', `${definitions.length} topic`, definitions) : ''}${paper1 ? renderPaperCard('Paper 1 - Physics', '150 marks · 3 hours', paper1) : ''}</div><div class="physical-sciences-column">${paper2 ? renderPaperCard('Paper 2 - Chemistry', '150 marks · 3 hours', paper2) : ''}</div></div>`;
  } else {
    for (const group of groups) output += renderGroup(group);
  }
  sectionsNode.innerHTML = output;
})();
