// ── State ─────────────────────────────────────────────────────
let sessionId = null;
let busy = false;

// ── Refs ──────────────────────────────────────────────────────
const dropZone     = document.getElementById('dropZone');
const fileInput    = document.getElementById('fileInput');
const browseBtn    = document.getElementById('browseBtn');
const progress     = document.getElementById('progress');
const progressFill = document.getElementById('progressFill');
const progressText = document.getElementById('progressText');
const fileCard     = document.getElementById('fileCard');
const fileName     = document.getElementById('fileName');
const fileMeta     = document.getElementById('fileMeta');
const swapBtn      = document.getElementById('swapBtn');
const thread       = document.getElementById('thread');
const hero         = document.getElementById('hero');
const input        = document.getElementById('input');
const sendBtn      = document.getElementById('sendBtn');
const statusEl     = document.getElementById('status');
const statusText   = document.getElementById('statusText');
const prompts      = document.querySelectorAll('[data-prompt]');

// ── Status ────────────────────────────────────────────────────
function setStatus(state, text) {
  statusEl.className = 'status' + (state ? ` ${state}` : '');
  statusText.textContent = text;
}

// ── Upload: drag / drop / browse ──────────────────────────────
dropZone.addEventListener('click', () => fileInput.click());
browseBtn.addEventListener('click', e => { e.stopPropagation(); fileInput.click(); });

dropZone.addEventListener('dragover', e => { e.preventDefault(); dropZone.classList.add('over'); });
dropZone.addEventListener('dragleave', e => {
  if (!dropZone.contains(e.relatedTarget)) dropZone.classList.remove('over');
});
dropZone.addEventListener('drop', e => {
  e.preventDefault();
  dropZone.classList.remove('over');
  if (e.dataTransfer.files[0]) handleFile(e.dataTransfer.files[0]);
});
fileInput.addEventListener('change', () => {
  if (fileInput.files[0]) handleFile(fileInput.files[0]);
});

swapBtn.addEventListener('click', () => {
  sessionId = null;
  fileCard.style.display = 'none';
  swapBtn.style.display  = 'none';
  dropZone.style.display = 'block';
  input.disabled = true;
  sendBtn.disabled = true;
  input.placeholder = 'Upload a report to start asking questions…';
  fileInput.value = '';
  setStatus('', 'Ready');
});

// ── Handle file ───────────────────────────────────────────────
async function handleFile(file) {
  if (!file.name.toLowerCase().endsWith('.pdf')) return toast('Please upload a PDF file.', 'error');
  if (file.size > 20 * 1024 * 1024)              return toast('File too large — 20 MB maximum.', 'error');

  dropZone.style.display = 'none';
  progress.style.display = 'block';
  progressFill.style.width = '0%';
  progressText.textContent = 'Reading PDF…';
  setStatus('busy', 'Indexing…');

  let pct = 0;
  const tick = setInterval(() => {
    pct = Math.min(pct + (pct < 55 ? 4.5 : pct < 80 ? 1.8 : 0.4), 91);
    progressFill.style.width = pct + '%';
    if (pct > 25 && pct < 55) progressText.textContent = 'Extracting text…';
    if (pct >= 55)            progressText.textContent = 'Building vector index…';
  }, 200);

  try {
    const form = new FormData();
    form.append('file', file);
    const res = await fetch('/api/upload', { method: 'POST', body: form });
    clearInterval(tick);

    if (!res.ok) { const e = await res.json(); throw new Error(e.detail || 'Upload failed.'); }

    const data = await res.json();
    sessionId = data.session_id;

    progressFill.style.width = '100%';
    progressText.textContent = 'Index ready';
    await sleep(480);

    progress.style.display = 'none';
    fileName.textContent = truncate(file.name, 26);
    fileMeta.textContent = `${data.chunks_indexed} segments · ${formatSize(file.size)}`;
    fileCard.style.display = 'flex';
    swapBtn.style.display  = 'block';

    input.disabled = false;
    sendBtn.disabled = false;
    input.placeholder = 'Ask a question about this report…';
    input.focus();
    setStatus('', 'Ready');
  } catch (err) {
    clearInterval(tick);
    progress.style.display = 'none';
    dropZone.style.display = 'block';
    setStatus('error', 'Upload failed');
    toast('Error: ' + err.message, 'error');
  }
}

// ── Composer ──────────────────────────────────────────────────
sendBtn.addEventListener('click', send);
input.addEventListener('keydown', e => {
  if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send(); }
});
input.addEventListener('input', () => {
  input.style.height = 'auto';
  input.style.height = Math.min(input.scrollHeight, 150) + 'px';
});

// prompt triggers (sidebar chips + hero capability cards)
prompts.forEach(el => {
  el.addEventListener('click', () => {
    const q = (el.dataset.prompt || el.textContent).trim();
    if (!sessionId) return toast('Upload a report first to ask questions.', 'info');
    input.value = q;
    input.dispatchEvent(new Event('input'));
    input.focus();
  });
});

