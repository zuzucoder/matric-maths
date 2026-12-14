(() => {
  const data = window.TOPIC_DATA || [];
  document.querySelectorAll('[data-subject-count]').forEach((node) => {
    const subject = node.dataset.subjectCount;
    const count = data.filter((topic) => topic.subject === subject && topic.questions?.length).length;
    const extra = subject === 'maths' ? 1 : 0;
    node.textContent = `${count + extra} topic ${count + extra === 1 ? 'area' : 'areas'}`;
  });
})();
