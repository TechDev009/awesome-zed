(() => {
  "use strict";

  const PAGE_SIZE = 48;

  const SNIPPETS = {
    wordcount: {
      caption: "Pure acyclic dataflow · 4 lines · ordered stdout push (zed/corpus/01-word-count.zed)",
      url: "https://github.com/ZedPL/zedc/blob/main/zed/corpus/01-word-count.zed",
      raw: `// 01 word count: case-folded frequencies in code-point order
main(m: MainArgs) {
    words = m.stdin.concat(" ").split(" ").where(w -> w != "");
    counts = words.group(w -> w.lower).map(g -> g.count);  // Lower ->? int
    m.stdout <- for w -> n in counts { "\${w} \${n}" };
}`,
    },
    spreadsheet: {
      caption: "DBSP incremental spreadsheet · 26 lines · automatic dirty-cone recomputation (zed/corpus/15-spreadsheet.zed)",
      url: "https://github.com/ZedPL/zedc/blob/main/zed/corpus/15-spreadsheet.zed",
      raw: `/// Parses a \`name = formula\` edit line into a single-cell #set patch map.
edit(l: Utf8String) -> Map(Utf8String, #set(Utf8String)) {
    parts = l.split(" = ");
    {
        parts[0] else (#badEncoding | #ioError | #outOfBounds) -> @sentinel "" -> #set(
            parts[1] else (#badEncoding | #ioError | #outOfBounds) -> @sentinel "0",
        ),
    }
}

/// Evaluates a cell's '+'-separated formula recursively; absent cells default to 0.
valueOf(sheet: Map(Utf8String, Utf8String), name: Utf8String) -> int = match sheet[name] {
    #notFound -> 0,
    f -> f.split("+").map(t -> int(t) else #invalid -> @sentinel valueOf(sheet, t)).sum,
};

main(m: MainArgs) {
    run = loop t {
        initial .sheet: Map(Utf8String, Utf8String) = Map();
        sheet' = sheet.patch(edit(m.stdin[t] else (#badEncoding | #ioError | #outOfBounds) -> @sentinel ""));
        while t in m.stdin::domain;
    };
    m.stdout <- run::frames.map(f -> show(f.sheet)).orderedValues;
}`,
    },
    toolchain: {
      caption: "3-binary ZedPL suite · zero-SDK native/WASM/GPU compiler, JIT REPL & shell",
      url: "https://github.com/ZedPL/zedc#the-zed-toolchain-zedc-zedi-zedsh",
      raw: `# Install signed zedc, zedi, and zedsh binaries
curl -fsSL https://zedpl.org/install.sh | sh

# Verify, test, and build standalone < 1 MB native / WASI executables
zedc check --deny-warnings zed/corpus/01-word-count.zed
zedc build --strip --no-dwarf zed/corpus/01-word-count.zed -o word-count
zedc build --target wasm32-wasip1 --wasi zed/corpus/01-word-count.zed -o word-count.wasm

# Interactive JIT REPL & Zed-syntax shell
zedi -e '1 + 2 * 3'
zedsh -c 'files = \`ls -1\`; print(files.count)'`,
    },
  };

  const state = {
    meta: null,
    items: [],
    scope: "all",
    category: "All",
    quick: "all",
    query: "",
    sort: "relevance",
    view: "grid",
    limit: PAGE_SIZE,
    snippet: "wordcount",
    persona: "sharer",
    activeItem: null,
    filtered: [],
  };

  const els = {
    statRepos: document.getElementById("stat-repos"),
    statOrgStars: document.getElementById("stat-org-stars"),
    statEntries: document.getElementById("stat-entries"),
    statCats: document.getElementById("stat-cats"),
    statZedFiles: document.getElementById("stat-zed-files"),
    statLoc: document.getElementById("stat-loc"),
    statLean: document.getElementById("stat-lean"),
    statBenches: document.getElementById("stat-benches"),
    heroRelease: document.getElementById("hero-release"),
    codeSnippet: document.getElementById("code-snippet"),
    codeCaption: document.getElementById("code-caption"),
    codeSourceLink: document.getElementById("code-source-link"),
    copySnippetBtn: document.getElementById("copy-snippet-btn"),
    spotlightGrid: document.getElementById("spotlight-grid"),
    officialGrid: document.getElementById("official-grid"),
    breakdownSubsystems: document.getElementById("breakdown-subsystems"),
    chartSubsystemsTotal: document.getElementById("chart-subsystems-total"),
    chartTopLibs: document.getElementById("chart-top-libs"),
    breakdownCats: document.getElementById("breakdown-categories"),
    scopeAllCount: document.getElementById("scope-all-count"),
    searchInput: document.getElementById("search-input"),
    searchClear: document.getElementById("search-clear"),
    sortSelect: document.getElementById("sort-select"),
    categoryPills: document.getElementById("category-pills"),
    surpriseBtn: document.getElementById("surprise-btn"),
    resultsCount: document.getElementById("results-count"),
    resetFilters: document.getElementById("reset-filters"),
    emptyReset: document.getElementById("empty-reset"),
    emptyState: document.getElementById("empty-state"),
    repoGrid: document.getElementById("repo-grid"),
    repoTableWrap: document.getElementById("repo-table-wrap"),
    repoTableBody: document.getElementById("repo-table-body"),
    loadMoreWrap: document.getElementById("load-more-wrap"),
    loadMoreBtn: document.getElementById("load-more-btn"),
    dialog: document.getElementById("repo-dialog"),
    dialogOwner: document.getElementById("dialog-owner"),
    dialogTitle: document.getElementById("dialog-title"),
    dialogDesc: document.getElementById("dialog-desc"),
    dialogBadges: document.getElementById("dialog-badges"),
    dialogMetrics: document.getElementById("dialog-metrics"),
    dialogCmdBox: document.getElementById("dialog-cmd-box"),
    dialogCmdLabel: document.getElementById("dialog-cmd-label"),
    dialogCmd: document.getElementById("dialog-cmd"),
    dialogCopyCmd: document.getElementById("dialog-copy-cmd"),
    dialogGhLink: document.getElementById("dialog-gh-link"),
    dialogHomeLink: document.getElementById("dialog-home-link"),
    shareCanvas: document.getElementById("share-canvas"),
    shareText: document.getElementById("share-text"),
    shareXBtn: document.getElementById("share-x-btn"),
    shareCopyImg: document.getElementById("share-copy-img"),
    shareDlImg: document.getElementById("share-dl-img"),
    shareCopyLink: document.getElementById("share-copy-link"),
    themeToggle: document.getElementById("theme-toggle"),
    toast: document.getElementById("toast"),
  };

  // --- Utilities ---
  const fmtNum = (n) => new Intl.NumberFormat("en-US").format(n || 0);
  const fmtCompact = (n) => {
    if (!n) return "0";
    if (n >= 1_000_000) return `${(n / 1_000_000).toFixed(1)}M`;
    if (n >= 1_000) return `${(n / 1_000).toFixed(1)}k`;
    return String(n);
  };
  const fmtBytes = (b) => {
    if (!b) return "0 B";
    if (b >= 1_048_576) return `${(b / 1_048_576).toFixed(1)} MB`;
    if (b >= 1024) return `${(b / 1024).toFixed(1)} KB`;
    return `${b} B`;
  };
  const esc = (s) => {
    const div = document.createElement("div");
    div.textContent = s == null ? "" : String(s);
    return div.innerHTML;
  };

  let toastTimer = null;
  function showToast(msg) {
    els.toast.textContent = msg;
    els.toast.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {
      els.toast.hidden = true;
    }, 1900);
  }

  async function copyText(text, label = "Copied to clipboard") {
    try {
      await navigator.clipboard.writeText(text);
      showToast(label);
    } catch {
      const ta = document.createElement("textarea");
      ta.value = text;
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.append(ta);
      ta.select();
      document.execCommand("copy");
      ta.remove();
      showToast(label);
    }
  }

  // Lightweight syntax highlighter for Zed preview snippets
  function highlightZed(raw) {
    const lines = raw.split("\n");
    return lines
      .map((line) => {
        let out = esc(line);
        if (out.trimStart().startsWith("//") || out.trimStart().startsWith("# ")) {
          return `<span class="tok-com">${out}</span>`;
        }
        out = out.replace(/(&quot;[^&]*&quot;|"[^"]*")/g, '<span class="tok-str">$1</span>');
        out = out.replace(/(#[a-zA-Z][a-zA-Z0-9_]*)/g, '<span class="tok-atom">$1</span>');
        out = out.replace(/\b(main|initial|while|loop|match|else|for|in|where|group|map|Map|MainArgs|Utf8String|int|bool)\b/g, (m) => {
          if (["Map", "MainArgs", "Utf8String", "int", "bool"].includes(m)) return `<span class="tok-type">${m}</span>`;
          return `<span class="tok-kw">${m}</span>`;
        });
        out = out.replace(/(@sentinel)/g, '<span class="tok-atom">$1</span>');
        return out;
      })
      .join("\n");
  }

  function renderSnippet(key) {
    const s = SNIPPETS[key] || SNIPPETS.wordcount;
    state.snippet = key;
    els.codeSnippet.innerHTML = highlightZed(s.raw);
    els.codeCaption.textContent = s.caption;
    els.codeSourceLink.href = s.url;
    document.querySelectorAll(".code-tab").forEach((btn) => {
      const active = btn.dataset.snippet === key;
      btn.classList.toggle("active", active);
      btn.setAttribute("aria-selected", String(active));
    });
  }

  // --- Theme toggle (two-state per Modern Web Guidance) ---
  const themeMeta = document.querySelector('meta[name="color-scheme"]');
  const sysDarkMQ = window.matchMedia("(prefers-color-scheme: dark)");

  function getRenderedScheme() {
    const c = themeMeta.content;
    if (c === "light" || c === "dark") return c;
    return sysDarkMQ.matches ? "dark" : "light";
  }

  els.themeToggle.addEventListener("click", () => {
    const target = getRenderedScheme() === "dark" ? "light" : "dark";
    const sys = sysDarkMQ.matches ? "dark" : "light";
    try {
      if (target === sys) {
        localStorage.removeItem("color-scheme");
        themeMeta.content = "light dark";
      } else {
        localStorage.setItem("color-scheme", target);
        themeMeta.content = target;
      }
    } catch {
      themeMeta.content = target === sys ? "light dark" : target;
    }
  });

  window.addEventListener("storage", (e) => {
    if (e.key === "color-scheme") {
      themeMeta.content = e.newValue === "light" || e.newValue === "dark" ? e.newValue : "light dark";
    }
  });

  // Safari fallback for <dialog closedby="any">
  if (!("closedBy" in HTMLDialogElement.prototype)) {
    els.dialog.addEventListener("click", (event) => {
      if (event.target !== els.dialog) return;
      const rect = els.dialog.getBoundingClientRect();
      const inside =
        rect.top <= event.clientY &&
        event.clientY <= rect.top + rect.height &&
        rect.left <= event.clientX &&
        event.clientX <= rect.left + rect.width;
      if (!inside) els.dialog.close();
    });
  }

  // --- Charts ---
  function renderSubsystemBars(subsystems) {
    if (!subsystems || !subsystems.length) return;
    const maxB = Math.max(...subsystems.map((d) => d.bytes), 1);
    const totalB = subsystems.reduce((s, d) => s + d.bytes, 0);
    els.chartSubsystemsTotal.textContent = `${fmtBytes(totalB)} tracked`;
    els.breakdownSubsystems.innerHTML = subsystems
      .map((d) => {
        const w = Math.max(2, (d.bytes / maxB) * 100);
        return `
          <div class="bar-row">
            <span class="bar-label">${esc(d.label)}</span>
            <span class="bar-val">${fmtBytes(d.bytes)} · ${fmtNum(d.files)} files</span>
            <div class="bar-track"><div class="bar-fill" style="width:${w.toFixed(1)}%"></div></div>
          </div>`;
      })
      .join("");
  }

  function renderTopLibsChart(libs) {
    if (!libs || !libs.length) return;
    const width = 540;
    const height = 225;
    const padL = 10;
    const padR = 10;
    const padT = 22;
    const padB = 42;
    const innerW = width - padL - padR;
    const innerH = height - padT - padB;
    const maxV = Math.max(...libs.map((d) => d.bytes), 1);
    const gap = 8;
    const barW = innerW / libs.length - gap;

    const bars = libs
      .map((d, i) => {
        const h = Math.max(6, (d.bytes / maxV) * innerH);
        const x = padL + i * (innerW / libs.length) + gap / 2;
        const y = padT + innerH - h;
        const kb = `${Math.round(d.bytes / 1024)}k`;
        return `
          <g>
            <rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${barW.toFixed(1)}" height="${h.toFixed(1)}" rx="5" fill="url(#lib-bar-grad)" opacity="${(0.55 + (1 - i / libs.length) * 0.45).toFixed(2)}">
              <title>zed.lib.${esc(d.label)}: ${fmtBytes(d.bytes)} (${d.files} .zed files)</title>
            </rect>
            <text x="${(x + barW / 2).toFixed(1)}" y="${(y - 6).toFixed(1)}" text-anchor="middle" font-size="9.5" fill="var(--muted)" font-family="var(--font-mono)">${kb}</text>
            <text x="${(x + barW / 2).toFixed(1)}" y="${height - 20}" text-anchor="middle" font-size="10" fill="var(--ink)" font-family="var(--font-mono)">${esc(d.label.slice(0, 7))}</text>
          </g>`;
      })
      .join("");

    els.chartTopLibs.innerHTML = `<svg viewBox="0 0 ${width} ${height}" width="${width}" height="${height}" aria-hidden="true">
      <defs>
        <linearGradient id="lib-bar-grad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="var(--accent)"/>
          <stop offset="100%" stop-color="var(--accent-2)"/>
        </linearGradient>
      </defs>
      <line x1="${padL}" y1="${padT + innerH}" x2="${width - padR}" y2="${padT + innerH}" stroke="var(--line-strong)" stroke-width="1"/>
      ${bars}
    </svg>`;
  }

  function renderCategoryBars(cats) {
    if (!cats || !cats.length) return;
    const maxC = Math.max(...cats.map((c) => c.count), 1);
    els.breakdownCats.innerHTML = cats
      .map((c) => {
        const w = Math.max(4, (c.count / maxC) * 100);
        return `
          <button type="button" class="bar-row" data-jump-cat="${esc(c.name)}">
            <span class="bar-label">${esc(c.name)}</span>
            <span class="bar-val">${c.count}</span>
            <div class="bar-track"><div class="bar-fill" style="width:${w.toFixed(1)}%"></div></div>
          </button>`;
      })
      .join("");
  }

  // --- Cards & Table ---
  function starSvg() {
    return `<svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/></svg>`;
  }

  function createCard(x) {
    const art = document.createElement("article");
    art.className = `repo-card${x.featured ? " is-featured" : ""}`;
    const pct = Math.round((x.zedShare || 0) * 100);
    const offTag = x.official ? `<span class="badge badge-official">official</span>` : "";
    const kindTag = `<span class="badge badge-kind">${esc(x.kind)}</span>`;
    const extraTags = (x.tags || [])
      .filter((t) => t !== "official" && t !== x.kind)
      .slice(0, 2)
      .map((t) => `<span class="badge">#${esc(t)}</span>`)
      .join("");
    const rightMeta =
      x.zedFiles > 0
        ? `${x.zedFiles} .zed`
        : x.files > 0
          ? `${x.files} ${x.files === 1 ? "file" : "files"}`
          : esc(x.language || "Guide");
    const metricBadge =
      x.kind === "repo" || x.kind === "community"
        ? `<span class="card-stars" aria-label="${fmtNum(x.stars)} stars">${starSvg()}${fmtCompact(x.stars)}</span>`
        : `<span class="badge">${esc(x.language)}</span>`;

    art.innerHTML = `
      <div class="card-head">
        <div class="card-title-wrap">
          <span class="card-owner">${esc(x.owner)}/</span>
          <h3 class="card-title">
            <button type="button" class="card-open" data-open="${esc(x.id)}">${esc(x.name)}</button>
          </h3>
        </div>
        ${metricBadge}
      </div>
      <p class="card-desc">${esc(x.description)}</p>
      <div class="card-tags">${offTag}${kindTag}${extraTags}</div>
      <div class="card-foot">
        <span class="meter-wrap">
          ${pct > 0 ? `<span class="meter-track" aria-hidden="true"><span class="meter-fill" style="width:${pct}%"></span></span><span>${pct}% Zed</span>` : `<span>${esc(x.category)}</span>`}
        </span>
        <span>${rightMeta}</span>
      </div>`;
    return art;
  }

  function renderTableRow(x) {
    const tr = document.createElement("tr");
    const filesTxt = x.zedFiles > 0 ? `${fmtNum(x.zedFiles)} .zed` : x.files > 0 ? fmtNum(x.files) : "—";
    const locTxt = x.codeLines > 0 ? `~${fmtCompact(x.codeLines)}` : "—";
    const starsTxt = x.kind === "repo" || x.kind === "community" ? fmtNum(x.stars) : "—";
    tr.innerHTML = `
      <td>
        <button type="button" class="card-open" data-open="${esc(x.id)}"><strong>${esc(x.name)}</strong></button>
        <div class="card-owner">${esc(x.owner)}</div>
      </td>
      <td><span class="badge badge-kind">${esc(x.kind)}</span></td>
      <td>${esc(x.category)}</td>
      <td class="num">${filesTxt}</td>
      <td class="num">${locTxt}</td>
      <td class="num">${starsTxt}</td>`;
    return tr;
  }

  // --- Filtering & Rendering ---
  function applyFilters() {
    const q = state.query.trim().toLowerCase();
    let list = state.items.filter((x) => {
      if (state.scope === "repo" && x.kind !== "repo" && x.kind !== "community") return false;
      if (state.scope === "library" && x.kind !== "library") return false;
      if (state.scope === "spec" && x.kind !== "spec" && x.kind !== "learning") return false;
      if (state.category !== "All" && x.category !== state.category) return false;
      if (state.quick === "featured" && !x.featured) return false;
      if (state.quick === "pure" && (x.zedShare || 0) < 0.85) return false;
      if (state.quick === "install" && !x.installCmd) return false;
      if (q) {
        const hay = `${x.name} ${x.owner} ${x.id} ${x.description} ${x.category} ${(x.tags || []).join(" ")}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    list.sort((a, b) => {
      switch (state.sort) {
        case "files":
          return (b.zedFiles || 0) - (a.zedFiles || 0) || (b.files || 0) - (a.files || 0);
        case "loc":
          return (b.codeLines || 0) - (a.codeLines || 0) || (b.bytes || 0) - (a.bytes || 0);
        case "stars":
          return (b.stars || 0) - (a.stars || 0) || a.name.localeCompare(b.name);
        case "name":
          return a.name.localeCompare(b.name);
        default:
          return (
            (a.official ? 0 : 1) - (b.official ? 0 : 1) ||
            (a.featured ? 0 : 1) - (b.featured ? 0 : 1) ||
            (b.stars || 0) - (a.stars || 0) ||
            (b.zedFiles || 0) - (a.zedFiles || 0) ||
            a.name.localeCompare(b.name)
          );
      }
    });

    state.filtered = list;
    renderDirectory();
  }

  function renderDirectory() {
    const list = state.filtered;
    const shown = list.slice(0, state.limit);
    const hasFilters = state.scope !== "all" || state.category !== "All" || state.quick !== "all" || state.query.trim() !== "";
    els.resetFilters.hidden = !hasFilters;
    els.resultsCount.textContent = `Showing ${shown.length} of ${list.length} entries`;

    if (list.length === 0) {
      els.repoGrid.hidden = true;
      els.repoTableWrap.hidden = true;
      els.emptyState.hidden = false;
      els.loadMoreWrap.hidden = true;
      return;
    }

    els.emptyState.hidden = true;
    els.loadMoreWrap.hidden = shown.length >= list.length;

    if (state.view === "table") {
      els.repoGrid.hidden = true;
      els.repoTableWrap.hidden = false;
      els.repoTableBody.replaceChildren(...shown.map(renderTableRow));
    } else {
      els.repoTableWrap.hidden = true;
      els.repoGrid.hidden = false;
      els.repoGrid.replaceChildren(...shown.map(createCard));
    }
  }

  function resetAllFilters() {
    state.scope = "all";
    state.category = "All";
    state.quick = "all";
    state.query = "";
    state.limit = PAGE_SIZE;
    els.searchInput.value = "";
    els.searchClear.hidden = true;
    syncControlStates();
    applyFilters();
  }

  function syncControlStates() {
    document.querySelectorAll(".seg-btn").forEach((b) => {
      const active = b.dataset.scope === state.scope;
      b.classList.toggle("active", active);
      b.setAttribute("aria-pressed", String(active));
    });
    document.querySelectorAll(".cat-pill").forEach((b) => {
      const active = b.dataset.cat === state.category;
      b.classList.toggle("active", active);
      b.setAttribute("aria-pressed", String(active));
    });
    document.querySelectorAll(".q-pill").forEach((b) => {
      const active = b.dataset.quick === state.quick;
      b.classList.toggle("active", active);
      b.setAttribute("aria-pressed", String(active));
    });
  }

  // --- Dialog & Share Card Canvas ---
  function drawShareCard(x) {
    const canvas = els.shareCanvas;
    const ctx = canvas.getContext("2d");
    const W = 1200;
    const H = 630;

    // Deep slate gradient background
    const bg = ctx.createLinearGradient(0, 0, W, H);
    bg.addColorStop(0, "#090e1a");
    bg.addColorStop(0.55, "#0f172a");
    bg.addColorStop(1, "#1a1b3a");
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    // Subtle glow accents
    const g1 = ctx.createRadialGradient(200, 120, 20, 200, 120, 460);
    g1.addColorStop(0, "rgba(56, 189, 248, 0.24)");
    g1.addColorStop(1, "rgba(56, 189, 248, 0)");
    ctx.fillStyle = g1;
    ctx.fillRect(0, 0, W, H);

    const g2 = ctx.createRadialGradient(1040, 520, 30, 1040, 520, 460);
    g2.addColorStop(0, "rgba(129, 140, 248, 0.25)");
    g2.addColorStop(1, "rgba(129, 140, 248, 0)");
    ctx.fillStyle = g2;
    ctx.fillRect(0, 0, W, H);

    // Card border
    ctx.strokeStyle = "rgba(56, 189, 248, 0.35)";
    ctx.lineWidth = 3;
    ctx.strokeRect(28, 28, W - 56, H - 56);

    // Top brand badge
    ctx.fillStyle = "#38bdf8";
    ctx.font = '600 22px "JetBrains Mono", monospace';
    ctx.fillText("AWESOME ZED  ·  ZedPL ECOSYSTEM", 72, 92);

    // Kind pill
    const kindLabel = (x.official ? "OFFICIAL " : "") + x.kind.toUpperCase();
    ctx.fillStyle = "rgba(56, 189, 248, 0.16)";
    ctx.fillRect(72, 120, Math.max(150, kindLabel.length * 14 + 34), 38);
    ctx.fillStyle = "#e0f2fe";
    ctx.font = '600 18px "JetBrains Mono", monospace';
    ctx.fillText(kindLabel, 89, 146);

    // Title
    ctx.fillStyle = "#f8fafc";
    ctx.font = '700 60px "Space Grotesk", sans-serif';
    ctx.fillText(x.name.slice(0, 28), 72, 232);

    // Owner / Category
    ctx.fillStyle = "#94a3b8";
    ctx.font = '500 25px "JetBrains Mono", monospace';
    ctx.fillText(`${x.owner}  ·  ${x.category}`, 72, 276);

    // Wrapped description
    ctx.fillStyle = "#cbd5e1";
    ctx.font = '400 27px "Instrument Sans", sans-serif';
    const words = x.description.split(/\s+/);
    let line = "";
    let y = 344;
    let linesDrawn = 0;
    for (const w of words) {
      const test = line ? `${line} ${w}` : w;
      if (ctx.measureText(test).width > W - 150) {
        ctx.fillText(line, 72, y);
        line = w;
        y += 38;
        linesDrawn++;
        if (linesDrawn >= 3) break;
      } else {
        line = test;
      }
    }
    if (line && linesDrawn < 3) ctx.fillText(line, 72, y);

    // Bottom metric chips
    const stats = [];
    if (x.kind === "repo" || x.kind === "community") stats.push(["STARS", fmtNum(x.stars)]);
    if (x.zedFiles > 0) stats.push([".ZED FILES", fmtNum(x.zedFiles)]);
    else if (x.files > 0) stats.push(["FILES", fmtNum(x.files)]);
    if (x.codeLines > 0) stats.push(["EST. LOC", fmtCompact(x.codeLines)]);
    stats.push(["LICENSE", x.license || "MIT"]);

    let sx = 72;
    for (const [label, val] of stats.slice(0, 4)) {
      ctx.fillStyle = "rgba(15, 23, 42, 0.85)";
      ctx.fillRect(sx, 496, 210, 74);
      ctx.strokeStyle = "rgba(148, 163, 184, 0.25)";
      ctx.lineWidth = 1.5;
      ctx.strokeRect(sx, 496, 210, 74);
      ctx.fillStyle = "#94a3b8";
      ctx.font = '600 14px "JetBrains Mono", monospace';
      ctx.fillText(label, sx + 18, 524);
      ctx.fillStyle = "#38bdf8";
      ctx.font = '700 28px "Space Grotesk", sans-serif';
      ctx.fillText(val, sx + 18, 556);
      sx += 230;
    }

    // Bottom right URL
    ctx.fillStyle = "#818cf8";
    ctx.font = '600 20px "JetBrains Mono", monospace';
    ctx.fillText("zedpl.org", W - 180, 92);
  }

  function updateShareText() {
    const x = state.activeItem;
    if (!x) return;
    const msg =
      state.persona === "creator"
        ? `I built ${x.name} for the Zed (ZedPL) dataflow programming language — ${x.description}\n\n${x.url}`
        : `Checking out ${x.name} in the Zed (ZedPL) ecosystem — ${x.description}\n\n${x.url}`;
    els.shareText.value = msg;
    els.shareXBtn.href = `https://twitter.com/intent/tweet?text=${encodeURIComponent(msg)}`;
  }

  function openDialog(id) {
    const x = state.items.find((it) => it.id === id);
    if (!x) return;
    state.activeItem = x;

    els.dialogOwner.textContent = `${x.owner} / ${x.repo}`;
    els.dialogTitle.textContent = x.name;
    els.dialogDesc.textContent = x.description;

    const badges = [];
    if (x.official) badges.push(`<span class="badge badge-official">official</span>`);
    badges.push(`<span class="badge badge-kind">${esc(x.kind)}</span>`);
    badges.push(`<span class="badge">${esc(x.category)}</span>`);
    (x.tags || []).slice(0, 4).forEach((t) => badges.push(`<span class="badge">#${esc(t)}</span>`));
    els.dialogBadges.innerHTML = badges.join("");

    const metrics = [
      ["Language", x.language || "Zed"],
      ["License", x.license || "MIT"],
    ];
    if (x.kind === "repo" || x.kind === "community") {
      metrics.push(["Stars", fmtNum(x.stars)]);
      metrics.push(["Forks", fmtNum(x.forks)]);
    }
    if (x.zedFiles > 0) metrics.push([".zed Files", fmtNum(x.zedFiles)]);
    else if (x.files > 0) metrics.push(["Files", fmtNum(x.files)]);
    if (x.codeLines > 0) metrics.push(["Est. LOC", `~${fmtCompact(x.codeLines)}`]);
    els.dialogMetrics.innerHTML = metrics
      .slice(0, 4)
      .map(([k, v]) => `<div class="metric-item"><dt>${esc(k)}</dt><dd>${esc(v)}</dd></div>`)
      .join("");

    const cmd = x.installCmd || x.cloneCmd || "";
    if (cmd) {
      els.dialogCmdBox.hidden = false;
      els.dialogCmdLabel.textContent = x.installCmd ? "Install / run" : "Inspect source";
      els.dialogCmd.textContent = cmd;
    } else {
      els.dialogCmdBox.hidden = true;
    }

    els.dialogGhLink.href = x.githubUrl || x.url;
    if (x.homepage && x.homepage !== x.githubUrl) {
      els.dialogHomeLink.hidden = false;
      els.dialogHomeLink.href = x.homepage;
    } else {
      els.dialogHomeLink.hidden = true;
    }

    drawShareCard(x);
    updateShareText();
    els.dialog.showModal();
  }

  // --- Event Wiring ---
  document.querySelectorAll(".code-tab").forEach((btn) => {
    btn.addEventListener("click", () => renderSnippet(btn.dataset.snippet));
  });
  els.copySnippetBtn.addEventListener("click", () => {
    copyText(SNIPPETS[state.snippet].raw, "Snippet copied");
  });

  document.addEventListener("click", (e) => {
    const openBtn = e.target.closest("[data-open]");
    if (openBtn) {
      openDialog(openBtn.dataset.open);
      return;
    }
    const copyBtn = e.target.closest(".copy-btn");
    if (copyBtn) {
      copyText(copyBtn.dataset.copy, "Copied command");
      return;
    }
    const jumpCat = e.target.closest("[data-jump-cat]");
    if (jumpCat) {
      state.category = jumpCat.dataset.jumpCat;
      state.scope = "all";
      state.limit = PAGE_SIZE;
      syncControlStates();
      applyFilters();
      document.getElementById("directory").scrollIntoView({ behavior: "smooth" });
    }
  });

  els.searchInput.addEventListener("input", (e) => {
    state.query = e.target.value;
    state.limit = PAGE_SIZE;
    els.searchClear.hidden = !state.query;
    applyFilters();
  });
  els.searchClear.addEventListener("click", () => {
    state.query = "";
    els.searchInput.value = "";
    els.searchClear.hidden = true;
    applyFilters();
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "/" && document.activeElement.tagName !== "INPUT" && document.activeElement.tagName !== "TEXTAREA") {
      e.preventDefault();
      els.searchInput.focus();
    }
  });

  document.querySelectorAll(".seg-btn").forEach((b) => {
    b.addEventListener("click", () => {
      state.scope = b.dataset.scope;
      state.limit = PAGE_SIZE;
      syncControlStates();
      applyFilters();
    });
  });
  document.querySelectorAll(".q-pill").forEach((b) => {
    b.addEventListener("click", () => {
      state.quick = b.dataset.quick;
      state.limit = PAGE_SIZE;
      syncControlStates();
      applyFilters();
    });
  });
  els.sortSelect.addEventListener("change", (e) => {
    state.sort = e.target.value;
    applyFilters();
  });
  document.querySelectorAll(".view-btn").forEach((b) => {
    b.addEventListener("click", () => {
      state.view = b.dataset.view;
      document.querySelectorAll(".view-btn").forEach((x) => {
        const active = x === b;
        x.classList.toggle("active", active);
        x.setAttribute("aria-pressed", String(active));
      });
      renderDirectory();
    });
  });

  els.resetFilters.addEventListener("click", resetAllFilters);
  els.emptyReset.addEventListener("click", resetAllFilters);
  els.loadMoreBtn.addEventListener("click", () => {
    state.limit += PAGE_SIZE;
    renderDirectory();
  });
  els.surpriseBtn.addEventListener("click", () => {
    if (!state.items.length) return;
    const pick = state.items[Math.floor(Math.random() * state.items.length)];
    openDialog(pick.id);
  });

  document.querySelectorAll(".persona-btn").forEach((b) => {
    b.addEventListener("click", () => {
      state.persona = b.dataset.persona;
      document.querySelectorAll(".persona-btn").forEach((x) => {
        const active = x === b;
        x.classList.toggle("active", active);
        x.setAttribute("aria-pressed", String(active));
      });
      updateShareText();
    });
  });
  els.shareText.addEventListener("input", () => {
    els.shareXBtn.href = `https://twitter.com/intent/tweet?text=${encodeURIComponent(els.shareText.value)}`;
  });
  els.dialogCopyCmd.addEventListener("click", () => {
    copyText(els.dialogCmd.textContent, "Copied command");
  });
  els.shareCopyLink.addEventListener("click", () => {
    if (state.activeItem) copyText(state.activeItem.url, "Copied link");
  });
  els.shareDlImg.addEventListener("click", () => {
    if (!state.activeItem) return;
    const a = document.createElement("a");
    a.download = `awesome-zed-${state.activeItem.name.toLowerCase().replace(/[^a-z0-9]+/g, "-")}.png`;
    a.href = els.shareCanvas.toDataURL("image/png");
    a.click();
    showToast("Saved PNG card");
  });
  els.shareCopyImg.addEventListener("click", async () => {
    try {
      const blob = await new Promise((res) => els.shareCanvas.toBlob(res, "image/png"));
      await navigator.clipboard.write([new ClipboardItem({ "image/png": blob })]);
      showToast("Copied card image");
    } catch {
      showToast("Use Save PNG on this browser");
    }
  });

  // --- Bootstrap ---
  async function init() {
    renderSnippet("wordcount");
    try {
      const resp = await fetch("data.json");
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const data = await resp.json();
      state.meta = data.meta;
      state.items = data.items || [];

      const m = state.meta;
      els.heroRelease.textContent = m.coreRelease;
      els.statRepos.textContent = fmtNum(m.officialRepos);
      els.statOrgStars.textContent = `${fmtNum(m.totalOrgStars)} combined org ★`;
      els.statEntries.textContent = fmtNum(m.totalEntries);
      els.statCats.textContent = `across ${m.categories.length} categories`;
      els.statZedFiles.textContent = fmtNum(m.totalZedFiles);
      els.statLoc.textContent = `~${fmtCompact(m.totalEstLoc)} est. LOC`;
      els.statLean.textContent = fmtNum(m.leanProofFiles);
      els.statBenches.textContent = `${m.benchSuites} c_vs_zed suites`;
      els.scopeAllCount.textContent = String(m.totalEntries);

      // Spotlight
      const featured = state.items.filter((x) => x.featured).slice(0, 12);
      els.spotlightGrid.replaceChildren(...featured.map(createCard));

      // Official repos
      const official = state.items.filter((x) => x.official);
      els.officialGrid.replaceChildren(...official.map(createCard));

      // Charts
      renderSubsystemBars(m.subsystemSizes);
      renderTopLibsChart(m.topLibPackages);
      renderCategoryBars(m.categories);

      // Category filter pills
      const allCats = [{ name: "All", count: m.totalEntries }, ...m.categories];
      els.categoryPills.innerHTML = allCats
        .map(
          (c) =>
            `<button type="button" class="cat-pill${c.name === "All" ? " active" : ""}" data-cat="${esc(c.name)}" aria-pressed="${c.name === "All"}">${esc(c.name)} <span class="seg-count">${c.count}</span></button>`
        )
        .join("");
      els.categoryPills.querySelectorAll(".cat-pill").forEach((btn) => {
        btn.addEventListener("click", () => {
          state.category = btn.dataset.cat;
          state.limit = PAGE_SIZE;
          syncControlStates();
          applyFilters();
        });
      });

      applyFilters();
    } catch (err) {
      els.resultsCount.textContent = `Failed to load data.json (${err.message}). Serve site/ over HTTP.`;
    }
  }

  init();
})();
