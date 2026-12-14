const state = {
  categories: [],
  problems: [],
  filterType: 'view', // 'view' | 'category'
  filterValue: 'all', // 'all' | 'review' | 'mastered' | category id
  filterGrade: 'all', // 'all' | '5' | '6'
  searchQuery: '',
  listLimit: 50,
  currentProblem: null,
  showZh: false,
  showHint: false,
  revealedSteps: 0,
  showFullAnswer: false,
  viewedAnswerSession: false,
  pendingAction: null,
  timerSeconds: 0,
  timerRunning: false,
  timerInterval: null,
  config: { hasApiKey: false, model: 'gemini-3.5-flash-lite', maskedKey: '' }
};

const el = id => document.getElementById(id);

async function api(url, options = {}) {
  const res = await fetch(url, {
    headers: { 'Content-Type': 'application/json' },
    ...options
  });
  const data = await res.json();
  if (!res.ok && !data.error) throw new Error(data.message || 'Request failed');
  return data;
}

async function init() {
  bindEvents();
  await loadConfig();
  await loadData();
  renderWelcomeDesk();
}

async function loadConfig() {
  state.config = await api('/api/config');
}

async function loadData() {
  const data = await api('/api/problems');
  state.categories = data.categories || [];
  state.problems = data.problems || [];
  populateCategorySelect();
  renderNavigation();
  renderProblemList();
}

function populateCategorySelect() {
  const sel = el('gen-category');
  const prev = sel.value;
  sel.innerHTML = state.categories
    .map(c => `<option value="${escapeHtml(c.id)}">${escapeHtml(c.id)} (${escapeHtml(c.zh)})</option>`)
    .join('');
  if (prev) sel.value = prev;
}

