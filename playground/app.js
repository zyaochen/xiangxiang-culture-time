/* 想想的中国文化与时间长河馆 v1.0 · 零广告离线 PWA 交互引擎 */
(function () {
  "use strict";

  const DATA = window.CULTURE_DATA;
  if (!DATA || !Array.isArray(DATA.festivals)) return;

  const FESTIVALS = DATA.festivals;
  const ZODIAC = DATA.zodiac;
  const IDIOMS = DATA.idioms;
  const MYTHS = DATA.myths || [];
  const HISTORY = DATA.history || [];
  const IDIOM_GROUPS = DATA.idiom_groups || [];
  const MYTH_GROUPS = DATA.myth_groups || [];
  const HISTORY_GROUPS = DATA.history_groups || [];
  const TIME_CARDS = DATA.time_cards;
  const SOLAR_TERMS = DATA.solar_terms || [];
  const SVG_ASSETS = DATA.svgAssets || [];
  const F_BY_ID = Object.fromEntries(FESTIVALS.map((f) => [f.id, f]));
  const Z_BY_ID = Object.fromEntries(ZODIAC.map((z) => [z.id, z]));
  const I_BY_ID = Object.fromEntries(IDIOMS.map((s) => [s.id, s]));
  const M_BY_ID = Object.fromEntries(MYTHS.map((m) => [m.id, m]));
  const H_BY_ID = Object.fromEntries(HISTORY.map((h) => [h.id, h]));
  const GROUP_IDS = Object.fromEntries(IDIOM_GROUPS.map((g) => [g.key, g.ids]));

  const SHELL_CACHE = "xiangxiang-culture-time-shell-v12";
  const MEDIA_CACHE = "xiangxiang-culture-time-media-v2";
  const PROFILE_KEY = "xiangxiang_culture_time_profile_v1";

  function loadProfile() {
    const base = {
      version: "1.0",
      age_band: "age3",
      theme_mode: "day",
      font_size: "md",
      sfx_enabled: true,
      birthday_year: null,
      festival_fav: {},
      zodiac_fav: {},
      idiom_fav: {},
      myth_fav: {},
      history_fav: {},
      quiz_score: { correct: 0, total: 0 },
    };
    try {
      const raw = localStorage.getItem(PROFILE_KEY);
      if (!raw) return base;
      const saved = JSON.parse(raw);
      return {
        ...base,
        ...saved,
        festival_fav: saved.festival_fav && typeof saved.festival_fav === "object" ? saved.festival_fav : {},
        zodiac_fav: saved.zodiac_fav && typeof saved.zodiac_fav === "object" ? saved.zodiac_fav : {},
        idiom_fav: saved.idiom_fav && typeof saved.idiom_fav === "object" ? saved.idiom_fav : {},
        myth_fav: saved.myth_fav && typeof saved.myth_fav === "object" ? saved.myth_fav : {},
        history_fav: saved.history_fav && typeof saved.history_fav === "object" ? saved.history_fav : {},
        quiz_score: saved.quiz_score && typeof saved.quiz_score === "object" ? saved.quiz_score : base.quiz_score,
      };
    } catch (_) {
      return base;
    }
  }
  const profile = loadProfile();
  function saveProfile() {
    try { localStorage.setItem(PROFILE_KEY, JSON.stringify(profile)); } catch (_) {}
  }

  let audioCtx = null;
  function playChime(kind) {
    if (!profile.sfx_enabled) return;
    try {
      const Ctx = window.AudioContext || window.webkitAudioContext;
      if (!Ctx) return;
      if (!audioCtx) audioCtx = new Ctx();
      const t0 = audioCtx.currentTime;
      const seq =
        kind === "win"
          ? [[523.25, 0], [659.25, 0.08], [783.99, 0.16]]
          : kind === "err"
            ? [[220, 0], [196, 0.1]]
            : [[659.25, 0]];
      seq.forEach(([f, d]) => {
        const osc = audioCtx.createOscillator();
        const gain = audioCtx.createGain();
        osc.type = "triangle";
        osc.frequency.value = f;
        gain.gain.setValueAtTime(0.12, t0 + d);
        gain.gain.exponentialRampToValueAtTime(0.001, t0 + d + 0.18);
        osc.connect(gain);
        gain.connect(audioCtx.destination);
        osc.start(t0 + d);
        osc.stop(t0 + d + 0.19);
      });
    } catch (_) {}
  }

  // ---------- Gentle Neural Voice + Smart Speech Engine ----------
  let voicePlayer = null;
  let cachedVoices = [];
  let speakSeq = 0;
  function refreshVoices() {
    if (!("speechSynthesis" in window)) return;
    try { cachedVoices = window.speechSynthesis.getVoices() || []; } catch (_) { cachedVoices = []; }
  }
  if ("speechSynthesis" in window) {
    refreshVoices();
    try { window.speechSynthesis.addEventListener("voiceschanged", refreshVoices); } catch (_) {}
  }
  function pickGentleVoice() {
    if (!cachedVoices.length) refreshVoices();
    const pool = cachedVoices.filter((v) => (v.lang || "").toLowerCase().startsWith("zh"));
    if (!pool.length) return null;
    const ranks = [/xiaoxiao/i, /yunxi/i, /tingting.*enhanced|tingting.*premium/i, /ting-?ting/i, /siri/i, /google.*普通话|google.*中文/i];
    for (const rx of ranks) {
      const hit = pool.find((v) => rx.test(v.name || ""));
      if (hit) return hit;
    }
    return pool.find((v) => !/compact|novelty|bad|boing|albert/i.test(v.name || "")) || pool[0];
  }
  function playVoiceClip(stem, onEnd = null) {
    stopSpeak();
    try {
      voicePlayer = new Audio(`./audio/voice/${stem}.mp3`);
      voicePlayer.volume = 0.92;
      if (onEnd) { voicePlayer.onended = onEnd; voicePlayer.onerror = onEnd; }
      voicePlayer.play().catch(() => { if (onEnd) onEnd(); });
    } catch (_) { if (onEnd) onEnd(); }
  }
  function splitChunks(text) {
    const clean = String(text || "").replace(/\s+/g, " ").trim();
    if (!clean) return [];
    const parts = clean.split(/(?<=[。！？!?；;\n])/).map((s) => s.trim()).filter(Boolean);
    const out = [];
    for (const p of parts) {
      if (p.length <= 85) out.push(p);
      else for (let i = 0; i < p.length; i += 80) out.push(p.slice(i, i + 80));
    }
    return out.length ? out : [clean];
  }
  function speakText(text, onEnd = null) {
    stopSpeak();
    if (!("speechSynthesis" in window)) {
      if (onEnd) onEnd();
      return;
    }
    const chunks = splitChunks(text);
    if (!chunks.length) { if (onEnd) onEnd(); return; }
    const seq = ++speakSeq;
    const chosen = pickGentleVoice();
    let idx = 0;
    const next = () => {
      if (seq !== speakSeq) return;
      if (idx >= chunks.length) { if (onEnd) onEnd(); return; }
      const u = new SpeechSynthesisUtterance(chunks[idx++]);
      u.lang = "zh-CN";
      if (chosen) u.voice = chosen;
      u.rate = 0.88;
      u.pitch = 1.0;
      u.onend = next;
      u.onerror = next;
      window.speechSynthesis.speak(u);
    };
    next();
  }
  function stopSpeak() {
    speakSeq += 1;
    if (voicePlayer) {
      try { voicePlayer.pause(); voicePlayer.currentTime = 0; } catch (_) {}
      voicePlayer = null;
    }
    try { if ("speechSynthesis" in window) window.speechSynthesis.cancel(); } catch (_) {}
  }

  function applyTheme() {
    if (window.XXCore) {
      const sh = window.XXCore.getShared();
      profile.theme_mode = sh.theme;
      profile.font_size = sh.font;
    }
    document.body.classList.toggle("night", profile.theme_mode === "night");
    document.body.classList.toggle("sepia", profile.theme_mode === "sepia");
    document.body.classList.toggle("font-lg", profile.font_size === "lg");
    document.body.classList.toggle("font-xl", profile.font_size === "xl");
    saveProfile();
  }
  function cycleTheme() {
    const seq = ["day", "sepia", "night"];
    const idx = seq.indexOf(profile.theme_mode);
    profile.theme_mode = seq[(idx + 1) % seq.length];
    if (window.XXCore) window.XXCore.setShared({ theme: profile.theme_mode });
    applyTheme();
    const names = { day: "☀️ 无波点暖纸", sepia: "🍑 暖杏护眼", night: "🌙 柔和暗夜" };
    announce(`已切换到 ${names[profile.theme_mode]}`);
  }
  function cycleFont() {
    const seq = ["md", "lg", "xl"];
    const idx = seq.indexOf(profile.font_size);
    profile.font_size = seq[(idx + 1) % seq.length];
    if (window.XXCore) window.XXCore.setShared({ font: profile.font_size });
    applyTheme();
    const names = { md: "标准", lg: "大字", xl: "特大" };
    announce(`已切换到 ${names[profile.font_size]}字号`);
  }
  function announce(text) {
    let el = document.getElementById("ann-banner");
    if (!el) {
      el = document.createElement("div");
      el.id = "ann-banner";
      el.style.cssText = "position:fixed;top:0;left:0;right:0;z-index:5000;background:var(--accent);color:#fff;font-weight:800;font-size:0.9rem;padding:0.42rem 1rem;text-align:center;opacity:0;transition:opacity 0.3s;";
      document.body.appendChild(el);
    }
    el.textContent = text;
    el.style.opacity = "1";
    setTimeout(() => { el.style.opacity = "0"; }, 1100);
  }

  const tabBtns = Array.from(document.querySelectorAll(".tab-btn"));
  const panels = Array.from(document.querySelectorAll(".panel"));
  function activateTab(id) {
    tabBtns.forEach((b) => b.classList.toggle("active", b.dataset.tab === id));
    panels.forEach((p) => p.classList.toggle("active", p.id === `panel-${id}`));
  }
  tabBtns.forEach((b) => b.addEventListener("click", () => activateTab(b.dataset.tab)));

  // ---------- Offline pack (dual-cache: shell + persistent media) ----------
  const offlineBtn = document.getElementById("btn-offline-pack");
  let offlineBusy = false;
  if (offlineBtn) {
    offlineBtn.addEventListener("click", async () => {
      if (offlineBusy) return;
      offlineBusy = true;
      const shellUrls = [
        "./", "./index.html", "./style.css", "./xx_core.css", "./xx_core.js",
        "./data.js", "./app.js", "./manifest.json",
        "./icons/icon.svg", "./icons/icon-192.png", "./icons/icon-512.png", "./icons/apple-touch-icon.png",
      ];
      const mediaUrls = [...SVG_ASSETS];
      try {
        if (window.XXCore) {
          await window.XXCore.downloadOfflinePack({
            shellCacheName: SHELL_CACHE,
            mediaCacheName: MEDIA_CACHE,
            shellUrls,
            mediaUrls,
            button: offlineBtn,
            onDone: (r) => announce(`✅ 离线包已就绪（${r.okCount} 件），现在可以开飞行模式玩耍`),
          });
        }
      } finally {
        offlineBusy = false;
      }
    });
  }

  // ---------- Tonight strip 19-21 ----------
  function renderTonightStrip() {
    const strip = document.getElementById("tonight-strip");
    if (!strip) return;
    const now = new Date();
    const h = now.getHours();
    if (h < 19 || h > 21) { strip.style.display = "none"; return; }
    strip.style.display = "flex";
    const fIdx = (now.getDate() + now.getMonth() * 7) % FESTIVALS.length;
    const f = FESTIVALS[fIdx];
    const z = ZODIAC[now.getDate() % ZODIAC.length];
    strip.innerHTML = `
      <div>
        <strong style="font-size:0.92rem;">🌙 今晚 3 分钟中华文化奇妙夜</strong>
        <div style="font-size:0.82rem;color:var(--muted);margin-top:0.15rem;">
          看看「${f.name}」 · 认认 ${z.emoji} ${z.name} · 玩一玩本周的成语小故事
        </div>
      </div>
      <div style="display:flex;gap:0.5rem;">
        <button class="pill-btn" id="btn-tonight-go" type="button">✨ 与爸爸妈妈开始 3 分钟</button>
      </div>`;
    document.getElementById("btn-tonight-go").addEventListener("click", () => {
      openDetail({ kind: "festival", item: f });
      playChime("ok");
    });
  }

  // ---------- TAB 1: Festivals ----------
  let festivalFilter = { q: "", season: "all" };

  function renderSeasonChips() {
    const box = document.getElementById("season-chips");
    if (!box) return;
    const springSummer = FESTIVALS.filter((f) => f.name.startsWith("春") || f.name.startsWith("元") || f.name.startsWith("清") || f.name.startsWith("端") || f.name.startsWith("立"));
    const cats = ["all", "春夏", "秋冬"];
    box.innerHTML = cats
      .map((c) => {
        const label = c === "all" ? "全部 12" : c === "春夏" ? `春天 ${springSummer.length}` : `秋冬 ${FESTIVALS.length - springSummer.length}`;
        return `<button class="chip" data-season="${c}" type="button">${label}</button>`;
      })
      .join("");
    box.querySelectorAll(".chip").forEach((chip) => {
      chip.addEventListener("click", () => {
        festivalFilter.season = chip.dataset.season;
        box.querySelectorAll(".chip").forEach((c) => c.classList.toggle("active", c === chip));
        renderFestivals();
      });
    });
    box.querySelector(".chip[data-season='all']")?.classList.add("active");
  }

  function isSpringSummer(f) {
    return f.name.startsWith("春") || f.name.startsWith("元") || f.name.startsWith("清") || f.name.startsWith("端") || f.name.startsWith("立");
  }

  function festivalsFiltered() {
    let list = FESTIVALS.slice();
    if (festivalFilter.season === "春夏") list = list.filter(isSpringSummer);
    if (festivalFilter.season === "秋冬") list = list.filter((f) => !isSpringSummer(f));
    if (festivalFilter.q) {
      const q = festivalFilter.q.toLowerCase();
      list = list.filter((f) => (f.name + f.food + f.age3 + f.age4 + f.age5).toLowerCase().includes(q));
    }
    return list;
  }

  function renderFestivals() {
    const grid = document.getElementById("festival-grid");
    if (!grid) return;
    const list = festivalsFiltered();
    const age = profile.age_band;
    grid.innerHTML = list
      .map((f) => `
      <button class="entry-card" data-fid="${f.id}" type="button">
        <div class="entry-thumb-wrap" style="padding:0;overflow:hidden;background:var(--surface-soft);">
          ${f.card_svg ? `<img src="${f.card_svg}" alt="${f.name}" loading="lazy" style="width:100%;height:100%;object-fit:contain;background:#ffffff;display:block;">` : `<span style="font-size:3.2rem;">${f.emoji}</span>`}
          ${profile.festival_fav[f.id] ? '<span class="stamp-badge">⭐ 收藏</span>' : ""}
          <span class="code-badge">${f.code}</span>
        </div>
        <div class="entry-body">
          <div class="entry-title-row">
            <div class="entry-name">${f.name}</div>
          </div>
          <div class="entry-en">${f.lunar_date}</div>
          <div class="entry-snippet">${f[age] || f.age3}</div>
          <div class="entry-tags">
            <span class="mini-tag">${f.lunar_date}</span>
            <span class="mini-tag">${f.food}</span>
          </div>
        </div>
      </button>`)
      .join("");
    grid.querySelectorAll(".entry-card").forEach((card) => {
      card.addEventListener("click", () => openDetail({ kind: "festival", item: F_BY_ID[card.dataset.fid] }));
    });
    document.getElementById("festival-count").textContent = `共 ${list.length} 个节日`;
    document.getElementById("festival-fav-stat").textContent = `已收藏 ${Object.keys(profile.festival_fav).length} 个`;
  }

  // ---------- TAB 2: Zodiac ----------
  let zodiacCat = "all";
  function zodiacFiltered() {
    if (zodiacCat === "all") return ZODIAC;
    const firstHalf = ZODIAC.slice(0, 6);
    return zodiacCat === "first" ? firstHalf : ZODIAC.slice(6);
  }

  function renderZodiac() {
    const grid = document.getElementById("zodiac-grid");
    if (!grid) return;
    const list = zodiacFiltered();
    const age = profile.age_band;
    grid.innerHTML = list
      .map((z) => `
      <button class="entry-card" data-zid="${z.id}" type="button">
        <div class="entry-thumb-wrap" style="padding:0;overflow:hidden;background:var(--surface-soft);">
          ${z.card_svg ? `<img src="${z.card_svg}" alt="${z.name}" loading="lazy" style="width:100%;height:100%;object-fit:contain;background:#ffffff;display:block;">` : `<span style="font-size:3.2rem;">${z.emoji}</span>`}
          ${profile.zodiac_fav[z.id] ? '<span class="stamp-badge">💖 我的属相</span>' : ""}
          <span class="code-badge">${z.code}</span>
        </div>
        <div class="entry-body">
          <div class="entry-title-row">
            <div class="entry-name">${z.name}</div>
          </div>
          <div class="entry-en">${z.year_cycle}</div>
          <div class="entry-snippet">${z[age] || z.age3}</div>
          <div class="entry-tags">
            <span class="mini-tag">${z.moral_lesson}</span>
          </div>
        </div>
      </button>`)
      .join("");
    grid.querySelectorAll(".entry-card").forEach((card) => {
      card.addEventListener("click", () => openDetail({ kind: "zodiac", item: Z_BY_ID[card.dataset.zid] }));
    });
    document.getElementById("zodiac-count").textContent = `共 ${list.length} 只 · 已收藏 ${Object.keys(profile.zodiac_fav).length} 只`;
    document.getElementById("zodiac-fav-stat").textContent = `我设的生日 ${profile.birthday_year ? "🐉 " + profile.birthday_year + " 年" : "未设置"}`;
  }

  // ---------- TAB 3: Idioms ----------
  let idiomFilter = { q: "", stage: "all" };

  function renderIdiomChips() {
    const box = document.getElementById("idiom-chips");
    if (!box) return;
    const cats = [
      ["all", `全部 ${IDIOMS.length}`],
      ...IDIOM_GROUPS.map((g) => [g.key, `${g.label} ${g.ids.length}`]),
    ];
    box.innerHTML = cats
      .map(([c, label]) => `<button class="chip" data-idiom-stage="${c}" type="button">${label}</button>`)
      .join("");
    box.querySelectorAll(".chip").forEach((chip) => {
      chip.addEventListener("click", () => {
        idiomFilter.stage = chip.dataset.idiomStage;
        box.querySelectorAll(".chip").forEach((c) => c.classList.toggle("active", c === chip));
        renderIdioms();
      });
    });
    box.querySelector(".chip[data-idiom-stage='all']")?.classList.add("active");
  }

  function idiomsFiltered() {
    let list = IDIOMS.slice();
    if (idiomFilter.stage !== "all") {
      const ids = GROUP_IDS[idiomFilter.stage] || [];
      list = list.filter((s) => ids.includes(s.id));
    }
    if (idiomFilter.q) {
      const q = idiomFilter.q.toLowerCase();
      list = list.filter((s) => (s.idiom + s.moral_lesson + s.fable_story).toLowerCase().includes(q));
    }
    return list;
  }

  function renderIdioms() {
    const grid = document.getElementById("idiom-grid");
    if (!grid) return;
    const list = idiomsFiltered();
    grid.innerHTML = list
      .map((s) => `
      <button class="entry-card" data-iid="${s.id}" type="button">
        <div class="entry-thumb-wrap" style="padding:0;overflow:hidden;background:var(--surface-soft);">
          ${s.card_svg ? `<img src="${s.card_svg}" alt="${s.idiom}" loading="lazy" style="width:100%;height:100%;object-fit:contain;background:#ffffff;display:block;">` : `<span style="font-size:3.2rem;">${s.emoji}</span>`}
          ${profile.idiom_fav[s.id] ? '<span class="stamp-badge">⭐ 收藏</span>' : ""}
          <span class="code-badge">${s.code}</span>
        </div>
        <div class="entry-body">
          <div class="entry-title-row">
            <div class="entry-name">${s.idiom}</div>
          </div>
          <div class="entry-en">${s.source_dynasty}</div>
          <div class="entry-snippet">${s.age3_meaning}</div>
          <div class="entry-tags">
            <span class="mini-tag">${s.source_dynasty}</span>
          </div>
        </div>
      </button>`)
      .join("");
    grid.querySelectorAll(".entry-card").forEach((card) => {
      card.addEventListener("click", () => openDetail({ kind: "idiom", item: I_BY_ID[card.dataset.iid] }));
    });
    document.getElementById("idiom-count").textContent = `共 ${list.length} 句成语`;
    document.getElementById("idiom-fav-stat").textContent = `已收藏 ${Object.keys(profile.idiom_fav).length} 句`;
  }

  // ---------- TAB 3.2: Myths ----------
  let mythFilter = { q: "", group: "all" };
  function renderMythChips() {
    const box = document.getElementById("myth-chips");
    if (!box) return;
    const cats = [
      ["all", `全部 ${MYTHS.length}`],
      ...MYTH_GROUPS.map((g) => [g.key, `${g.label} ${g.ids.length}`]),
    ];
    box.innerHTML = cats
      .map(([c, label]) => `<button class="chip" data-myth-group="${c}" type="button">${label}</button>`)
      .join("");
    box.querySelectorAll(".chip").forEach((chip) => {
      chip.addEventListener("click", () => {
        mythFilter.group = chip.dataset.mythGroup;
        box.querySelectorAll(".chip").forEach((c) => c.classList.toggle("active", c === chip));
        renderMyths();
      });
    });
    box.querySelector(".chip[data-myth-group='all']")?.classList.add("active");
  }
  function mythsFiltered() {
    let list = MYTHS.slice();
    if (mythFilter.group !== "all") {
      const g = MYTH_GROUPS.find((x) => x.key === mythFilter.group);
      const ids = g ? g.ids : [];
      list = list.filter((m) => ids.includes(m.id));
    }
    if (mythFilter.q) {
      const q = mythFilter.q.toLowerCase();
      list = list.filter((m) => (m.name + m.moral_lesson + m.story).toLowerCase().includes(q));
    }
    return list;
  }
  function renderMyths() {
    const grid = document.getElementById("myth-grid");
    if (!grid) return;
    const list = mythsFiltered();
    grid.innerHTML = list
      .map((m) => `
      <button class="entry-card" data-mid="${m.id}" type="button">
        <div class="entry-thumb-wrap" style="padding:0;overflow:hidden;background:var(--surface-soft);">
          ${m.card_svg ? `<img src="${m.card_svg}" alt="${m.name}" loading="lazy" style="width:100%;height:100%;object-fit:contain;background:#ffffff;display:block;">` : `<span style="font-size:3.2rem;">${m.emoji}</span>`}
          ${profile.myth_fav[m.id] ? '<span class="stamp-badge">⭐ 收藏</span>' : ""}
          <span class="code-badge">${m.code}</span>
        </div>
        <div class="entry-body">
          <div class="entry-title-row">
            <div class="entry-name">${m.name}</div>
          </div>
          <div class="entry-en">${m.source}</div>
          <div class="entry-snippet">${m.age3}</div>
          <div class="entry-tags">
            <span class="mini-tag">${m.moral_lesson}</span>
          </div>
        </div>
      </button>`)
      .join("");
    grid.querySelectorAll(".entry-card").forEach((card) => {
      card.addEventListener("click", () => openDetail({ kind: "myth", item: M_BY_ID[card.dataset.mid] }));
    });
    document.getElementById("myth-count").textContent = `共 ${list.length} 个神话`;
    document.getElementById("myth-fav-stat").textContent = `已收藏 ${Object.keys(profile.myth_fav).length} 个`;
  }

  // ---------- TAB 3.25: History ----------
  let historyFilter = { q: "", group: "all" };
  function renderHistoryChips() {
    const box = document.getElementById("history-chips");
    if (!box) return;
    const cats = [
      ["all", `全部 ${HISTORY.length}`],
      ...HISTORY_GROUPS.map((g) => [g.key, `${g.label} ${g.ids.length}`]),
    ];
    box.innerHTML = cats
      .map(([c, label]) => `<button class="chip" data-history-group="${c}" type="button">${label}</button>`)
      .join("");
    box.querySelectorAll(".chip").forEach((chip) => {
      chip.addEventListener("click", () => {
        historyFilter.group = chip.dataset.historyGroup;
        box.querySelectorAll(".chip").forEach((c) => c.classList.toggle("active", c === chip));
        renderHistory();
      });
    });
    box.querySelector(".chip[data-history-group='all']")?.classList.add("active");
  }
  function historyFiltered() {
    let list = HISTORY.slice();
    if (historyFilter.group !== "all") {
      const g = HISTORY_GROUPS.find((x) => x.key === historyFilter.group);
      const ids = g ? g.ids : [];
      list = list.filter((h) => ids.includes(h.id));
    }
    if (historyFilter.q) {
      const q = historyFilter.q.toLowerCase();
      list = list.filter((h) => (h.title + h.moral_lesson + h.story).toLowerCase().includes(q));
    }
    return list;
  }
  function renderHistory() {
    const grid = document.getElementById("history-grid");
    if (!grid) return;
    const list = historyFiltered();
    grid.innerHTML = list
      .map((h) => `
      <button class="entry-card" data-hid="${h.id}" type="button">
        <div class="entry-thumb-wrap" style="padding:0;overflow:hidden;background:var(--surface-soft);">
          ${h.card_svg ? `<img src="${h.card_svg}" alt="${h.title}" loading="lazy" style="width:100%;height:100%;object-fit:contain;background:#ffffff;display:block;">` : `<span style="font-size:3.2rem;">${h.emoji}</span>`}
          ${profile.history_fav[h.id] ? '<span class="stamp-badge">⭐ 收藏</span>' : ""}
          <span class="code-badge">${h.code}</span>
        </div>
        <div class="entry-body">
          <div class="entry-title-row">
            <div class="entry-name">${h.title}</div>
          </div>
          <div class="entry-en">${h.era}</div>
          <div class="entry-snippet">${h.age3}</div>
          <div class="entry-tags">
            <span class="mini-tag">${h.moral_lesson}</span>
          </div>
        </div>
      </button>`)
      .join("");
    grid.querySelectorAll(".entry-card").forEach((card) => {
      card.addEventListener("click", () => openDetail({ kind: "history", item: H_BY_ID[card.dataset.hid] }));
    });
    document.getElementById("history-count").textContent = `共 ${list.length} 个历史故事`;
    document.getElementById("history-fav-stat").textContent = `已收藏 ${Object.keys(profile.history_fav).length} 个`;
  }

  // ---------- TAB 3.5: 24 Solar Terms ----------
  let solarSeason = "all";
  function currentSolarIndex() {
    const now = new Date();
    const m = now.getMonth() + 1;
    const d = now.getDate();
    // Rough mapping: Jan(23,24), Feb(1,2), Mar(3,4), ..., Dec(21,22)
    const pairStart = ((m + 10) % 12) * 2;
    return (pairStart + (d >= 16 ? 1 : 0)) % Math.max(1, SOLAR_TERMS.length);
  }
  function renderSolarTerms() {
    const grid = document.getElementById("solar-grid");
    if (!grid || !SOLAR_TERMS.length) return;
    const curIdx = currentSolarIndex();
    const curTerm = SOLAR_TERMS[curIdx];
    const hint = document.getElementById("solar-now-hint");
    if (hint && curTerm) {
      hint.textContent = `当前时节附近：${curTerm.emoji} ${curTerm.name}（${curTerm.date}）`;
    }
    const list = solarSeason === "all" ? SOLAR_TERMS : SOLAR_TERMS.filter((t) => t.season === solarSeason);
    grid.innerHTML = list
      .map((t) => {
        const isNow = curTerm && t.id === curTerm.id;
        return `<article class="entry-card" data-solar-id="${t.id}" style="text-align:left;cursor:pointer;${isNow ? "border:2px solid var(--accent);" : ""}">
          ${t.card_svg ? `<div class="entry-thumb" style="background:#ffffff;"><img src="${t.card_svg}" alt="${t.name}" loading="lazy" style="width:100%;height:100%;object-fit:contain;display:block;"></div>` : ""}
          <div class="entry-body">
            <div class="entry-title-row">
              <div class="entry-name">${t.emoji} ${t.index} · ${t.name} <span style="font-size:0.78rem;color:var(--muted);font-weight:600;">${t.pinyin}</span></div>
              ${isNow ? '<span class="mini-tag" style="background:var(--accent);color:#fff;">🌟 当前时节</span>' : `<span class="mini-tag">${t.season}季</span>`}
            </div>
            <div class="entry-en">📅 公历 ${t.date}</div>
            <div class="entry-snippet" style="margin-top:0.35rem;"><strong>👶 一句话：</strong>${t.one_line}</div>
            <div style="font-size:0.8rem;color:var(--muted);margin-top:0.35rem;line-height:1.55;">
              <div><strong>🌿 三候：</strong>${t.phenology}</div>
              <div style="margin-top:0.2rem;"><strong>🍽️ 应季味：</strong>${t.food}</div>
              <div style="margin-top:0.2rem;"><strong>🔬 小实验：</strong>${t.activity}</div>
              <div style="margin-top:0.2rem;"><strong>🎵 诗词：</strong>${t.poem}</div>
            </div>
          </div>
        </article>`;
      })
      .join("");
    grid.querySelectorAll("[data-solar-id]").forEach((el) => {
      el.addEventListener("click", () => {
        const t = SOLAR_TERMS.find((x) => x.id === el.dataset.solarId);
        if (t) speak(`${t.name}，${t.one_line} ${t.phenology} 亲子小实验：${t.activity}`);
      });
    });
  }
  document.querySelectorAll("[data-solar-season]").forEach((btn) => {
    btn.addEventListener("click", () => {
      solarSeason = btn.dataset.solarSeason;
      document.querySelectorAll("[data-solar-season]").forEach((b) => b.classList.toggle("active", b === btn));
      renderSolarTerms();
    });
  });

  // ---------- TAB 4: Time long river ----------
  function renderTimeCards() {
    const track = document.getElementById("time-track");
    if (!track) return;
    track.innerHTML = TIME_CARDS.map((t) => {
      const [ancient, modern] = t.flip_label.split(" vs ");
      return `<div class="time-card" data-tid="${t.id}">
        ${t.card_svg ? `<img src="${t.card_svg}" alt="${t.title}" loading="lazy" style="width:100%;border-radius:10px;margin-bottom:0.45rem;display:block;">` : ""}
        <div class="lbl">${t.code} · ${t.title}</div>
        <div class="pair">
          <div class="cell">${ancient}</div>
          <div class="cell">${modern}</div>
        </div>
        <div style="font-size:0.78rem;color:var(--muted);">点我查看古今对比</div>
      </div>`;
    }).join("");
    track.querySelectorAll(".time-card").forEach((card) => {
      card.addEventListener("click", () => {
        const t = TIME_CARDS.find((x) => x.id === card.dataset.tid);
        if (!t) return;
        openDetail({ kind: "time_card", item: t });
      });
    });
  }

  // ---------- Detail Modal ----------
  let currentDetail = null;
  function openDetail(payload) {
    if (!payload) return;
    currentDetail = payload;
    const { kind, item } = payload;
    const title =
      kind === "festival" ? item.name :
      kind === "zodiac" ? `${item.emoji} ${item.name}` :
      kind === "idiom" ? item.idiom :
      kind === "myth" ? `${item.emoji} ${item.name}` :
      kind === "history" ? `${item.emoji} ${item.title}` :
      item.title;
    const sub =
      kind === "festival" ? item.lunar_date :
      kind === "zodiac" ? `${item.year_cycle}` :
      kind === "idiom" ? `出自 ${item.source_dynasty}` :
      kind === "myth" ? `神话 · ${item.source}` :
      kind === "history" ? `历史 · ${item.era}` :
      `古今对比 · ${item.flip_label}`;
    document.getElementById("modal-title").textContent = title;
    document.getElementById("modal-sub").textContent = sub;

    const age = profile.age_band;
    const otherAges = ["age3", "age4", "age5"].filter((a) => a !== age);
    const otherHtml = (kind === "festival" || kind === "zodiac")
      ? otherAges
          .map((a) => {
            const label = { age3: "3 岁", age4: "4 岁", age5: "5-6 岁" }[a];
            return `<details class="other-ages"><summary>👶 ${label}</summary><div style="margin-top:0.5rem;font-size:0.84rem;">${item[a]}</div></details>`;
          })
          .join("")
      : "";

    const cardArtHtml = item.card_svg
      ? `<img src="${item.card_svg}" alt="${title}" style="width:100%;max-height:240px;object-fit:contain;border-radius:14px;margin-bottom:0.65rem;display:block;">`
      : `<div style="font-size:4.4rem;text-align:center;margin-bottom:0.45rem;">${item.emoji || "🏮"}</div>`;
    let bodyHtml = "";
    if (kind === "festival") {
      bodyHtml = `
        ${cardArtHtml}
        <div class="age-box highlight"><strong>${age === "age3" ? "👶 3 岁" : age === "age4" ? "🤔 4 岁" : "🔬 5-6 岁"}</strong> ${item[age]}</div>
        ${otherHtml}
        <div class="info-grid">
          <div class="info-tile"><strong>🍽️ 这天该吃</strong><br>${item.food}</div>
          <div class="info-tile"><strong>✨ 哇！冷知识</strong><br>${item.fun_fact}</div>
          <div class="info-tile"><strong>🏠 亲子互动</strong><br>${item.interaction}</div>
          <div class="info-tile"><strong>🌈 节日配色</strong><br>${item.color_word}</div>
        </div>`;
    } else if (kind === "zodiac") {
      bodyHtml = `
        ${cardArtHtml}
        <div class="age-box highlight"><strong>${age === "age3" ? "👶 3 岁" : age === "age4" ? "🤔 4 岁" : "🔬 5-6 岁"}</strong> ${item[age]}</div>
        ${otherHtml}
        <div class="info-grid">
          <div class="info-tile"><strong>🧠 这是给我的道德启示</strong><br>${item.moral_lesson}</div>
          <div class="info-tile"><strong>✨ 冷知识</strong><br>${item.fun_fact}</div>
          <div class="info-tile"><strong>🌈 专属色彩</strong><br>${item.color_word}</div>
        </div>`;
    } else if (kind === "idiom") {
      bodyHtml = `
        ${cardArtHtml}
        <div class="age-box highlight"><strong>📖 寓言小故事</strong><br>${item.fable_story}</div>
        <div class="info-grid">
          <div class="info-tile"><strong>👶 孩子的画面</strong><br>${item.age3_meaning}</div>
          <div class="info-tile"><strong>🧠 道德启示</strong><br>${item.moral_lesson}</div>
          <div class="info-tile"><strong>📜 出自</strong><br>${item.source_dynasty}</div>
        </div>`;
    } else if (kind === "myth" || kind === "history") {
      bodyHtml = `
        ${cardArtHtml}
        <div class="age-box highlight"><strong>📖 ${kind === "myth" ? "神话小故事" : "历史小故事"}</strong><br>${item.story}</div>
        <div class="info-grid">
          <div class="info-tile"><strong>👶 孩子的画面</strong><br>${item.age3}</div>
          <div class="info-tile"><strong>🧠 道德启示</strong><br>${item.moral_lesson}</div>
          <div class="info-tile"><strong>📜 出自</strong><br>${kind === "myth" ? item.source : item.era}</div>
          <div class="info-tile"><strong>🌈 专属色彩</strong><br>${item.color_word}</div>
        </div>`;
    } else {
      const [ancient, modern] = item.flip_label.split(" vs ");
      bodyHtml = `
        ${cardArtHtml}
        <div class="info-grid">
          <div class="info-tile"><strong>${ancient}</strong><br>古代中华民族的智慧</div>
          <div class="info-tile"><strong>${modern}</strong><br>现代科技新时代</div>
        </div>
        <div class="age-box highlight"><strong>📖 ${item.title}</strong><br>${item.description}</div>`;
    }

    const deepHtml = (item.habitat || item.era_background)
      ? `<div class="info-grid" style="margin-top:0.55rem;">
          ${item.habitat ? `<div class="info-tile"><strong>🌏 文化氛围</strong><br>${item.habitat}</div>` : ""}
          ${item.era_background ? `<div class="info-tile"><strong>📜 时代背景</strong><br>${item.era_background}</div>` : ""}
        </div>`
      : "";
    const magHtml = Array.isArray(item.magnifier_3) && item.magnifier_3.length
      ? `<div class="info-tile" style="margin-top:0.55rem;"><strong>🔍 放大镜 3 个特征</strong><ul style="margin:0.35rem 0 0 1.1rem;padding:0;line-height:1.6;">${item.magnifier_3.map((x) => `<li>${x}</li>`).join("")}</ul></div>`
      : "";
    const moreHtml = (item.poem_or_song || item.hands_on || item.safety_tip)
      ? `<div class="info-grid" style="margin-top:0.55rem;">
          ${item.poem_or_song ? `<div class="info-tile"><strong>🎵 古诗与歌谣</strong><br>${item.poem_or_song}</div>` : ""}
          ${item.hands_on ? `<div class="info-tile"><strong>🎨 亲子手工/游戏</strong><br>${item.hands_on}</div>` : ""}
        </div>
        ${item.safety_tip ? `<div class="info-tile" style="margin-top:0.55rem;"><strong>🛡️ 文化礼仪与小提醒</strong><br>${item.safety_tip}</div>` : ""}`
      : "";
    const qa = item.parent_qa && Array.isArray(item.parent_qa.options) && item.parent_qa.options.length === 3 ? item.parent_qa : null;
    const qaHtml = qa
      ? `<div class="info-tile" style="margin-top:0.65rem;border:1.5px dashed var(--accent);">
          <strong>❓ 亲子小问答：${qa.q}</strong>
          <div style="display:flex;flex-wrap:wrap;gap:0.45rem;margin-top:0.5rem;">
            ${qa.options.map((opt, idx) => `<button class="pill-btn modal-qa-opt" data-idx="${idx}" type="button">${["A", "B", "C"][idx]}. ${opt}</button>`).join("")}
          </div>
          <div id="modal-qa-res" style="margin-top:0.45rem;font-size:0.86rem;font-weight:700;"></div>
        </div>`
      : "";

    const retellHtml = ["idiom", "myth", "history", "festival", "zodiac"].includes(kind)
      ? `<div class="info-tile" style="margin-top:0.65rem;background:#f0fdf4;border:1.5px dashed #16a34a;">
          <strong>🗣️ 3 步复述练表达（爸妈带孩子把「听故事」变成「讲故事」）</strong>
          <ol style="margin:0.35rem 0 0 1.1rem;padding:0;font-size:0.84rem;line-height:1.6;">
            <li><b>🌱 小班一句话</b>：这个故事的主角是谁？最可爱/最厉害的是哪一幕？</li>
            <li><b>🌼 中班说因果</b>：它遇到了什么难题？后来用了什么办法解决的？</li>
            <li><b>🚀 大班当小老师</b>：请想想合上屏幕，把这个故事完整讲给爸爸或爷爷奶奶听！</li>
          </ol>
        </div>`
      : "";

    document.getElementById("modal-body").innerHTML = bodyHtml + deepHtml + magHtml + moreHtml + qaHtml + retellHtml + `
      <div style="display:flex;gap:0.5rem;flex-wrap:wrap;margin-top:0.75rem;">
        <button class="primary-btn" id="btn-toggle-fav" type="button">${
          kind === "festival"
            ? (profile.festival_fav[item.id] ? "💔 取消收藏" : "⭐ 收藏这个节日")
            : kind === "zodiac"
            ? (profile.zodiac_fav[item.id] ? "💔 不是我的属相" : "❤️ 这是我的属相")
            : kind === "idiom"
            ? (profile.idiom_fav[item.id] ? "💔 取消收藏" : "⭐ 收藏这个成语")
            : kind === "myth"
            ? (profile.myth_fav[item.id] ? "💔 取消收藏" : "⭐ 收藏这个神话")
            : kind === "history"
            ? (profile.history_fav[item.id] ? "💔 取消收藏" : "⭐ 收藏这个故事")
            : "🎨 加入手工制作清单"
        }</button>
      </div>`;

    if (qa) {
      document.querySelectorAll(".modal-qa-opt").forEach((btn) => {
        btn.addEventListener("click", () => {
          const picked = Number(btn.dataset.idx);
          const ok = picked === qa.answer;
          const res = document.getElementById("modal-qa-res");
          if (res) {
            res.style.color = ok ? "var(--green, #15803d)" : "var(--coral, #c2410c)";
            res.textContent = ok ? `✅ ${qa.explain}` : `💡 正确答案是 ${["A", "B", "C"][qa.answer]}. ${qa.options[qa.answer]} —— ${qa.explain}`;
          }
          playChime(ok ? "win" : "err");
        });
      });
    }

    document.getElementById("btn-toggle-fav").addEventListener("click", () => {
      if (kind === "festival") {
        if (profile.festival_fav[item.id]) delete profile.festival_fav[item.id];
        else profile.festival_fav[item.id] = 1;
        saveProfile();
        document.getElementById("btn-toggle-fav").textContent = profile.festival_fav[item.id] ? "💔 取消收藏" : "⭐ 收藏这个节日";
        renderFestivals();
      } else if (kind === "zodiac") {
        if (profile.zodiac_fav[item.id]) delete profile.zodiac_fav[item.id];
        else profile.zodiac_fav[item.id] = 1;
        saveProfile();
        document.getElementById("btn-toggle-fav").textContent = profile.zodiac_fav[item.id] ? "💔 不是我的属相" : "❤️ 这是我的属相";
        renderZodiac();
      } else if (kind === "idiom") {
        if (profile.idiom_fav[item.id]) delete profile.idiom_fav[item.id];
        else profile.idiom_fav[item.id] = 1;
        saveProfile();
        document.getElementById("btn-toggle-fav").textContent = profile.idiom_fav[item.id] ? "💔 取消收藏" : "⭐ 收藏这个成语";
        renderIdioms();
      } else if (kind === "myth") {
        if (profile.myth_fav[item.id]) delete profile.myth_fav[item.id];
        else profile.myth_fav[item.id] = 1;
        saveProfile();
        document.getElementById("btn-toggle-fav").textContent = profile.myth_fav[item.id] ? "💔 取消收藏" : "⭐ 收藏这个神话";
        renderMyths();
      } else if (kind === "history") {
        if (profile.history_fav[item.id]) delete profile.history_fav[item.id];
        else profile.history_fav[item.id] = 1;
        saveProfile();
        document.getElementById("btn-toggle-fav").textContent = profile.history_fav[item.id] ? "💔 取消收藏" : "⭐ 收藏这个故事";
        renderHistory();
      }
      playChime("ok");
    });

    const speakBtn = document.getElementById("btn-speak-card");
    if (speakBtn) {
      speakBtn.onclick = () => {
        const text = kind === "idiom"
          ? `${item.idiom}。${item.fable_story}。${item.moral_lesson}`
          : kind === "myth" || kind === "history"
          ? `${title}。${item.story}。${item.moral_lesson}`
          : kind === "time_card"
          ? `${item.title}。${item.description}`
          : `${title}。${item[profile.age_band] || item.age3}。${item.fun_fact || ""}`;
        speakText(text);
        playChime("ok");
      };
    }

    const modal = document.getElementById("detail-modal");
    modal.classList.add("open");
    document.body.style.overflow = "hidden";
  }

  function closeModal() {
    document.getElementById("detail-modal").classList.remove("open");
    document.body.style.overflow = "";
    stopSpeak();
  }

  // ---------- TAB 5: Zodiac Year Shop ----------
  function renderZodiacShop() {
    const wrap = document.getElementById("zodiac-shop");
    if (!wrap) return;
    const yearCard = ZODIAC.map((z, idx) => {
      const isMine = profile.birthday_year && Number(profile.birthday_year) === 2020 + idx;
      return `<div class="zodiac-year ${isMine ? "mine" : ""}">
        <span class="emoji">${z.emoji}</span>
        <div>${z.name}</div>
        <div class="year">${2020 + idx} 年</div>
      </div>`;
    }).join("");
    wrap.innerHTML = yearCard;
    const fb = document.getElementById("zodiac-shop-feedback");
    if (fb) {
      if (profile.birthday_year) {
        const mine = ZODIAC[Number(profile.birthday_year) - 2020];
        if (mine) {
          fb.innerHTML = `🏮 已应用生日：<strong>${profile.birthday_year} 年 ${mine.emoji} ${mine.name}</strong> · 我是${mine.moral_lesson}的${mine.name}宝贝！`;
          playChime("win");
        }
      } else {
        fb.textContent = "请选择上面的生日年份，让灯笼帮你点亮属于自己的可爱属相！";
      }
    }
  }

  document.getElementById("btn-apply-year")?.addEventListener("click", () => {
    const year = document.getElementById("year-select").value;
    profile.birthday_year = year;
    saveProfile();
    playChime("ok");
    renderZodiacShop();
    renderZodiac();
  });

  // ---------- TAB 6: Idiom Quiz ----------
  let quizState = { current: null };
  function newQuizRound() {
    const scope = document.getElementById("quiz-scope").value;
    let pool = IDIOMS.slice();
    if (scope !== "all" && GROUP_IDS[scope]) {
      pool = pool.filter((s) => GROUP_IDS[scope].includes(s.id));
    }
    const idx = Math.floor(Math.random() * pool.length);
    quizState.current = pool[idx];
    profile.quiz_score.total++;
    saveProfile();
    document.getElementById("quiz-score-line").textContent = `已玩 ${profile.quiz_score.total} 题 · 答对 ${profile.quiz_score.correct} 题`;
    document.getElementById("quiz-question").innerHTML = `
      <div style="font-size:0.92rem;font-weight:800;margin-bottom:0.3rem;">📜 ${quizState.current.emoji} 「${quizState.current.idiom}」</div>
      <div style="font-size:0.84rem;color:var(--muted);">「${quizState.current.age3_meaning}」</div>
      <div style="margin-top:0.5rem;font-size:0.83rem;">👆 根据上面的孩子画面，选择正确的道德启示：</div>`;

    const opts = document.getElementById("quiz-options");
    const feedback = document.getElementById("quiz-feedback");
    feedback.textContent = "";

    // Build distractor: pick 2 other idioms' moral lessons
    const others = IDIOMS.filter((x) => x.id !== quizState.current.id);
    const distractors = others.sort(() => Math.random() - 0.5).slice(0, 2);
    const choices = [
      { text: quizState.current.moral_lesson, correct: true },
      { text: distractors[0].moral_lesson, correct: false },
      { text: distractors[1].moral_lesson, correct: false },
    ].sort(() => Math.random() - 0.5);

    opts.innerHTML = choices.map((c, i) => `
      <button class="game-opt" data-correct="${c.correct ? "1" : "0"}" type="button">
        <div style="font-size:1.6rem;line-height:1;">${i === 0 ? "🅰" : i === 1 ? "🅱" : "🅲"}</div>
        <div style="font-size:0.85rem;font-weight:800;text-align:center;">${c.text}</div>
      </button>`).join("");
    opts.querySelectorAll(".game-opt").forEach((btn) => {
      btn.addEventListener("click", () => {
        const correct = btn.dataset.correct === "1";
        btn.classList.add(correct ? "correct" : "wrong");
        if (correct) {
          profile.quiz_score.correct++;
          feedback.textContent = `✅ 太棒了！「${quizState.current.idiom}」的道德启示就是${quizState.current.moral_lesson}！`;
          playChime("win");
          playVoiceClip("praise");
        } else {
          feedback.textContent = `❌ 不是哦，正确答案是：${quizState.current.moral_lesson}`;
          playChime("err");
          playVoiceClip("try_again");
        }
        saveProfile();
      });
    });
  }
  document.getElementById("btn-quiz-next")?.addEventListener("click", newQuizRound);

  // ---------- TAB 7: Print ----------
  let printMode = "zodiac";
  function renderPrintSheet() {
    const wrap = document.getElementById("print-preview");
    if (!wrap) return;
    let html = '<div class="print-sheet">';
    if (printMode === "zodiac") {
      html += `<div class="print-title">12 生肖小知识闪卡</div>`;
      html += `<div class="print-sub">妈妈把 12 张卡面朝下放好，让想想翻一张认识一个生肖！</div>`;
      html += `<div class="flash-grid">`;
      ZODIAC.forEach((z) => {
        html += `<div class="flash-card">
          <div style="background:var(--accent);color:#fff;padding:0.45rem;border-radius:8px;font-weight:800;text-align:center;margin-bottom:0.4rem;font-size:0.9rem;">${z.emoji} ${z.name}</div>
          <div style="text-align:center;font-size:0.72rem;color:var(--muted);padding-bottom:0.2rem;">${z.year_cycle}</div>
          <div style="text-align:center;font-size:0.76rem;color:var(--muted);">${z.moral_lesson}</div>
        </div>`;
      });
      html += `</div>`;
    } else if (printMode === "myths") {
      html += `<div class="print-title">12 个中华神话闪卡</div>`;
      html += `<div class="print-sub">每天抽出 1 张，用温柔的想象讲述一个古老神话。</div>`;
      html += `<div class="flash-grid">`;
      MYTHS.slice(0, 12).forEach((m) => {
        html += `<div class="flash-card">
          <div style="background:#6D28D9;color:#fff;padding:0.45rem;border-radius:8px;font-weight:800;text-align:center;margin-bottom:0.4rem;font-size:0.9rem;">${m.emoji} ${m.name}</div>
          <div style="text-align:center;font-size:0.72rem;color:var(--muted);padding-bottom:0.2rem;">${m.source}</div>
          <div style="text-align:center;font-size:0.74rem;color:var(--muted);">${m.moral_lesson}</div>
        </div>`;
      });
      html += `</div>`;
    } else if (printMode === "history") {
      html += `<div class="print-title">12 个历史趣味故事闪卡</div>`;
      html += `<div class="print-sub">每天抽出 1 张，听一个真实历史里的聪明小故事。</div>`;
      html += `<div class="flash-grid">`;
      HISTORY.slice(0, 12).forEach((h) => {
        html += `<div class="flash-card">
          <div style="background:#B45309;color:#fff;padding:0.45rem;border-radius:8px;font-weight:800;text-align:center;margin-bottom:0.4rem;font-size:0.9rem;">${h.emoji} ${h.title}</div>
          <div style="text-align:center;font-size:0.72rem;color:var(--muted);padding-bottom:0.2rem;">${h.era}</div>
          <div style="text-align:center;font-size:0.74rem;color:var(--muted);">${h.moral_lesson}</div>
        </div>`;
      });
      html += `</div>`;
    } else if (printMode === "idioms") {
      html += `<div class="print-title">12 句中华成语闪卡</div>`;
      html += `<div class="print-sub">每天抽出 1 张，用孩子的温柔言语讲述一句成语背后的故事。</div>`;
      html += `<div class="flash-grid">`;
      IDIOMS.slice(0, 12).forEach((s) => {
        html += `<div class="flash-card">
          <div style="background:var(--coral);color:#fff;padding:0.45rem;border-radius:8px;font-weight:800;text-align:center;margin-bottom:0.4rem;font-size:0.9rem;">${s.emoji} ${s.idiom}</div>
          <div style="text-align:center;font-size:0.72rem;color:var(--muted);padding-bottom:0.2rem;">${s.source_dynasty}</div>
          <div style="text-align:center;font-size:0.74rem;color:var(--muted);">${s.age3_meaning}</div>
        </div>`;
      });
      html += `</div>`;
    } else {
      html += `<div class="print-title">12 个中华节日小卡</div>`;
      html += `<div class="print-sub">每张卡打印后可压塑成小卡，让想想每天抽出 1 张分享给大家。</div>`;
      html += `<div class="flash-grid">`;
      FESTIVALS.forEach((f) => {
        html += `<div class="flash-card">
          <div style="background:var(--accent);color:#fff;padding:0.45rem;border-radius:8px;font-weight:800;text-align:center;margin-bottom:0.4rem;font-size:0.88rem;">${f.emoji} ${f.name}</div>
          <div style="text-align:center;font-size:0.7rem;color:var(--muted);padding-bottom:0.2rem;">${f.lunar_date}</div>
          <div style="text-align:center;font-size:0.74rem;color:var(--muted);">🍽️ ${f.food}</div>
        </div>`;
      });
      html += `</div>`;
    }
    html += `<div class="print-footer">想想的中国文化与时间长河馆 · A4 打印 · 每周一件亲子小事</div>`;
    html += `</div>`;
    wrap.innerHTML = html;
  }

  document.querySelectorAll("[data-print-mode]").forEach((btn) => {
    btn.addEventListener("click", () => {
      printMode = btn.dataset.printMode;
      document.querySelectorAll("[data-print-mode]").forEach((b) => b.classList.toggle("active", b === btn));
      renderPrintSheet();
    });
  });
  document.getElementById("btn-do-print")?.addEventListener("click", () => {
    renderPrintSheet();
    setTimeout(() => window.print(), 350);
  });

  // ---------- Eye reminder ----------
  let eyeTimer = null;
  function startEyeReminder() {
    if (eyeTimer) clearInterval(eyeTimer);
    eyeTimer = setInterval(() => {
      let el = document.querySelector(".xx-eye-banner");
      if (!el) {
        el = document.createElement("div");
        el.className = "xx-eye-banner";
        document.body.appendChild(el);
      }
      el.innerHTML = `
        <div>🌇 已经一起了解中华文化 15 分钟啦，现在陪想想走到窗边远眺 20 秒、喝一杯温水！</div>
        <button class="pill-btn" type="button" id="btn-eye-ok">好嘞，去玩一会</button>`;
      document.getElementById("btn-eye-ok").addEventListener("click", () => { el.remove(); });
      el.style.display = "flex";
      setTimeout(() => { el.style.display = "none"; }, 60_000);
    }, 15 * 60 * 1000);
  }

  // ---------- Wiring ----------
  document.getElementById("btn-night")?.addEventListener("click", cycleTheme);
  document.getElementById("btn-font-size")?.addEventListener("click", cycleFont);
  document.getElementById("btn-sfx")?.addEventListener("click", () => {
    profile.sfx_enabled = !profile.sfx_enabled;
    saveProfile();
    announce(profile.sfx_enabled ? "🔔 音效已开启" : "🔕 音效已关闭");
  });
  document.getElementById("btn-random")?.addEventListener("click", () => {
    const pick = IDIOMS[Math.floor(Math.random() * IDIOMS.length)];
    openDetail({ kind: "idiom", item: pick });
  });
  document.getElementById("btn-reset-filter")?.addEventListener("click", () => {
    festivalFilter = { q: "", season: "all" };
    document.getElementById("search-input").value = "";
    renderSeasonChips();
    renderFestivals();
  });
  document.getElementById("search-input")?.addEventListener("input", (e) => {
    festivalFilter.q = e.target.value;
    renderFestivals();
  });
  document.getElementById("btn-reset-idiom")?.addEventListener("click", () => {
    idiomFilter = { q: "", stage: "all" };
    document.getElementById("idiom-search").value = "";
    renderIdiomChips();
    renderIdioms();
  });
  document.getElementById("idiom-search")?.addEventListener("input", (e) => {
    idiomFilter.q = e.target.value;
    renderIdioms();
  });
  document.getElementById("btn-reset-myth")?.addEventListener("click", () => {
    mythFilter = { q: "", group: "all" };
    document.getElementById("myth-search").value = "";
    renderMythChips();
    renderMyths();
  });
  document.getElementById("myth-search")?.addEventListener("input", (e) => {
    mythFilter.q = e.target.value;
    renderMyths();
  });
  document.getElementById("btn-reset-history")?.addEventListener("click", () => {
    historyFilter = { q: "", group: "all" };
    document.getElementById("history-search").value = "";
    renderHistoryChips();
    renderHistory();
  });
  document.getElementById("history-search")?.addEventListener("input", (e) => {
    historyFilter.q = e.target.value;
    renderHistory();
  });
  document.querySelectorAll(".age-pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      profile.age_band = btn.dataset.age;
      saveProfile();
      document.querySelectorAll(".age-pill").forEach((b) => b.classList.toggle("active", b === btn));
      renderFestivals();
      renderZodiac();
    });
  });
  document.querySelectorAll("[data-zodiac-cat]").forEach((btn) => {
    btn.addEventListener("click", () => {
      zodiacCat = btn.dataset.zodiacCat;
      document.querySelectorAll("[data-zodiac-cat]").forEach((b) => b.classList.toggle("active", b === btn));
      renderZodiac();
    });
  });
  document.getElementById("btn-close-modal")?.addEventListener("click", closeModal);
  document.getElementById("detail-modal")?.addEventListener("click", (e) => {
    if (e.target.id === "detail-modal") closeModal();
  });
  document.getElementById("btn-stop-speak")?.addEventListener("click", stopSpeak);

  // ---------- Boot ----------
  applyTheme();
  renderSeasonChips();
  renderFestivals();
  renderTonightStrip();
  renderZodiac();
  renderIdiomChips();
  renderIdioms();
  renderMythChips();
  renderMyths();
  renderHistoryChips();
  renderHistory();
  renderSolarTerms();
  renderTimeCards();
  renderZodiacShop();
  newQuizRound();
  renderPrintSheet();
  if (window.XXCore) {
    window.XXCore.startEyeTimer({
      pillContainer: document.querySelector(".topbar-actions"),
      tip: "抱想想看看窗外远处 20 秒，或用 A4 打印纸卡离屏玩成语和生肖吧。",
    });
    window.XXCore.initKidMode({ container: document.querySelector(".topbar-actions") });
    window.XXCore.initMinimalChrome({ slug: "culture-time", primaryTabs: ["festivals", "zodiac", "idioms", "quiz"] });
    const dl = window.XXCore.parseDeepLink();
    if (dl.tab && document.querySelector(`.tab-btn[data-tab="${dl.tab}"]`)) {
      activateTab(dl.tab);
    }
  } else {
    startEyeReminder();
  }

  if ("serviceWorker" in navigator && location.protocol.startsWith("http")) {
    navigator.serviceWorker.register("./sw.js").catch(() => {});
  }
})();