async function send() {
  const q = input.value.trim();
  if (!q || !sessionId || busy) return;

  busy = true;
  setStatus('busy', 'Thinking…');
  if (hero && hero.parentNode) hero.remove();

  addUser(q);
  input.value = '';
  input.style.height = 'auto';
  sendBtn.disabled = true;

  const typingEl = addTyping();
  scrollDown();

  try {
    const res = await fetch('/api/ask', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ session_id: sessionId, question: q }),
    });
    typingEl.remove();
    if (!res.ok) { const e = await res.json(); throw new Error(e.detail || 'Request failed.'); }
    const data = await res.json();
    addBot(data.answer, data.citations);
    setStatus('', 'Ready');
  } catch (err) {
    typingEl.remove();
    addError(err.message);
    setStatus('error', 'Error');
  }

  busy = false;
  sendBtn.disabled = false;
  scrollDown();
}

// ── Message builders ──────────────────────────────────────────
function addUser(text) {
  const m = document.createElement('div');
  m.className = 'msg user';
  m.innerHTML = `
    <div class="msg-head"><span class="who">You</span><span class="av">U</span></div>
    <div class="bubble">${esc(text)}</div>`;
  thread.appendChild(m);
}

function addBot(text, citations) {
  const m = document.createElement('div');
  m.className = 'msg bot';

  let cites = '';
  if (citations && citations.length) {
    const rows = citations.map((c, i) => `
      <div class="cite" data-i="${i}">
        <div class="cite-row">
          <span class="cite-badge">Source ${c.source}</span>
          <span class="cite-pg">Page ${c.page}</span>
          <span class="cite-score">${c.score}</span>
          <span class="cite-toggle">show excerpt</span>
        </div>
        <p class="cite-text">${esc(c.excerpt)}</p>
      </div>`).join('');
    cites = `
      <div class="cites">
        <div class="cites-head"><span class="cites-lbl">Sources</span><span class="cites-n">${citations.length}</span></div>
        ${rows}
      </div>`;
  }

  m.innerHTML = `
    <div class="msg-head"><span class="av">AI</span><span class="who">MedReport AI</span></div>
    <div class="bubble">${esc(text)}</div>
    ${cites}`;

  m.querySelectorAll('.cite').forEach(c => {
    c.addEventListener('click', () => {
      const open = c.classList.toggle('open');
      c.querySelector('.cite-toggle').textContent = open ? 'hide excerpt' : 'show excerpt';
    });
  });

  thread.appendChild(m);
}

function addTyping() {
  const m = document.createElement('div');
  m.className = 'msg bot';
  m.innerHTML = `
    <div class="msg-head"><span class="av">AI</span><span class="who">MedReport AI</span></div>
    <div class="typing"><i></i><i></i><i></i></div>`;
  thread.appendChild(m);
  return m;
}

function addError(text) {
  const m = document.createElement('div');
  m.className = 'msg bot';
  m.innerHTML = `
    <div class="msg-head"><span class="av">AI</span><span class="who">MedReport AI</span></div>
    <div class="bubble err">⚠ ${esc(text)}</div>`;
  thread.appendChild(m);
}

// ── Toast ─────────────────────────────────────────────────────
function toast(msg, type = 'info') {
  document.getElementById('toast')?.remove();
  const colors = { error: '#fb7185', info: '#38bdf8', success: '#34d399' };
  const t = document.createElement('div');
  t.id = 'toast';
  t.textContent = msg;
  t.style.cssText = `
    position:fixed; left:50%; bottom:26px; transform:translateX(-50%) translateY(10px);
    background:rgba(14,19,30,.96); backdrop-filter:blur(16px);
    border:1px solid ${colors[type] || 'rgba(255,255,255,.14)'}; border-radius:12px;
    padding:11px 18px; font:500 .82rem var(--font,'Inter',sans-serif); color:#eaf1fb;
    z-index:9999; box-shadow:0 12px 40px rgba(0,0,0,.55); max-width:380px; text-align:center;
    opacity:0; transition:opacity .25s, transform .25s;`;
  document.body.appendChild(t);
  requestAnimationFrame(() => { t.style.opacity = '1'; t.style.transform = 'translateX(-50%) translateY(0)'; });
  setTimeout(() => {
    t.style.opacity = '0'; t.style.transform = 'translateX(-50%) translateY(10px)';
    setTimeout(() => t.remove(), 250);
  }, 3200);
}

// ── Utils ─────────────────────────────────────────────────────
function scrollDown() {
  requestAnimationFrame(() => window.scrollTo({ top: document.body.scrollHeight, behavior: 'smooth' }));
}
function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }
function truncate(s, n) { return s.length > n ? s.slice(0, n - 1) + '…' : s; }
function formatSize(b) {
  if (b < 1024) return b + ' B';
  if (b < 1048576) return (b / 1024).toFixed(0) + ' KB';
  return (b / 1048576).toFixed(1) + ' MB';
}
function esc(s) {
  return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')
          .replace(/"/g,'&quot;').replace(/\n/g,'<br>');
}
