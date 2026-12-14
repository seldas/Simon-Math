const http = require('http');
const fs = require('fs');
const path = require('path');

const ROOT_DIR = __dirname;
const DATA_DIR = path.join(ROOT_DIR, 'data');
const PUBLIC_DIR = path.join(ROOT_DIR, 'public');
const PROBLEMS_FILE = path.join(DATA_DIR, 'problems.json');
const PROGRESS_FILE = path.join(DATA_DIR, 'progress.json');
const CONFIG_FILE = path.join(DATA_DIR, 'config.json');
const ENV_FILE = path.join(ROOT_DIR, '.env');

const CATEGORIES = [
  { id: 'Whole Numbers', zh: '整数与四则' },
  { id: 'Decimals', zh: '小数与换算' },
  { id: 'Fractions', zh: '分数' },
  { id: 'Percentage', zh: '百分数' },
  { id: 'Ratio', zh: '比例' },
  { id: 'Rate', zh: '工作效率与计费' },
  { id: 'Speed', zh: '行程与速度' },
  { id: 'Algebra', zh: '代数' },
  { id: 'Area & Perimeter', zh: '面积与周长' },
  { id: 'Circles', zh: '圆' },
  { id: 'Volume', zh: '体积' },
  { id: 'Angles', zh: '角度' },
  { id: 'Data Analysis', zh: '数据分析' },
  { id: 'Mixed Problems', zh: '综合应用题' }
];

function loadEnv() {
  if (!fs.existsSync(ENV_FILE)) return;
  const lines = fs.readFileSync(ENV_FILE, 'utf8').split(/\r?\n/);
  for (const line of lines) {
    const trimmed = line.trim();
    if (!trimmed || trimmed.startsWith('#')) continue;
    const eqIdx = trimmed.indexOf('=');
    if (eqIdx === -1) continue;
    const key = trimmed.slice(0, eqIdx).trim();
    const val = trimmed.slice(eqIdx + 1).trim().replace(/^["']|["']$/g, '');
    if (key && !(key in process.env)) {
      process.env[key] = val;
    }
  }
}
loadEnv();

const PORT = Number(process.env.PORT) || 3000;

function readJson(filePath, fallback) {
  try {
    if (!fs.existsSync(filePath)) return fallback;
    return JSON.parse(fs.readFileSync(filePath, 'utf8'));
  } catch {
    return fallback;
  }
}

function writeJson(filePath, data) {
  fs.mkdirSync(path.dirname(filePath), { recursive: true });
  fs.writeFileSync(filePath, JSON.stringify(data, null, 2), 'utf8');
}

function getConfig() {
  const fileCfg = readJson(CONFIG_FILE, {});
  return {
    apiKey: fileCfg.apiKey || process.env.GEMINI_API_KEY || '',
    model: fileCfg.model || process.env.GEMINI_MODEL || 'gemini-3.5-flash-lite'
  };
}

function maskKey(key) {
  if (!key) return '';
  if (key.length <= 8) return '****';
  return key.slice(0, 4) + '••••' + key.slice(-4);
}

function sendJson(res, statusCode, payload) {
  const body = JSON.stringify(payload);
  res.writeHead(statusCode, {
    'Content-Type': 'application/json; charset=utf-8',
    'Content-Length': Buffer.byteLength(body)
  });
  res.end(body);
}

function readBody(req) {
  return new Promise((resolve, reject) => {
    let raw = '';
    req.on('data', chunk => {
      raw += chunk;
      if (raw.length > 2 * 1024 * 1024) reject(new Error('Payload too large'));
    });
    req.on('end', () => {
      try {
        resolve(raw ? JSON.parse(raw) : {});
      } catch {
        reject(new Error('Invalid JSON body'));
      }
    });
    req.on('error', reject);
  });
}

async function callGemini(prompt, systemInstruction, apiKey, model, expectJson = false) {
  const url = `https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(model)}:generateContent?key=${encodeURIComponent(apiKey)}`;
  const isGemma = model.startsWith('gemma-');
  const body = {
    ...(isGemma ? {} : { system_instruction: { parts: [{ text: systemInstruction }] } }),
    contents: [{
      role: 'user',
      parts: [{ text: isGemma ? `${systemInstruction}\n\n---\n\n${prompt}` : prompt }]
    }],
    generationConfig: {
      temperature: expectJson ? 0.5 : 0.4,
      ...(expectJson && !isGemma ? { responseMimeType: 'application/json' } : {})
    }
  };

  const resp = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body)
  });

  if (!resp.ok) {
    const errText = await resp.text();
    throw new Error(`Gemini API error (${resp.status}): ${errText.slice(0, 300)}`);
  }

  const data = await resp.json();
  const text = data?.candidates?.[0]?.content?.parts?.[0]?.text;
  if (!text) throw new Error('Empty response from Gemini API');
  if (!expectJson) return text;
  const cleaned = text.replace(/^```(?:json)?\s*/i, '').replace(/\s*```$/i, '').trim();
  return JSON.parse(cleaned);
}

