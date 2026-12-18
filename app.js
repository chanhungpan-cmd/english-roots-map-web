(() => {
  "use strict";

  const DATA = window.ROOTS_MAP_DATA;
  if (!DATA) {
    console.error("ROOTS_MAP_DATA not found.");
    return;
  }

  const MAPS = DATA.maps;
  const ROOTS = DATA.roots;
  const ROOT_BY_ID = Object.fromEntries(ROOTS.map((r) => [r.id, r]));

  const STORAGE_KEY_MASTERED = "rootatlas_mastered_v1";
  const STORAGE_KEY_STARRED = "rootatlas_starred_v1";
  const STORAGE_KEY_ACCENT = "rootatlas_accent_v1";

  const state = {
    mode: "maps",
    activeMapIdx: 0,
    accent: localStorage.getItem(STORAGE_KEY_ACCENT) || "en-US",
    mastered: new Set(JSON.parse(localStorage.getItem(STORAGE_KEY_MASTERED) || "[]")),
    starred: new Set(JSON.parse(localStorage.getItem(STORAGE_KEY_STARRED) || "[]")),
    // Directory filters
    search: "",
    dirMapFilter: "all",
    dirKind: "all",
    dirAlpha: "all",
    onlyStarred: false,
    onlyUnmastered: false,
    // Modal
    modalRootId: null,
    modalNavIds: [],
    // Flashcards
    fcDeck: [...ROOTS],
    fcIdx: 0,
    fcOnlyUnmastered: false,
    fcMapFilter: "all",
    // Quiz
    quizScope: "all",
    quizType: "root2meaning",
    quizScore: 0,
    quizTotal: 0,
    quizStreak: 0,
    quizCurrent: null,
    quizAnswered: false,
  };

  // DOM helpers
  const $ = (id) => document.getElementById(id);

  function escHtml(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function highlightWord(sentence, word) {
    const safeSentence = escHtml(sentence);
    const cleanWord = (word || "").trim();
    if (!cleanWord) return safeSentence;
    const escaped = cleanWord.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    const re = new RegExp(`\\b(${escaped}[a-z]*)\\b`, "gi");
    return safeSentence.replace(re, "<mark>$1</mark>");
  }

  function saveState() {
    localStorage.setItem(STORAGE_KEY_MASTERED, JSON.stringify([...state.mastered]));
    localStorage.setItem(STORAGE_KEY_STARRED, JSON.stringify([...state.starred]));
    localStorage.setItem(STORAGE_KEY_ACCENT, state.accent);
  }

  function speak(text) {
    if (!("speechSynthesis" in window) || !text) return;
    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = state.accent;
    utter.rate = 0.94;
    const voices = window.speechSynthesis.getVoices();
    const preferred =
      voices.find((v) => v.lang === state.accent) ||
      voices.find((v) => v.lang.startsWith(state.accent.slice(0, 2)));
    if (preferred) utter.voice = preferred;
    window.speechSynthesis.speak(utter);
  }

  function updateGlobalCounters() {
    $("masteredCount").textContent = state.mastered.size;
    $("totalCount").textContent = ROOTS.length;
    const stats = DATA.stats;
    $("brandSub").textContent = `${stats.total_maps} Visual Maps · ${stats.total_unique_roots} Roots & Prefixes · ${stats.total_examples.toLocaleString()} Examples`;
    $("heroBadge").textContent = `🗺️ ${stats.total_maps} Visual Maps · ${stats.total_slots} Illustrated Cards · Full IPA & 繁體中文`;
  }

  function toggleMastered(rootId) {
    if (state.mastered.has(rootId)) state.mastered.delete(rootId);
    else state.mastered.add(rootId);
    saveState();
    updateGlobalCounters();
    renderCurrentView();
    if (state.modalRootId === rootId) renderModal(rootId, state.modalNavIds);
  }

  function toggleStarred(rootId) {
    if (state.starred.has(rootId)) state.starred.delete(rootId);
    else state.starred.add(rootId);
    saveState();
    renderCurrentView();
    if (state.modalRootId === rootId) renderModal(rootId, state.modalNavIds);
  }

  // =========================================================================
  // NAVIGATION & MODE SWITCHING
  // =========================================================================
  function setMode(mode) {
    state.mode = mode;
    document.querySelectorAll(".mode-tab").forEach((btn) => {
      const active = btn.dataset.mode === mode;
      btn.classList.toggle("active", active);
      btn.setAttribute("aria-selected", active ? "true" : "false");
    });
    document.querySelectorAll(".view").forEach((v) => {
      v.classList.toggle("active", v.id === `view-${mode}`);
    });
    $("heroSection").classList.toggle("hidden", mode !== "maps");
    renderCurrentView();
  }

  function renderCurrentView() {
    if (state.mode === "maps") renderMapsView();
    else if (state.mode === "directory") renderDirectoryView();
    else if (state.mode === "flashcards") renderFlashcard();
    else if (state.mode === "quiz" && !state.quizCurrent) nextQuizQuestion();
  }

  // =========================================================================
  // MODE 1: VISUAL MAPS
  // =========================================================================
  function renderMapPills() {
    const container = $("mapPills");
    container.innerHTML = MAPS.map((m, idx) => {
      const active = idx === state.activeMapIdx ? "active" : "";
      const masteredInMap = m.slots.filter((s) => state.mastered.has(s.root_id)).length;
      const shortName = m.title.replace(/^Map\s+\d+\s+·\s+/, "");
      return `
        <button class="map-pill ${active}" data-map-idx="${idx}" role="option" aria-selected="${idx === state.activeMapIdx}">
          <span>#${m.num} ${escHtml(shortName)}</span>
          <span class="map-pill-count">${masteredInMap}/${m.slots.length}</span>
        </button>
      `;
    }).join("");

    container.querySelectorAll(".map-pill").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.activeMapIdx = Number(btn.dataset.mapIdx);
        renderMapsView();
      });
    });

    const activePill = container.querySelector(".map-pill.active");
    if (activePill) activePill.scrollIntoView({ behavior: "smooth", block: "nearest", inline: "center" });
  }

  function renderMapsView() {
    const m = MAPS[state.activeMapIdx];
    $("activeMapTitle").textContent = m.title;
    $("activeMapSub").textContent = `${m.subtitle} (${m.date}) · Click any card on the poster below`;
    $("mapCounter").textContent = `${state.activeMapIdx + 1} / ${MAPS.length}`;
    $("prevMapBtn").disabled = state.activeMapIdx === 0;
    $("nextMapBtn").disabled = state.activeMapIdx === MAPS.length - 1;

    renderMapPills();

    const posterImg = $("posterImg");
    posterImg.src = m.poster_image;
    posterImg.alt = m.title;

    const overlays = $("posterOverlays");
    const navIds = m.slots.map((s) => s.root_id);

    overlays.innerHTML = m.slots
      .map((s) => {
        const root = ROOT_BY_ID[s.root_id];
        const isMastered = state.mastered.has(s.root_id);
        const [left, top, width, height] = s.bbox;
        return `
          <button
            class="poster-hotspot ${isMastered ? "mastered" : ""}"
            style="left:${left}%;top:${top}%;width:${width}%;height:${height}%;"
            data-root-id="${s.root_id}"
            aria-label="${escHtml(s.poster_label)} ${escHtml(root.ipa)} ${escHtml(root.meaning_zh)}"
          >
            <span class="hotspot-badge" aria-hidden="true">✓</span>
            <span class="hotspot-tooltip">
              <strong>${escHtml(s.poster_label)}</strong>
              <span class="tt-ipa">${escHtml(root.ipa)}</span>
              · ${escHtml(root.meaning_zh)}
            </span>
          </button>
        `;
      })
      .join("");

    overlays.querySelectorAll(".poster-hotspot").forEach((btn) => {
      btn.addEventListener("click", () => openModal(btn.dataset.rootId, navIds));
    });

    const masteredInMap = m.slots.filter((s) => state.mastered.has(s.root_id)).length;
    $("mapMasteredBadge").textContent = `${masteredInMap} / ${m.slots.length} Mastered`;

    // Render breakdown cards below the poster
    const grid = $("mapCardsGrid");
    grid.innerHTML = m.slots
      .map((s) => buildRootCardHtml(ROOT_BY_ID[s.root_id], s.card_image, `#${s.slot_num} ${s.poster_label}`, navIds))
      .join("");
    bindCardEvents(grid, navIds);
  }

  function buildRootCardHtml(root, imgPath, slotBadgeText, navIds) {
    const isMastered = state.mastered.has(root.id);
    const isStarred = state.starred.has(root.id);
    const topWords = root.words.slice(0, 3);
    const kindLabel = root.kind === "prefix" ? "Prefix" : "Root";

    return `
      <article class="root-card ${isMastered ? "mastered" : ""}" data-root-id="${root.id}">
        <div class="card-media" data-open-root="${root.id}">
          <img src="${imgPath}" alt="${escHtml(root.root)}" loading="lazy" />
          ${slotBadgeText ? `<span class="card-slot-badge">${escHtml(slotBadgeText)}</span>` : ""}
          <div class="card-top-actions">
            <button class="icon-pill-btn ${isStarred ? "active-star" : ""}" data-star="${root.id}" title="Star">${isStarred ? "★" : "☆"}</button>
            <button class="icon-pill-btn ${isMastered ? "active-master" : ""}" data-master="${root.id}" title="Mark Mastered">✓</button>
          </div>
        </div>
        <div class="card-body">
          <div class="card-head">
            <span class="card-root-title" data-open-root="${root.id}">${escHtml(root.root)}</span>
            <span class="badge-kind ${root.kind}">${kindLabel}</span>
          </div>
          <div><span class="ipa-pill">${escHtml(root.ipa)}</span></div>
          <div class="card-meaning-line">
            <span class="meaning-zh">${escHtml(root.meaning_zh)}</span>
            <span class="meaning-en">(${escHtml(root.meaning_en)})</span>
          </div>
          <div class="mini-examples">
            ${topWords
              .map(
                (w) => `
              <div class="mini-ex-row">
                <div class="mini-ex-main">
                  <div class="mini-ex-top">
                    <span class="mini-ex-word">${escHtml(w.word)}</span>
                    <span class="mini-ex-ipa">${escHtml(w.ipa)}</span>
                  </div>
                  <div class="mini-ex-zh">${escHtml(w.meaning_zh)}</div>
                </div>
                <button class="speak-btn" data-speak="${escHtml(w.word)}" title="Speak ${escHtml(w.word)}">🔊</button>
              </div>
            `
              )
              .join("")}
          </div>
          <button class="card-footer-btn" data-open-root="${root.id}">
            View all ${root.words.length} examples &amp; sentences →
          </button>
        </div>
      </article>
    `;
  }

  function bindCardEvents(container, navIds) {
    container.querySelectorAll("[data-open-root]").forEach((el) => {
      el.addEventListener("click", () => openModal(el.dataset.openRoot, navIds));
    });
    container.querySelectorAll("[data-star]").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        toggleStarred(btn.dataset.star);
      });
    });
    container.querySelectorAll("[data-master]").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        toggleMastered(btn.dataset.master);
      });
    });
    container.querySelectorAll("[data-speak]").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        speak(btn.dataset.speak);
      });
    });
  }

  // =========================================================================
  // MODE 2: ALL ROOTS DIRECTORY
  // =========================================================================
  function getFilteredRoots() {
    const q = state.search.trim().toLowerCase();
    return ROOTS.filter((r) => {
      if (state.dirMapFilter !== "all") {
        if (!r.map_refs.some((ref) => ref.map_id === state.dirMapFilter)) return false;
      }
      if (state.dirKind !== "all" && r.kind !== state.dirKind) return false;
      if (state.dirAlpha !== "all") {
        const ch = r.root.trim().charAt(0).toUpperCase();
        const [start, end] = state.dirAlpha.split("-");
        if (ch < start || ch > end) return false;
      }
      if (state.onlyStarred && !state.starred.has(r.id)) return false;
      if (state.onlyUnmastered && state.mastered.has(r.id)) return false;
      if (q) {
        const inRoot =
          r.root.toLowerCase().includes(q) ||
          r.ipa.toLowerCase().includes(q) ||
          r.meaning_en.toLowerCase().includes(q) ||
          r.meaning_zh.toLowerCase().includes(q) ||
          r.poster_labels.some((l) => l.toLowerCase().includes(q));
        const inWords = r.words.some(
          (w) =>
            w.word.toLowerCase().includes(q) ||
            w.ipa.toLowerCase().includes(q) ||
            w.meaning_zh.toLowerCase().includes(q) ||
            w.sentence_en.toLowerCase().includes(q) ||
            w.sentence_zh.toLowerCase().includes(q)
        );
        if (!inRoot && !inWords) return false;
      }
      return true;
    });
  }

  function renderDirectoryView() {
    const list = getFilteredRoots();
    const navIds = list.map((r) => r.id);
    $("resultsMeta").textContent = `Showing ${list.length} of ${ROOTS.length} unique roots & prefixes`;
    const grid = $("directoryGrid");
    if (!list.length) {
      grid.innerHTML = `<div style="grid-column:1/-1;text-align:center;padding:3rem;color:var(--ink-muted);">No matching roots or example words found. Try clearing filters.</div>`;
      return;
    }
    grid.innerHTML = list
      .map((r) => {
        const mapBadge = r.map_refs.map((ref) => `Map ${ref.map_id.replace("map_", "")}`).join(" · ");
        return buildRootCardHtml(r, r.primary_image, mapBadge, navIds);
      })
      .join("");
    bindCardEvents(grid, navIds);
  }

  // =========================================================================
  // MODAL
  // =========================================================================
  function openModal(rootId, navIds = []) {
    state.modalRootId = rootId;
    state.modalNavIds = navIds.length ? navIds : ROOTS.map((r) => r.id);
    renderModal(rootId, state.modalNavIds);
    $("detailModal").classList.remove("hidden");
    document.body.style.overflow = "hidden";
  }

  function closeModal() {
    state.modalRootId = null;
    $("detailModal").classList.add("hidden");
    document.body.style.overflow = "";
  }

  function renderModal(rootId, navIds) {
    const r = ROOT_BY_ID[rootId];
    if (!r) return;

    $("modalCardImg").src = r.primary_image;
    $("modalCardImg").alt = r.root;

    // Alternate poster art switcher if root appears on multiple posters
    const switcher = $("modalArtSwitcher");
    if (r.artworks.length > 1) {
      switcher.classList.remove("hidden");
      switcher.innerHTML = r.artworks
        .map(
          (art, i) => `
        <button class="art-switch-btn ${i === 0 ? "active" : ""}" data-art-src="${art.image}">
          Map ${art.map_id.replace("map_", "")}
        </button>
      `
        )
        .join("");
      switcher.querySelectorAll(".art-switch-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
          $("modalCardImg").src = btn.dataset.artSrc;
          switcher.querySelectorAll(".art-switch-btn").forEach((b) => b.classList.toggle("active", b === btn));
        });
      });
    } else {
      switcher.classList.add("hidden");
      switcher.innerHTML = "";
    }

    // Map tags (click to jump directly to that map)
    const mapTags = $("modalMapTags");
    mapTags.innerHTML = r.map_refs
      .map(
        (ref) => `
      <button class="modal-map-tag" data-jump-map="${ref.map_id}">
        🗺️ ${escHtml(ref.map_title)} (#${ref.slot_num})
      </button>
    `
      )
      .join("");
    mapTags.querySelectorAll("[data-jump-map]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const idx = MAPS.findIndex((m) => m.map_id === btn.dataset.jumpMap);
        if (idx >= 0) {
          closeModal();
          state.activeMapIdx = idx;
          setMode("maps");
        }
      });
    });

    const isStarred = state.starred.has(r.id);
    const isMastered = state.mastered.has(r.id);
    $("modalStarBtn").textContent = isStarred ? "★ Starred" : "☆ Star";
    $("modalMasterBtn").textContent = isMastered ? "✓ Mastered" : "✓ Mark Mastered";

    const idx = navIds.indexOf(rootId);
    $("modalPrevBtn").disabled = idx <= 0;
    $("modalNextBtn").disabled = idx < 0 || idx >= navIds.length - 1;

    const kindBadge = $("modalKindBadge");
    kindBadge.textContent = r.kind === "prefix" ? "PREFIX" : "ROOT";
    kindBadge.className = `badge-kind ${r.kind}`;

    $("modalRootTitle").textContent = r.root;
    $("modalRootIpa").textContent = r.ipa;
    $("modalMeaningEn").textContent = r.meaning_en;
    $("modalMeaningZh").textContent = r.meaning_zh;
    $("modalWordCount").textContent = r.words.length;

    const wordsList = $("modalWordsList");
    wordsList.innerHTML = r.words
      .map(
        (w, i) => `
      <div class="word-detail-item">
        <div class="word-detail-top">
          <div class="word-detail-left">
            <span class="word-num">${String(i + 1).padStart(2, "0")}</span>
            <span class="word-head">${escHtml(w.word)}</span>
            <span class="word-ipa">${escHtml(w.ipa)}</span>
            <span class="word-zh">${escHtml(w.meaning_zh)}</span>
          </div>
          <button class="speak-btn" data-modal-speak="${escHtml(w.word)}" title="Speak word">🔊</button>
        </div>
        <div class="word-sentence-en">
          <span>${highlightWord(w.sentence_en, w.word)}</span>
          <button class="speak-btn" data-modal-speak="${escHtml(w.sentence_en)}" title="Speak sentence">🔊</button>
        </div>
        <div class="word-sentence-zh">${escHtml(w.sentence_zh)}</div>
      </div>
    `
      )
      .join("");

    wordsList.querySelectorAll("[data-modal-speak]").forEach((btn) => {
      btn.addEventListener("click", () => speak(btn.dataset.modalSpeak));
    });
  }

  // =========================================================================
  // MODE 3: FLASHCARDS
  // =========================================================================
  function rebuildFlashcardDeck(shuffle = false) {
    let deck = ROOTS.filter((r) => {
      if (state.fcMapFilter !== "all" && !r.map_refs.some((ref) => ref.map_id === state.fcMapFilter)) return false;
      if (state.fcOnlyUnmastered && state.mastered.has(r.id)) return false;
      return true;
    });
    if (shuffle) {
      for (let i = deck.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [deck[i], deck[j]] = [deck[j], deck[i]];
      }
    }
    state.fcDeck = deck;
    state.fcIdx = 0;
    $("flashcard").classList.remove("flipped");
    renderFlashcard();
  }

  function renderFlashcard() {
    const deck = state.fcDeck;
    if (!deck.length) {
      $("fcCounter").textContent = "0 / 0";
      $("fcRootTitle").textContent = "All caught up!";
      $("fcRootIpa").textContent = "";
      $("fcImg").src = "";
      return;
    }
    if (state.fcIdx >= deck.length) state.fcIdx = deck.length - 1;
    const r = deck[state.fcIdx];

    $("fcCounter").textContent = `${state.fcIdx + 1} / ${deck.length}`;
    $("fcKindBadge").textContent = r.kind === "prefix" ? "PREFIX" : "ROOT";
    $("fcKindBadge").className = `badge-kind ${r.kind}`;
    $("fcMapBadge").textContent = r.map_refs[0]?.map_title || "";
    $("fcImg").src = r.primary_image;
    $("fcImg").alt = r.root;
    $("fcRootTitle").textContent = r.root;
    $("fcRootIpa").textContent = r.ipa;

    $("fcBackRoot").textContent = r.root;
    $("fcBackIpa").textContent = r.ipa;
    $("fcMeaningEn").textContent = r.meaning_en;
    $("fcMeaningZh").textContent = r.meaning_zh;

    const top5 = r.words.slice(0, 5);
    $("fcExamplesList").innerHTML = top5
      .map(
        (w) => `
      <div class="fc-ex-item">
        <div>
          <strong>${escHtml(w.word)}</strong>
          <span class="mini-ex-ipa">${escHtml(w.ipa)}</span>
          · ${escHtml(w.meaning_zh)}
        </div>
        <button class="speak-btn" data-fc-speak="${escHtml(w.word)}" title="Speak">🔊</button>
      </div>
    `
      )
      .join("");

    $("fcExamplesList")
      .querySelectorAll("[data-fc-speak]")
      .forEach((btn) => {
        btn.addEventListener("click", (e) => {
          e.stopPropagation();
          speak(btn.dataset.fcSpeak);
        });
      });

    const feat = r.words[0];
    $("fcFeaturedSentence").innerHTML = feat
      ? `<div>${highlightWord(feat.sentence_en, feat.word)}</div><div style="color:var(--ink-muted);margin-top:2px;">${escHtml(feat.sentence_zh)}</div>`
      : "";

    $("fcMarkMasteredBtn").textContent = state.mastered.has(r.id) ? "✓ Mastered (M)" : "✓ Mark Mastered (M)";
  }

  // =========================================================================
  // MODE 4: QUIZ
  // =========================================================================
  function getQuizPool() {
    if (state.quizScope === "all") return ROOTS;
    return ROOTS.filter((r) => r.map_refs.some((ref) => ref.map_id === state.quizScope));
  }

  function pickChoices(correct, pool, count = 4) {
    const others = pool.filter((r) => r.id !== correct.id);
    const fallback = others.length >= count - 1 ? others : ROOTS.filter((r) => r.id !== correct.id);
    const shuffled = [...fallback].sort(() => Math.random() - 0.5).slice(0, count - 1);
    return [correct, ...shuffled].sort(() => Math.random() - 0.5);
  }

  function nextQuizQuestion() {
    const pool = getQuizPool();
    if (!pool.length) return;
    const target = pool[Math.floor(Math.random() * pool.length)];
    const choices = pickChoices(target, pool, 4);
    const sampleWord = target.words[Math.floor(Math.random() * target.words.length)];

    state.quizCurrent = { target, choices, sampleWord };
    state.quizAnswered = false;

    const promptArea = $("quizPromptArea");
    if (state.quizType === "root2meaning") {
      promptArea.innerHTML = `
        <div class="quiz-prompt-label">What does this root / prefix mean?</div>
        <div class="quiz-prompt-main">${escHtml(target.root)}</div>
        <div class="quiz-prompt-sub"><span class="ipa-pill">${escHtml(target.ipa)}</span></div>
      `;
    } else {
      promptArea.innerHTML = `
        <div class="quiz-prompt-label">Which root / prefix builds this word?</div>
        <div class="quiz-prompt-main">${escHtml(sampleWord.word)}</div>
        <div class="quiz-prompt-sub">
          <span class="ipa-pill">${escHtml(sampleWord.ipa)}</span>
          · ${escHtml(sampleWord.meaning_zh)}
          <button class="speak-btn" id="quizSpeakBtn" style="margin-left:6px;vertical-align:middle;" title="Pronounce">🔊</button>
        </div>
      `;
      const qSpeak = $("quizSpeakBtn");
      if (qSpeak) qSpeak.addEventListener("click", () => speak(sampleWord.word));
    }

    const opts = $("quizOptions");
    opts.innerHTML = choices
      .map((c) => {
        if (state.quizType === "root2meaning") {
          return `
            <button class="quiz-opt" data-qid="${c.id}">
              <div class="quiz-opt-title">${escHtml(c.meaning_zh)}</div>
              <div class="quiz-opt-sub">${escHtml(c.meaning_en)}</div>
            </button>
          `;
        }
        return `
          <button class="quiz-opt" data-qid="${c.id}">
            <div class="quiz-opt-title">${escHtml(c.root)} <span class="ipa-pill">${escHtml(c.ipa)}</span></div>
            <div class="quiz-opt-sub">${escHtml(c.meaning_zh)} (${escHtml(c.meaning_en)})</div>
          </button>
        `;
      })
      .join("");

    $("quizFeedback").classList.add("hidden");
    $("quizNextWrap").classList.add("hidden");

    opts.querySelectorAll(".quiz-opt").forEach((btn) => {
      btn.addEventListener("click", () => handleQuizAnswer(btn.dataset.qid));
    });
  }

  function handleQuizAnswer(selectedId) {
    if (state.quizAnswered || !state.quizCurrent) return;
    state.quizAnswered = true;
    const { target } = state.quizCurrent;
    const isCorrect = selectedId === target.id;

    state.quizTotal += 1;
    if (isCorrect) {
      state.quizScore += 1;
      state.quizStreak += 1;
    } else {
      state.quizStreak = 0;
    }
    $("quizScore").textContent = state.quizScore;
    $("quizTotal").textContent = state.quizTotal;
    $("quizStreak").textContent = state.quizStreak;

    $("quizOptions")
      .querySelectorAll(".quiz-opt")
      .forEach((btn) => {
        btn.disabled = true;
        if (btn.dataset.qid === target.id) btn.classList.add("correct");
        else if (btn.dataset.qid === selectedId) btn.classList.add("wrong");
      });

    const previewEx = target.words
      .slice(0, 3)
      .map((w) => `<strong>${escHtml(w.word)}</strong> ${escHtml(w.ipa)} (${escHtml(w.meaning_zh)})`)
      .join(" · ");

    const fb = $("quizFeedback");
    fb.innerHTML = `
      <div><strong>${isCorrect ? "✅ Correct!" : "❌ Not quite."}</strong>
      <strong>${escHtml(target.root)}</strong> ${escHtml(target.ipa)} = ${escHtml(target.meaning_zh)} (${escHtml(target.meaning_en)})</div>
      <div style="margin-top:0.4rem;color:var(--ink-muted);">${previewEx}</div>
    `;
    fb.classList.remove("hidden");
    $("quizNextWrap").classList.remove("hidden");
  }

  // =========================================================================
  // INIT & EVENT LISTENERS
  // =========================================================================
  function populateMapSelects() {
    const optionsHtml =
      `<option value="all">All 17 Maps (${ROOTS.length})</option>` +
      MAPS.map((m) => `<option value="${m.map_id}">${escHtml(m.title)} (${m.slots.length})</option>`).join("");
    $("mapFilterSelect").innerHTML = optionsHtml;
    $("fcMapFilter").innerHTML = optionsHtml;
    $("quizMapFilter").innerHTML = optionsHtml;
  }

  function init() {
    updateGlobalCounters();
    populateMapSelects();

    // Accent toggle
    document.querySelectorAll(".accent-btn").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.accent === state.accent);
      btn.addEventListener("click", () => {
        state.accent = btn.dataset.accent;
        saveState();
        document.querySelectorAll(".accent-btn").forEach((b) => b.classList.toggle("active", b === btn));
      });
    });

    // Mode tabs & Hero actions
    document.querySelectorAll(".mode-tab").forEach((btn) => {
      btn.addEventListener("click", () => setMode(btn.dataset.mode));
    });
    $("heroDirectoryBtn").addEventListener("click", () => setMode("directory"));
    $("heroFlashBtn").addEventListener("click", () => setMode("flashcards"));
    $("heroQuizBtn").addEventListener("click", () => setMode("quiz"));

    // Map arrows
    $("prevMapBtn").addEventListener("click", () => {
      if (state.activeMapIdx > 0) {
        state.activeMapIdx -= 1;
        renderMapsView();
      }
    });
    $("nextMapBtn").addEventListener("click", () => {
      if (state.activeMapIdx < MAPS.length - 1) {
        state.activeMapIdx += 1;
        renderMapsView();
      }
    });

    // Directory controls
    $("searchInput").addEventListener("input", (e) => {
      state.search = e.target.value;
      $("clearSearchBtn").classList.toggle("hidden", !state.search);
      renderDirectoryView();
    });
    $("clearSearchBtn").addEventListener("click", () => {
      state.search = "";
      $("searchInput").value = "";
      $("clearSearchBtn").classList.add("hidden");
      renderDirectoryView();
    });
    $("mapFilterSelect").addEventListener("change", (e) => {
      state.dirMapFilter = e.target.value;
      renderDirectoryView();
    });
    $("kindPills").querySelectorAll(".cat-pill").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.dirKind = btn.dataset.kind;
        $("kindPills").querySelectorAll(".cat-pill").forEach((b) => b.classList.toggle("active", b === btn));
        renderDirectoryView();
      });
    });
    $("alphaPills").querySelectorAll(".cat-pill").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.dirAlpha = btn.dataset.alpha;
        $("alphaPills").querySelectorAll(".cat-pill").forEach((b) => b.classList.toggle("active", b === btn));
        renderDirectoryView();
      });
    });
    $("onlyStarredBtn").addEventListener("click", () => {
      state.onlyStarred = !state.onlyStarred;
      $("onlyStarredBtn").setAttribute("data-active", String(state.onlyStarred));
      renderDirectoryView();
    });
    $("onlyUnmasteredBtn").addEventListener("click", () => {
      state.onlyUnmastered = !state.onlyUnmastered;
      $("onlyUnmasteredBtn").setAttribute("data-active", String(state.onlyUnmastered));
      renderDirectoryView();
    });

    // Modal controls
    $("modalCloseBtn").addEventListener("click", closeModal);
    $("detailModal").addEventListener("click", (e) => {
      if (e.target === $("detailModal")) closeModal();
    });
    $("modalStarBtn").addEventListener("click", () => {
      if (state.modalRootId) toggleStarred(state.modalRootId);
    });
    $("modalMasterBtn").addEventListener("click", () => {
      if (state.modalRootId) toggleMastered(state.modalRootId);
    });
    $("modalPrevBtn").addEventListener("click", () => {
      const i = state.modalNavIds.indexOf(state.modalRootId);
      if (i > 0) openModal(state.modalNavIds[i - 1], state.modalNavIds);
    });
    $("modalNextBtn").addEventListener("click", () => {
      const i = state.modalNavIds.indexOf(state.modalRootId);
      if (i >= 0 && i < state.modalNavIds.length - 1) openModal(state.modalNavIds[i + 1], state.modalNavIds);
    });

    // Flashcard controls
    $("fcMapFilter").addEventListener("change", (e) => {
      state.fcMapFilter = e.target.value;
      rebuildFlashcardDeck(false);
    });
    $("fcOnlyUnmastered").addEventListener("click", () => {
      state.fcOnlyUnmastered = !state.fcOnlyUnmastered;
      $("fcOnlyUnmastered").setAttribute("data-active", String(state.fcOnlyUnmastered));
      rebuildFlashcardDeck(false);
    });
    $("fcShuffleBtn").addEventListener("click", () => rebuildFlashcardDeck(true));
    $("flashcard").addEventListener("click", (e) => {
      if (e.target.closest("button")) return;
      $("flashcard").classList.toggle("flipped");
    });
    $("fcFlipBtn").addEventListener("click", () => $("flashcard").classList.toggle("flipped"));
    $("fcPrevBtn").addEventListener("click", () => {
      if (state.fcDeck.length) {
        state.fcIdx = (state.fcIdx - 1 + state.fcDeck.length) % state.fcDeck.length;
        $("flashcard").classList.remove("flipped");
        renderFlashcard();
      }
    });
    $("fcNextBtn").addEventListener("click", () => {
      if (state.fcDeck.length) {
        state.fcIdx = (state.fcIdx + 1) % state.fcDeck.length;
        $("flashcard").classList.remove("flipped");
        renderFlashcard();
      }
    });
    $("fcSpeakRootBtn").addEventListener("click", (e) => {
      e.stopPropagation();
      const r = state.fcDeck[state.fcIdx];
      if (r?.words[0]) speak(r.words[0].word);
    });
    $("fcOpenDetailBtn").addEventListener("click", (e) => {
      e.stopPropagation();
      const r = state.fcDeck[state.fcIdx];
      if (r) openModal(r.id, state.fcDeck.map((x) => x.id));
    });
    $("fcMarkMasteredBtn").addEventListener("click", (e) => {
      e.stopPropagation();
      const r = state.fcDeck[state.fcIdx];
      if (r) toggleMastered(r.id);
    });

    // Quiz controls
    $("quizMapFilter").addEventListener("change", (e) => {
      state.quizScope = e.target.value;
      nextQuizQuestion();
    });
    $("quizTypePills").querySelectorAll(".cat-pill").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.quizType = btn.dataset.qtype;
        $("quizTypePills").querySelectorAll(".cat-pill").forEach((b) => b.classList.toggle("active", b === btn));
        nextQuizQuestion();
      });
    });
    $("quizNextBtn").addEventListener("click", nextQuizQuestion);

    // Keyboard shortcuts
    document.addEventListener("keydown", (e) => {
      if (state.modalRootId) {
        if (e.key === "Escape") closeModal();
        else if (e.key === "ArrowLeft") $("modalPrevBtn").click();
        else if (e.key === "ArrowRight") $("modalNextBtn").click();
        return;
      }
      if (state.mode === "flashcards" && document.activeElement.tagName !== "INPUT") {
        if (e.code === "Space") {
          e.preventDefault();
          $("flashcard").classList.toggle("flipped");
        } else if (e.key === "ArrowLeft") {
          $("fcPrevBtn").click();
        } else if (e.key === "ArrowRight") {
          $("fcNextBtn").click();
        } else if (e.key.toLowerCase() === "m") {
          $("fcMarkMasteredBtn").click();
        }
      }
    });

    // Initial render
    renderMapsView();
  }

  init();
})();