function getFilteredProblems() {
  const q = state.searchQuery.trim().toLowerCase();
  return state.problems.filter(p => {
    if (state.filterGrade !== 'all' && String(p.grade) !== state.filterGrade) return false;
    if (state.filterType === 'view') {
      if (state.filterValue === 'review' && p.progress?.status !== 'review') return false;
      if (state.filterValue === 'mastered' && p.progress?.status !== 'mastered') return false;
    } else if (p.category !== state.filterValue) {
      return false;
    }
    if (q) {
      const hay = `${p.title} ${p.question} ${p.question_zh || ''} ${p.category}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });
}

function renderNavigation() {
  const gradeMatch = p => state.filterGrade === 'all' || String(p.grade) === state.filterGrade;
  const scoped = state.problems.filter(gradeMatch);

  el('count-all').textContent = scoped.length;
  el('count-review').textContent = scoped.filter(p => p.progress?.status === 'review').length;
  el('count-mastered').textContent = scoped.filter(p => p.progress?.status === 'mastered').length;

  document.querySelectorAll('#view-list .nav-item').forEach(btn => {
    btn.classList.toggle('active', state.filterType === 'view' && state.filterValue === btn.dataset.value);
  });

  const catList = el('category-list');
  catList.innerHTML = '';
  for (const cat of state.categories) {
    const count = scoped.filter(p => p.category === cat.id).length;
    const btn = document.createElement('button');
    btn.className = `nav-item ${state.filterType === 'category' && state.filterValue === cat.id ? 'active' : ''}`;
    btn.innerHTML = `
      <span>${escapeHtml(cat.id)} <small style="color:var(--text-muted)">${escapeHtml(cat.zh)}</small></span>
      <span class="nav-count">${count}</span>
    `;
    btn.addEventListener('click', () => {
      if (state.currentProblem?.id === cat.id) return;
      guardSelfCheck(() => {
        state.filterType = 'category';
        state.filterValue = cat.id;
        renderNavigation();
        renderProblemList();
        const filtered = getFilteredProblems();
        if (filtered.length > 0 && !filtered.some(p => p.id === state.currentProblem?.id)) {
          selectProblem(filtered[0].id);
        } else if (filtered.length === 0) {
          renderEmptyDesk();
        }
      });
    });
    catList.appendChild(btn);
  }
}

function renderProblemList() {
  const heading = el('list-heading');
  if (state.filterType === 'view') {
    const labels = { all: 'All Problems', review: 'Review (错题本)', mastered: 'Mastered' };
    heading.textContent = labels[state.filterValue] || 'Problems';
  } else {
    heading.textContent = state.filterValue;
  }

  const list = el('problem-list');
  const filtered = getFilteredProblems();
  list.innerHTML = '';

  if (filtered.length === 0) {
    list.innerHTML = '<div style="padding:18px;font-size:13px;color:var(--text-muted);text-align:center;">No problems here yet.</div>';
    return;
  }

  for (const p of filtered.slice(0, state.listLimit)) {
    const status = p.progress?.status || 'unsolved';
    const icon = status === 'mastered' ? '✅' : status === 'review' ? '🔖' : '○';
    const btn = document.createElement('button');
    btn.className = `problem-card-item ${state.currentProblem?.id === p.id ? 'active' : ''}`;
    btn.innerHTML = `
      <div class="pci-top">
        <span class="pci-title">${escapeHtml(p.title)}</span>
        <span>${icon}</span>
      </div>
      <div class="pci-meta">G${p.grade} • ${escapeHtml(p.category)} • ${escapeHtml(p.difficulty)}</div>
    `;
    btn.addEventListener('click', () => {
      if (p.id === state.currentProblem?.id) return;
      guardSelfCheck(() => selectProblem(p.id));
    });
    list.appendChild(btn);
  }

  if (filtered.length > state.listLimit) {
    const moreBtn = document.createElement('button');
    moreBtn.className = 'btn btn-ghost btn-sm btn-full';
    moreBtn.textContent = `Show more (${filtered.length - state.listLimit} remaining)`;
    moreBtn.addEventListener('click', () => {
      state.listLimit += 50;
      renderProblemList();
    });
    list.appendChild(moreBtn);
  }
}

function renderWelcomeDesk() {
  state.currentProblem = null;
  resetTimer();
  el('problem-desk').classList.add('hidden');
  el('empty-state').classList.add('hidden');
  el('welcome-state').classList.remove('hidden');
}

function renderEmptyDesk() {
  state.currentProblem = null;
  resetTimer();
  el('welcome-state').classList.add('hidden');
  el('problem-desk').classList.add('hidden');
  el('empty-state').classList.remove('hidden');
}

function selectProblem(problemId) {
  const p = state.problems.find(item => item.id === problemId);
  if (!p) return renderEmptyDesk();

  state.currentProblem = p;
  state.showHint = false;
  state.revealedSteps = 0;
  state.showFullAnswer = false;
  state.viewedAnswerSession = false;
  resetTimer();
  startTimer(); // Auto-start timer from the moment the problem is clicked/opened

  el('welcome-state').classList.add('hidden');
  el('empty-state').classList.add('hidden');
  el('problem-desk').classList.remove('hidden');
  el('ask-response').classList.add('hidden');
  el('ask-response').textContent = '';
  el('ask-input').value = '';

  renderProblemList();
  renderDesk();
}

function renderDesk() {
  const p = state.currentProblem;
  if (!p) return;

  el('badge-category').textContent = p.category_zh ? `${p.category} · ${p.category_zh}` : p.category;
  el('badge-grade').textContent = `Grade ${p.grade}`;
  el('badge-difficulty').textContent = p.difficulty;
  el('problem-title').textContent = p.title;
  el('problem-text').textContent = p.question;

  const zhEl = el('problem-text-zh');
  zhEl.textContent = p.question_zh || '';
  zhEl.classList.toggle('hidden', !state.showZh || !p.question_zh);

  // Hint & Bar Model
  el('hint-card').classList.toggle('hidden', !state.showHint);
  el('btn-toggle-hint').textContent = state.showHint ? '💡 Hide Hint' : '💡 Show Hint';
  el('hint-text').textContent = p.hint || 'Break the problem into smaller steps and sketch a diagram on paper.';
  renderBarModel(p.bar_model);

  // Solution Steps
  const totalSteps = (p.solution_steps || []).length;
  const shownCount = state.showFullAnswer ? totalSteps : state.revealedSteps;
  const solSection = el('solution-section');
  solSection.classList.toggle('hidden', shownCount === 0 && !state.showFullAnswer);

  const stepsContainer = el('steps-container');
  stepsContainer.innerHTML = '';
  for (let i = 0; i < shownCount; i++) {
    const s = p.solution_steps[i];
    const div = document.createElement('div');
    div.className = 'step-card';
    div.innerHTML = `
      <div class="step-title">Step ${i + 1}: ${escapeHtml(s.title)}</div>
      <div class="step-detail">${escapeHtml(s.detail)}</div>
    `;
    stepsContainer.appendChild(div);
  }

  const answerUnlocked = state.showFullAnswer || (totalSteps > 0 && shownCount >= totalSteps);
  el('answer-box').classList.toggle('hidden', !answerUnlocked);
  el('final-answer-text').textContent = p.final_answer || '';
  el('takeaway-text').textContent = p.key_takeaway ? `🔑 Key Takeaway: ${p.key_takeaway}` : '';

  // Reveal Buttons (change color once answer is viewed)
  const hasViewed = Boolean(answerUnlocked || p.progress?.viewedAnswer);
  const showAllBtn = el('btn-show-all');
  if (hasViewed) {
    showAllBtn.className = 'btn btn-answer-viewed';
    showAllBtn.textContent = answerUnlocked ? '✅ Answer Viewed' : '✅ Answer Viewed (Show Again)';
  } else {
    showAllBtn.className = 'btn btn-primary';
    showAllBtn.textContent = '✅ Show Full Solution & Answer';
  }

  el('btn-next-step').textContent = `👣 Reveal Next Step (${shownCount}/${totalSteps})`;
  el('btn-next-step').disabled = answerUnlocked;
  el('btn-hide-all').classList.toggle('hidden', shownCount === 0 && !state.showHint);

  // Status & Notes
  const status = p.progress?.status || 'unsolved';
  el('btn-mark-mastered').className = `btn btn-status ${status === 'mastered' ? 'active-mastered' : ''}`;
  el('btn-mark-review').className = `btn btn-status ${status === 'review' ? 'active-review' : ''}`;
  el('note-input').value = p.progress?.note || '';

  const selfCheckCard = document.querySelector('.self-check-card');
  if (selfCheckCard) {
    selfCheckCard.classList.toggle('needs-choice', hasViewed && status === 'unsolved');
  }
}

function renderBarModel(model) {
  const container = el('bar-model-container');
  if (!model) {
    container.classList.add('hidden');
    container.innerHTML = '';
    return;
  }
  container.classList.remove('hidden');

  let html = model.caption ? `<div class="bar-model-caption">${escapeHtml(model.caption)}</div>` : '';
  const renderBars = bars => (bars || []).map(b => {
    const count = Math.max(1, Math.min(12, Number(b.units) || 1));
    const unitsHtml = Array.from({ length: count })
      .map(() => `<span class="bar-unit" style="background:${escapeHtml(b.color || '#4f46e5')}"></span>`)
      .join('');
    return `
      <div class="bar-row">
        <div class="bar-label">${escapeHtml(b.label)}</div>
        <div class="bar-track">
          <div class="bar-segments">${unitsHtml}</div>
          ${b.annotation ? `<span class="bar-annotation">${escapeHtml(b.annotation)}</span>` : ''}
        </div>
      </div>
    `;
  }).join('');

  if (model.before && model.after) {
    html += `<div class="bar-group-title">Before</div>${renderBars(model.before)}`;
    html += `<div class="bar-group-title">After</div>${renderBars(model.after)}`;
  } else if (model.bars) {
    html += renderBars(model.bars);
  }
  container.innerHTML = html;
}

// Timer
function updateTimerDisplay() {
  const mins = String(Math.floor(state.timerSeconds / 60)).padStart(2, '0');
  const secs = String(state.timerSeconds % 60).padStart(2, '0');
  el('timer-display').textContent = `${mins}:${secs}`;
  el('btn-timer-toggle').textContent = state.timerRunning ? '⏸' : '▶';
}

function startTimer() {
  if (state.timerRunning) return;
  state.timerRunning = true;
  state.timerInterval = setInterval(() => {
    state.timerSeconds += 1;
    updateTimerDisplay();
  }, 1000);
  updateTimerDisplay();
}

function stopTimer() {
  clearInterval(state.timerInterval);
  state.timerRunning = false;
  updateTimerDisplay();
}

function toggleTimer() {
  if (state.timerRunning) {
    stopTimer();
  } else {
    startTimer();
  }
}

function resetTimer() {
  clearInterval(state.timerInterval);
  state.timerRunning = false;
  state.timerSeconds = 0;
  updateTimerDisplay();
}

async function markAnswerViewed() {
  if (!state.currentProblem || state.viewedAnswerSession) return;
  state.viewedAnswerSession = true;
  stopTimer(); // Stop timing the instant the answer is viewed (problem completed)

  const prevTime = state.currentProblem.progress?.timeSeconds || 0;
  const elapsed = state.timerSeconds > 0 ? state.timerSeconds : prevTime;

  await api('/api/progress', {
    method: 'POST',
    body: JSON.stringify({
      problemId: state.currentProblem.id,
      viewedAnswer: true,
      timeSeconds: state.currentProblem.progress?.viewedAnswer ? prevTime : elapsed
    })
  });
  await loadData();
  state.currentProblem = state.problems.find(p => p.id === state.currentProblem.id);
  renderDesk();
}

function guardSelfCheck(actionFn) {
  const p = state.currentProblem;
  const hasViewed = Boolean(state.viewedAnswerSession || p?.progress?.viewedAnswer);
  const status = p?.progress?.status || 'unsolved';

  if (p && hasViewed && status === 'unsolved') {
    state.pendingAction = actionFn;
    el('selfcheck-problem-title').textContent = p.title;
    el('modal-selfcheck').classList.remove('hidden');
    return;
  }
  actionFn();
}

function formatDuration(sec) {
  const s = Math.max(0, Number(sec) || 0);
  const m = Math.floor(s / 60);
  const rem = s % 60;
  return `${String(m).padStart(2, '0')}:${String(rem).padStart(2, '0')}`;
}

async function openAdminModal() {
  const data = await api('/api/admin/stats');
  const sum = data.summary || {};
  el('admin-summary-cards').innerHTML = `
    <div class="admin-stat-card">
      <div class="admin-stat-label">Completed (已看答案)</div>
      <div class="admin-stat-value">${sum.completedCount || 0} / ${sum.totalProblems || 0}</div>
    </div>
    <div class="admin-stat-card">
      <div class="admin-stat-label">Completion Rate</div>
      <div class="admin-stat-value">${sum.completionRate || 0}%</div>
    </div>
    <div class="admin-stat-card">
      <div class="admin-stat-label">Right / Review</div>
      <div class="admin-stat-value">${sum.masteredCount || 0} / ${sum.reviewCount || 0}</div>
    </div>
    <div class="admin-stat-card">
      <div class="admin-stat-label">Avg Time / Problem</div>
      <div class="admin-stat-value">${formatDuration(sum.avgTimeSeconds || 0)}</div>
    </div>
  `;

  el('admin-category-tbody').innerHTML = (data.categories || []).map(c => `
    <tr>
      <td><strong>${escapeHtml(c.category)}</strong> <small style="color:var(--text-muted)">${escapeHtml(c.zh)}</small></td>
      <td>${c.completed} / ${c.total}</td>
      <td>
        <div class="admin-bar-bg"><div class="admin-bar-fill" style="width:${Math.min(100, c.completionRate)}%"></div></div>
        ${c.completionRate}%
      </td>
      <td>${c.mastered}</td>
      <td>${c.review}</td>
      <td>${c.completed > 0 ? formatDuration(c.avgTimeSeconds) : '—'}</td>
    </tr>
  `).join('');

  const logRows = data.timeLog || [];
  el('admin-timelog-tbody').innerHTML = logRows.length === 0
    ? '<tr><td colspan="4" style="text-align:center;color:var(--text-muted);padding:16px;">No completed problems yet. View an answer on any problem to record completion & time!</td></tr>'
    : logRows.map(item => {
        const badge = item.status === 'mastered' ? '✅ Right' : item.status === 'review' ? '🔖 Review' : '👀 Viewed';
        return `
          <tr>
            <td>${escapeHtml(item.title)}</td>
            <td>${escapeHtml(item.category)}</td>
            <td>${badge}</td>
            <td><strong>${formatDuration(item.timeSeconds)}</strong></td>
          </tr>
        `;
      }).join('');

  el('modal-admin').classList.remove('hidden');
}

async function saveStatus(newStatus, forceStatus = false) {
  if (!state.currentProblem) return;
  const current = state.currentProblem.progress?.status || 'unsolved';
  const finalStatus = (!forceStatus && current === newStatus) ? 'unsolved' : newStatus;
  await api('/api/progress', {
    method: 'POST',
    body: JSON.stringify({
      problemId: state.currentProblem.id,
      status: finalStatus,
      viewedAnswer: true
    })
  });
  await loadData();
  state.currentProblem = state.problems.find(p => p.id === state.currentProblem.id);
  renderDesk();
}

function bindEvents() {
  // View nav buttons
  document.querySelectorAll('#view-list .nav-item').forEach(btn => {
    btn.addEventListener('click', () => {
      guardSelfCheck(() => {
        state.filterType = 'view';
        state.filterValue = btn.dataset.value;
        renderNavigation();
        renderProblemList();
        const filtered = getFilteredProblems();
        if (filtered.length > 0 && !filtered.some(p => p.id === state.currentProblem?.id)) {
          selectProblem(filtered[0].id);
        } else if (filtered.length === 0) {
          renderEmptyDesk();
        }
      });
    });
  });

  // Grade pills
  document.querySelectorAll('.grade-pill').forEach(btn => {
    btn.addEventListener('click', () => {
      guardSelfCheck(() => {
        document.querySelectorAll('.grade-pill').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        state.filterGrade = btn.dataset.grade;
        renderNavigation();
        renderProblemList();
        const filtered = getFilteredProblems();
        if (filtered.length > 0 && !filtered.some(p => p.id === state.currentProblem?.id)) {
          selectProblem(filtered[0].id);
        } else if (filtered.length === 0) {
          renderEmptyDesk();
        }
      });
    });
  });

  // Random & Next problem
  function pickRandomProblem() {
    guardSelfCheck(() => {
      const filtered = getFilteredProblems();
      const poolSource = filtered.length > 0 ? filtered : state.problems;
      if (poolSource.length === 0) return;
      const pool = poolSource.length > 1 ? poolSource.filter(p => p.id !== state.currentProblem?.id) : poolSource;
      const pick = pool[Math.floor(Math.random() * pool.length)];
      selectProblem(pick.id);
    });
  }

  function pickGlobalRandomProblem() {
    guardSelfCheck(() => {
      const catPool = state.categories.filter(c =>
        state.problems.some(p => p.category === c.id && (state.filterGrade === 'all' || String(p.grade) === state.filterGrade))
      );
      if (catPool.length === 0) return;
      const chosenCat = catPool[Math.floor(Math.random() * catPool.length)];
      state.filterType = 'category';
      state.filterValue = chosenCat.id;
      state.searchQuery = '';
      el('list-search').value = '';
      renderNavigation();
      renderProblemList();

      const catProblems = getFilteredProblems();
      const pool = catProblems.length > 1
        ? catProblems.filter(p => p.id !== state.currentProblem?.id)
        : catProblems;
      if (pool.length === 0) return;
      const pick = pool[Math.floor(Math.random() * pool.length)];
      selectProblem(pick.id);
    });
  }

  el('btn-random').addEventListener('click', pickRandomProblem);
  el('btn-desk-random').addEventListener('click', pickRandomProblem);
  el('btn-welcome-random').addEventListener('click', pickGlobalRandomProblem);
  el('btn-global-random').addEventListener('click', pickGlobalRandomProblem);

  el('list-search').addEventListener('input', e => {
    state.searchQuery = e.target.value;
    state.listLimit = 50;
    renderProblemList();
  });

  // Desk tools
  el('btn-toggle-zh').addEventListener('click', () => {
    state.showZh = !state.showZh;
    renderDesk();
  });
  el('btn-print').addEventListener('click', () => window.print());
  el('btn-timer-toggle').addEventListener('click', toggleTimer);
  el('btn-timer-reset').addEventListener('click', resetTimer);

  // Reveal controls
  el('btn-toggle-hint').addEventListener('click', () => {
    state.showHint = !state.showHint;
    renderDesk();
  });

  el('btn-next-step').addEventListener('click', async () => {
    if (!state.currentProblem) return;
    const total = (state.currentProblem.solution_steps || []).length;
    if (state.revealedSteps < total) {
      state.revealedSteps += 1;
      if (state.revealedSteps >= total) {
        state.showFullAnswer = true;
        renderDesk();
        await markAnswerViewed();
        return;
      }
      renderDesk();
    }
  });

  el('btn-show-all').addEventListener('click', async () => {
    if (!state.currentProblem) return;
    state.showHint = true;
    state.showFullAnswer = true;
    state.revealedSteps = (state.currentProblem.solution_steps || []).length;
    renderDesk();
    await markAnswerViewed();
  });

  el('btn-hide-all').addEventListener('click', () => {
    state.showHint = false;
    state.showFullAnswer = false;
    state.revealedSteps = 0;
    renderDesk();
  });

  // Self-check & notes
  el('btn-mark-mastered').addEventListener('click', () => saveStatus('mastered'));
  el('btn-mark-review').addEventListener('click', () => saveStatus('review'));
  el('btn-save-note').addEventListener('click', async () => {
    if (!state.currentProblem) return;
    await api('/api/progress', {
      method: 'POST',
      body: JSON.stringify({
        problemId: state.currentProblem.id,
        note: el('note-input').value.trim()
      })
    });
    const btn = el('btn-save-note');
    btn.textContent = 'Saved ✓';
    setTimeout(() => { btn.textContent = 'Save Note'; }, 1400);
    await loadData();
    state.currentProblem = state.problems.find(p => p.id === state.currentProblem.id);
  });

  // Optional Ask AI
  el('btn-ask-send').addEventListener('click', async () => {
    const q = el('ask-input').value.trim();
    if (!q || !state.currentProblem) return;
    const respBox = el('ask-response');
    respBox.textContent = 'Thinking...';
    respBox.classList.remove('hidden');
    try {
      const res = await api('/api/ask', {
        method: 'POST',
        body: JSON.stringify({ problemId: state.currentProblem.id, question: q })
      });
      respBox.textContent = res.error ? (res.message || res.error) : res.answer;
    } catch (err) {
      respBox.textContent = `Error: ${err.message}`;
    }
  });

  // Settings Modal
  el('btn-open-settings').addEventListener('click', () => {
    el('input-api-key').value = '';
    el('select-model').value = state.config.model || 'gemini-3.5-flash-lite';
    el('current-key-status').textContent = state.config.hasApiKey
      ? `Saved key: ${state.config.maskedKey} (leave blank to keep)`
      : 'No API key saved yet. Built-in problems work offline; add a key to generate new ones.';
    el('modal-settings').classList.remove('hidden');
  });

  el('btn-save-settings').addEventListener('click', async () => {
    state.config = await api('/api/config', {
      method: 'POST',
      body: JSON.stringify({
        apiKey: el('input-api-key').value.trim(),
        model: el('select-model').value
      })
    });
    el('modal-settings').classList.add('hidden');
  });

  el('btn-clear-key').addEventListener('click', async () => {
    state.config = await api('/api/config', {
      method: 'POST',
      body: JSON.stringify({ clearKey: true })
    });
    el('modal-settings').classList.add('hidden');
  });

  // Generate Problem Modal
  el('btn-open-generate').addEventListener('click', () => {
    el('gen-status').classList.add('hidden');
    if (state.filterType === 'category') {
      el('gen-category').value = state.filterValue;
    }
    el('modal-generate').classList.remove('hidden');
  });

  el('btn-run-generate').addEventListener('click', async () => {
    const statusEl = el('gen-status');
    const btn = el('btn-run-generate');
    btn.disabled = true;
    statusEl.className = 'gen-status';
    statusEl.textContent = 'Generating a new CWP problem with Gemini...';
    statusEl.classList.remove('hidden');

    try {
      const res = await api('/api/problems/generate', {
        method: 'POST',
        body: JSON.stringify({
          category: el('gen-category').value,
          grade: Number(el('gen-grade').value),
          difficulty: el('gen-difficulty').value
        })
      });

      if (res.error) {
        statusEl.className = 'gen-status error';
        statusEl.textContent = res.message || res.error;
      } else if (res.problem) {
        state.filterType = 'category';
        state.filterValue = res.problem.category;
        await loadData();
        selectProblem(res.problem.id);
        el('modal-generate').classList.add('hidden');
      }
    } catch (err) {
      statusEl.className = 'gen-status error';
      statusEl.textContent = err.message;
    } finally {
      btn.disabled = false;
    }
  });

  // Self-Check Pop-up Modal actions
  el('btn-popup-mastered').addEventListener('click', async () => {
    await saveStatus('mastered', true);
    el('modal-selfcheck').classList.add('hidden');
    const act = state.pendingAction;
    state.pendingAction = null;
    if (act) act();
  });

  el('btn-popup-review').addEventListener('click', async () => {
    await saveStatus('review', true);
    el('modal-selfcheck').classList.add('hidden');
    const act = state.pendingAction;
    state.pendingAction = null;
    if (act) act();
  });

  el('btn-popup-skip').addEventListener('click', () => {
    el('modal-selfcheck').classList.add('hidden');
    const act = state.pendingAction;
    state.pendingAction = null;
    if (act) act();
  });

  el('btn-selfcheck-cancel').addEventListener('click', () => {
    state.pendingAction = null;
    el('modal-selfcheck').classList.add('hidden');
  });

  // Admin Modal
  el('btn-open-admin').addEventListener('click', openAdminModal);
  el('btn-admin-reset').addEventListener('click', async () => {
    if (!confirm('Reset all solved progress and time logs? This cannot be undone.')) return;
    await api('/api/admin/reset', { method: 'POST' });
    await loadData();
    if (state.currentProblem) {
      state.currentProblem = state.problems.find(p => p.id === state.currentProblem.id);
      renderDesk();
    }
    await openAdminModal();
  });

  // Close modals
  document.querySelectorAll('[data-close]').forEach(btn => {
    btn.addEventListener('click', () => el(btn.dataset.close).classList.add('hidden'));
  });
}

function escapeHtml(str) {
  return String(str || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

init();