async function handleGenerateProblem(body) {
  const { category = 'Ratio', grade = 5, difficulty = 'Challenging' } = body;
  const cfg = getConfig();
  if (!cfg.apiKey) {
    return {
      error: 'NO_API_KEY',
      message: 'Please add your Gemini API key in ⚙️ Settings to generate unlimited custom problems locally.'
    };
  }

  const catObj = CATEGORIES.find(c => c.id === category) || { id: category, zh: category };
  const systemInstruction = `You are an expert Singapore Math curriculum author writing original Grade ${grade} word problems in the exact style, rigor, and clarity of Marshall Cavendish Education "Primary Mathematics: Challenging Word Problems".

CRITICAL RULES:
1. Verify EVERY arithmetic step twice before outputting so all answers are clean, exact integers or simple exact decimals/fractions.
2. For Circles problems, specify "Taking π = 22/7" or "Taking π = 3.14" and choose numbers that work out cleanly.
3. For Angles problems, describe the geometric figure unambiguously in text so a Grade 5–6 student can sketch it accurately on paper.
4. Output ONLY valid JSON matching this exact schema:
{
  "title": "Short descriptive title",
  "category": "${catObj.id}",
  "category_zh": "${catObj.zh}",
  "grade": ${Number(grade)},
  "difficulty": "${difficulty}",
  "question": "Clear English word problem (2-4 sentences, may include (a) and (b) parts)",
  "question_zh": "Accurate Chinese translation of the question",
  "hint": "1-2 sentence gentle hint without giving away the answer",
  "bar_model": null OR {
    "caption": "Short visual explanation",
    "bars": [
      { "label": "Label", "units": 4, "color": "#4f46e5", "annotation": "short text" }
    ]
  },
  "solution_steps": [
    { "title": "Short step title", "detail": "Clear worked calculation lines (use \\n between lines)" }
  ],
  "final_answer": "Concise final answer with units",
  "key_takeaway": "1-sentence key method or common pitfall to remember"
}
Provide 2 to 5 crystal-clear solution_steps. Use bar_model when helpful (Fractions, Ratio, Percentage, Data Analysis, Mixed Problems) or null for pure Geometry/Algebra/Volume/Circles.`;

  const prompt = `Create 1 brand-new, original Grade ${grade} Singapore Math ${difficulty} Word Problem in the category "${catObj.id}". Make sure the arithmetic is 100% verified and distinct from textbook clichés.`;

  const generated = await callGemini(prompt, systemInstruction, cfg.apiKey, cfg.model, true);
  const problems = readJson(PROBLEMS_FILE, []);
  const newId = `cwp-${catObj.id.toLowerCase().replace(/\s+/g, '-')}-${Date.now().toString(36)}`;

  const fullProblem = {
    id: newId,
    category: catObj.id,
    category_zh: generated.category_zh || catObj.zh,
    grade: Number(generated.grade) || Number(grade),
    difficulty: generated.difficulty || difficulty,
    title: generated.title || `${catObj.id} Challenge`,
    question: generated.question,
    question_zh: generated.question_zh || '',
    hint: generated.hint || '',
    bar_model: generated.bar_model || null,
    solution_steps: Array.isArray(generated.solution_steps) ? generated.solution_steps : [],
    final_answer: String(generated.final_answer || ''),
    key_takeaway: generated.key_takeaway || '',
    generated: true
  };

  problems.unshift(fullProblem);
  writeJson(PROBLEMS_FILE, problems);
  return { problem: fullProblem };
}

async function handleAskQuestion(body) {
  const { problemId, question } = body;
  const cfg = getConfig();
  if (!cfg.apiKey) {
    return {
      error: 'NO_API_KEY',
      message: 'Add your Gemini API key in ⚙️ Settings to ask follow-up questions about any step.'
    };
  }
  const problems = readJson(PROBLEMS_FILE, []);
  const problem = problems.find(p => p.id === problemId);
  if (!problem) return { error: 'NOT_FOUND', message: 'Problem not found.' };

  const systemInstruction = `You are a clear, patient Singapore Math tutor explaining a Grade 5–6 Challenging Word Problem to a student who is working on paper.
Answer their specific question clearly and concisely (in the same language they asked in — Chinese or English). Keep explanations intuitive and concrete.`;

  const prompt = `Problem (${problem.category}, Grade ${problem.grade}):
${problem.question}

Reference Solution Steps:
${(problem.solution_steps || []).map((s, i) => `Step ${i + 1}: ${s.title}\n${s.detail}`).join('\n\n')}
Final Answer: ${problem.final_answer}

Student's question: ${question}`;

  const answer = await callGemini(prompt, systemInstruction, cfg.apiKey, cfg.model, false);
  return { answer };
}

const MIME_TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png'
};

function serveStatic(req, res) {
  let reqPath = req.url.split('?')[0];
  if (reqPath === '/') reqPath = '/index.html';
  const safePath = path.normalize(reqPath).replace(/^(\.\.[/\\])+/, '');
  const filePath = path.join(PUBLIC_DIR, safePath);

  if (!filePath.startsWith(PUBLIC_DIR) || !fs.existsSync(filePath) || fs.statSync(filePath).isDirectory()) {
    res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
    res.end('Not found');
    return;
  }

  const ext = path.extname(filePath).toLowerCase();
  res.writeHead(200, { 'Content-Type': MIME_TYPES[ext] || 'application/octet-stream' });
  fs.createReadStream(filePath).pipe(res);
}

const server = http.createServer(async (req, res) => {
  const urlPath = req.url.split('?')[0];

  try {
    if (req.method === 'GET' && urlPath === '/api/config') {
      const cfg = getConfig();
      return sendJson(res, 200, {
        hasApiKey: Boolean(cfg.apiKey),
        maskedKey: maskKey(cfg.apiKey),
        model: cfg.model
      });
    }

    if (req.method === 'POST' && urlPath === '/api/config') {
      const body = await readBody(req);
      const current = readJson(CONFIG_FILE, {});
      const updated = {
        apiKey: typeof body.apiKey === 'string' && body.apiKey.trim() !== '' ? body.apiKey.trim() : (body.clearKey ? '' : (current.apiKey || '')),
        model: body.model || current.model || 'gemini-3.5-flash-lite'
      };
      writeJson(CONFIG_FILE, updated);
      const cfg = getConfig();
      return sendJson(res, 200, {
        hasApiKey: Boolean(cfg.apiKey),
        maskedKey: maskKey(cfg.apiKey),
        model: cfg.model
      });
    }

    if (req.method === 'GET' && urlPath === '/api/problems') {
      const problems = readJson(PROBLEMS_FILE, []);
      const progress = readJson(PROGRESS_FILE, {});
      const enriched = problems.map(p => ({
        ...p,
        progress: progress[p.id] || { status: 'unsolved', viewedAnswer: false, note: '', timeSeconds: 0 }
      }));
      return sendJson(res, 200, { categories: CATEGORIES, problems: enriched });
    }

    if (req.method === 'POST' && urlPath === '/api/problems/generate') {
      const body = await readBody(req);
      const result = await handleGenerateProblem(body);
      return sendJson(res, result.error ? 400 : 200, result);
    }

    if (req.method === 'POST' && urlPath === '/api/progress') {
      const body = await readBody(req);
      const { problemId, status, viewedAnswer, note, timeSeconds } = body;
      if (!problemId) return sendJson(res, 400, { error: 'Missing problemId' });
      const progress = readJson(PROGRESS_FILE, {});
      const prev = progress[problemId] || {};
      const nowViewed = typeof viewedAnswer === 'boolean' ? viewedAnswer : Boolean(prev.viewedAnswer);
      progress[problemId] = {
        status: status || prev.status || 'unsolved',
        viewedAnswer: nowViewed,
        note: typeof note === 'string' ? note : (prev.note || ''),
        timeSeconds: typeof timeSeconds === 'number' ? timeSeconds : (prev.timeSeconds || 0),
        completedAt: prev.completedAt || (nowViewed ? new Date().toISOString() : null),
        updatedAt: new Date().toISOString()
      };
      writeJson(PROGRESS_FILE, progress);
      return sendJson(res, 200, { ok: true, progress: progress[problemId] });
    }

    if (req.method === 'GET' && urlPath === '/api/admin/stats') {
      const problems = readJson(PROBLEMS_FILE, []);
      const progress = readJson(PROGRESS_FILE, {});

      const catStats = {};
      for (const c of CATEGORIES) {
        catStats[c.id] = {
          category: c.id,
          zh: c.zh,
          total: 0,
          completed: 0,
          mastered: 0,
          review: 0,
          totalTimeSeconds: 0
        };
      }

      const timeLog = [];
      let totalCompleted = 0;
      let totalMastered = 0;
      let totalReview = 0;
      let totalTimeSeconds = 0;

      for (const p of problems) {
        const st = catStats[p.category] || (catStats[p.category] = {
          category: p.category, zh: p.category_zh || '', total: 0, completed: 0, mastered: 0, review: 0, totalTimeSeconds: 0
        });
        st.total += 1;

        const prog = progress[p.id];
        if (prog && (prog.viewedAnswer || prog.status === 'mastered' || prog.status === 'review')) {
          st.completed += 1;
          totalCompleted += 1;
          const t = Number(prog.timeSeconds) || 0;
          st.totalTimeSeconds += t;
          totalTimeSeconds += t;

          if (prog.status === 'mastered') {
            st.mastered += 1;
            totalMastered += 1;
          } else if (prog.status === 'review') {
            st.review += 1;
            totalReview += 1;
          }

          timeLog.push({
            id: p.id,
            title: p.title,
            category: p.category,
            grade: p.grade,
            status: prog.status || 'unsolved',
            viewedAnswer: Boolean(prog.viewedAnswer),
            timeSeconds: t,
            completedAt: prog.completedAt || prog.updatedAt,
            note: prog.note || ''
          });
        }
      }

      timeLog.sort((a, b) => new Date(b.completedAt || 0) - new Date(a.completedAt || 0));

      const categoriesSummary = Object.values(catStats).map(s => ({
        ...s,
        completionRate: s.total > 0 ? Math.round((s.completed / s.total) * 1000) / 10 : 0,
        avgTimeSeconds: s.completed > 0 ? Math.round(s.totalTimeSeconds / s.completed) : 0
      }));

      return sendJson(res, 200, {
        summary: {
          totalProblems: problems.length,
          completedCount: totalCompleted,
          completionRate: problems.length > 0 ? Math.round((totalCompleted / problems.length) * 1000) / 10 : 0,
          masteredCount: totalMastered,
          reviewCount: totalReview,
          totalTimeSeconds,
          avgTimeSeconds: totalCompleted > 0 ? Math.round(totalTimeSeconds / totalCompleted) : 0
        },
        categories: categoriesSummary,
        timeLog
      });
    }

    if (req.method === 'POST' && urlPath === '/api/admin/reset') {
      writeJson(PROGRESS_FILE, {});
      return sendJson(res, 200, { ok: true });
    }

    if (req.method === 'POST' && urlPath === '/api/ask') {
      const body = await readBody(req);
      const result = await handleAskQuestion(body);
      return sendJson(res, result.error ? 400 : 200, result);
    }

    serveStatic(req, res);
  } catch (err) {
    console.error('[Server Error]', err);
    sendJson(res, 500, { error: err.message || 'Internal server error' });
  }
});

server.listen(PORT, '127.0.0.1', () => {
  const cfg = getConfig();
  console.log(`\n  Singapore Math CWP Workbook running at: http://localhost:${PORT}`);
  console.log(`  Gemini Generator: ${cfg.apiKey ? `Enabled (${cfg.model})` : 'Not configured (add API key in Settings to generate new problems)'}\n`);
});
