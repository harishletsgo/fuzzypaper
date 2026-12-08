/* ==========================================================================
   Technical Yellowpaper Interactive App (2013 -> 2026)
   Data-driven SVG visualizations, Matt 5:3 Explorer, Timeline & Accessibility
   ========================================================================== */

(function () {
  "use strict";

  const SVG_NS = "http://www.w3.org/2000/svg";

  /* ------------------------------------------------------------------------
     1. Verified Historical Timeline Data (Primary Dates Checked Live, Dec 2026)
     ------------------------------------------------------------------------ */
  const TIMELINE_MILESTONES = [
    {
      date: "~1830",
      delta: "−183 yrs",
      cat: "foundation",
      title: "The Treasury of Scripture Knowledge (TSK)",
      cite: "Samuel Bagster, London (~500,000 print cross-references; OpenBible digital graph: 30,290 nodes, 341,478 edges)",
      desc: "Human-curated canonical cross-reference graph linking verses across Old and New Testaments—the empirical substrate behind Contextual Branching.",
      url: "https://www.openbible.info/labs/cross-references/",
    },
    {
      date: "1973 & 1981",
      delta: "−40 / −32 yrs",
      cat: "foundation",
      title: "Fuzzy ISODATA & Formal Fuzzy C-Means (FCM)",
      cite: "J. C. Dunn, J. Cybernetics 3(1):32–57 (1973); J. C. Bezdek, Pattern Recognition with Fuzzy Objective Function Algorithms, Plenum Press (1981)",
      desc: "Established continuous soft partition matrices W and the alternating minimization objective J_m used in both the 2013 paper and this 2026 spherical reconstruction.",
      url: "https://doi.org/10.1007/978-1-4757-0450-1",
    },
    {
      date: "Aug 1991",
      delta: "−22 yrs",
      cat: "foundation",
      title: "Xie–Beni Fuzzy Cluster Validity Index (V_XB)",
      cite: "X. L. Xie & G. Beni, IEEE TPAMI 13(8):841–847 (Aug 1991)",
      desc: "Formal compactness-to-separation ratio for comparing candidate fuzzy cluster counts (used here to ablate c=2 vs. c=3 in §6).",
      url: "https://doi.org/10.1109/34.85677",
    },
    {
      date: "Dec 2002",
      delta: "−10.8 yrs",
      cat: "foundation",
      title: "Linear-Time Lexical Chaining & BrainMap Context Mapping",
      cite: "H. G. Silber & K. F. McCoy, Computational Linguistics 28(4):487–496 (Dec 2002); P. T. Fox & J. L. Lancaster, Nature Reviews Neuroscience (2002)",
      desc: "Directly cited as References [2] and [4] in the 2013 paper—providing the lexical cohesion algorithm and context/content separation lens.",
      url: "https://aclanthology.org/J02-4004/",
    },
    {
      date: "Jan 16, 2013",
      delta: "−9 mos",
      cat: "embed",
      title: "Word2Vec: Dense Distributional Word Vectors",
      cite: "T. Mikolov et al., arXiv:1301.3781 (v1 Jan 16, 2013; v3 Sep 7, 2013; NIPS follow-up Dec 2013)",
      desc: "Published the very same year as the IJARCSSE Beatitudes paper, just as neural vector representations began superseding WordNet/synonym lexical chains.",
      url: "https://arxiv.org/abs/1301.3781",
    },
    {
      date: "Oct 2013",
      delta: "ANCHOR · T = 0",
      cat: "anchor",
      isAnchor: true,
      title: "Rajkumar, Devadoss, & Prasanna — Triadic Contextual Branching + FCM",
      cite: "IJARCSSE Vol. 3, Issue 10, pp. 611–616 (Oct 2013) · 1-week undergraduate sprint, HCL Pentium + 32 GB RAM",
      desc: "Proposed expanding Input/Output/Hidden verse layers across Biblical cross-reference trees and quantifying contextual cohesion via Fuzzy C-Means (Case 1 Matt. 5:3 mean = 0.72332).",
      url: "./assets/Rajkumar-Devadoss-Prasanna-2013-IJARCSSE.pdf",
    },
    {
      date: "Dec 5, 2013",
      delta: "+2 mos",
      cat: "graph",
      title: "TransE: Translating Embeddings for Knowledge Graphs",
      cite: "A. Bordes et al., NeurIPS / NIPS 26 (Dec 5, 2013)",
      desc: "Introduced just two months after the 2013 paper: models semantic relations as vector bridges (h + r ≈ t)—the exact geometric formalism matching our §6 Hidden-Bridge finding.",
      url: "https://papers.nips.cc/paper/5071-translating-embeddings-for-modeling-multi-relational-data",
    },
    {
      date: "Mar 26, 2014",
      delta: "+5 mos",
      cat: "graph",
      title: "DeepWalk: Online Learning of Graph Representations",
      cite: "B. Perozzi, R. Al-Rfou, & S. Skiena, arXiv:1403.6652 (Mar 26, 2014; KDD 2014)",
      desc: "Pioneered mapping graph-neighborhood walks into continuous vector spaces—formalizing graph branching as representation learning.",
      url: "https://arxiv.org/abs/1403.6652",
    },
    {
      date: "Oct 2014",
      delta: "+1.0 yr",
      cat: "embed",
      title: "GloVe: Global Vectors for Word Representation",
      cite: "J. Pennington, R. Socher, & C. D. Manning, EMNLP 2014 (Oct 25–29, 2014)",
      desc: "Unified global corpus co-occurrence statistics with dense geometric spaces, cementing cosine geometry as NLP’s default similarity metric.",
      url: "https://aclanthology.org/D14-1162/",
    },
    {
      date: "Aug 21, 2015",
      delta: "+1.8 yrs",
      cat: "embed",
      title: "SNLI: Formalizing Natural Language Inference (Premise ⇒ Hypothesis)",
      cite: "S. R. Bowman et al., arXiv:1508.05326 (Aug 21, 2015; EMNLP 2015)",
      desc: "Standardized Premise-to-Hypothesis textual entailment—the modern NLP benchmark corresponding to the Beatitudes’ Input Condition ⇒ Output Promise structure.",
      url: "https://arxiv.org/abs/1508.05326",
    },
    {
      date: "Jul–Sep 2016",
      delta: "+2.8 yrs",
      cat: "graph",
      title: "node2vec & Graph Convolutional Networks (GCN)",
      cite: "A. Grover & J. Leskovec, arXiv:1607.00653 (Jul 3, 2016); T. N. Kipf & M. Welling, arXiv:1609.02907 (Sep 9, 2016)",
      desc: "Established biased BFS/DFS graph walks and spectral message-passing over multi-hop graph neighborhoods.",
      url: "https://arxiv.org/abs/1609.02907",
    },
    {
      date: "Jun 12, 2017",
      delta: "+3.7 yrs",
      cat: "embed",
      title: "Attention Is All You Need (The Transformer)",
      cite: "A. Vaswani et al., arXiv:1706.03762 (Jun 12, 2017; NeurIPS 2017)",
      desc: "Replaced recurrent and sparse lexical models with multi-head contextual self-attention across entire sentences and passages.",
      url: "https://arxiv.org/abs/1706.03762",
    },
    {
      date: "Jan 22, 2018",
      delta: "+4.3 yrs",
      cat: "graph",
      title: "GNN Oversmoothing: Why Deep Graph Hops Blur Representations",
      cite: "Q. Li, Z. Han, & X.-M. Wu, arXiv:1801.07606 (Jan 22, 2018; AAAI 2018 Oral)",
      desc: "Proved that repeated neighborhood aggregation drives node representations toward a shared stationary subspace—precisely explaining our §7 k=2,3 dilution collapse.",
      url: "https://arxiv.org/abs/1801.07606",
    },
    {
      date: "Sep–Oct 2018",
      delta: "+5.0 yrs",
      cat: "embed",
      title: "HotpotQA (Multi-Hop Reasoning) & BERT",
      cite: "Z. Yang et al., arXiv:1809.09600 (Sep 25, 2018); J. Devlin et al., arXiv:1810.04805 (Oct 11, 2018)",
      desc: "Paired multi-hop bridge-entity reasoning across text corpora with deep bidirectional contextual language representations.",
      url: "https://arxiv.org/abs/1810.04805",
    },
    {
      date: "Aug–Sep 2019",
      delta: "+5.9 yrs",
      cat: "embed",
      title: "Sentence-BERT & Contextual Embedding Anisotropy",
      cite: "N. Reimers & I. Gurevych, arXiv:1908.10084 (Aug 27, 2019); K. Ethayarajh, arXiv:1909.00512 (Sep 2, 2019)",
      desc: "Delivered both the spherical sentence-embedding architecture powering our 2026 reconstruction (MiniLM) AND the anisotropy theory explaining our 0.9205 raw KJV centroid mirage.",
      url: "https://arxiv.org/abs/1909.00512",
    },
    {
      date: "May 22, 2020",
      delta: "+6.6 yrs",
      cat: "graph",
      title: "Retrieval-Augmented Generation (RAG)",
      cite: "P. Lewis et al., arXiv:2005.11401 (May 22, 2020; NeurIPS Dec 2020)",
      desc: "Formalized grounding claims and generation in dense passage retrieval over an external document index.",
      url: "https://arxiv.org/abs/2005.11401",
    },
    {
      date: "Apr 13, 2021",
      delta: "+7.5 yrs",
      cat: "graph",
      title: "QA-GNN: Joint Language Model + Knowledge Graph Reasoning",
      cite: "M. Yasunaga et al., arXiv:2104.06378 (Apr 13, 2021; NAACL 2021)",
      desc: "Fused pretrained sentence embeddings with retrieved local knowledge-graph subgraphs to score premise-to-answer coherence.",
      url: "https://arxiv.org/abs/2104.06378",
    },
    {
      date: "Jan 28, 2022",
      delta: "+8.3 yrs",
      cat: "embed",
      title: "Chain-of-Thought Prompting (Intermediate Latent Bridges)",
      cite: "J. Wei et al., arXiv:2201.11903 (Jan 28, 2022; NeurIPS 2022)",
      desc: "Demonstrated that explicit intermediate conceptual steps unlock reasoning between distant premise and conclusion statements.",
      url: "https://arxiv.org/abs/2201.11903",
    },
    {
      date: "Apr 24, 2024",
      delta: "+10.5 yrs",
      cat: "graph",
      title: "Microsoft GraphRAG: Graph Community Clustering over Closed Corpora",
      cite: "D. Edge et al., arXiv:2404.16130 (Apr 24, 2024)",
      desc: "Formalized combining entity/passage graphs with hierarchical community clustering to query thematic coherence across a closed corpus—a decade after the 2013 Contextual Branching prototype.",
      url: "https://arxiv.org/abs/2404.16130",
    },
  ];

  /* ------------------------------------------------------------------------
     2. Dark-Mode Two-State Toggle (Modern Web Guidance spec)
     ------------------------------------------------------------------------ */
  function initThemeToggle() {
    const meta = document.querySelector('meta[name="color-scheme"]');
    const btn = document.getElementById("theme-toggle");
    if (!meta || !btn) return;

    const mql = window.matchMedia("(prefers-color-scheme: dark)");

    function getSystemScheme() {
      return mql.matches ? "dark" : "light";
    }

    function getStoredScheme() {
      try {
        const val = localStorage.getItem("color-scheme");
        return val === "light" || val === "dark" ? val : null;
      } catch (_) {
        return null;
      }
    }

    function getRenderedScheme() {
      return getStoredScheme() ?? getSystemScheme();
    }

    function applyMeta(val) {
      meta.content = val ?? "light dark";
    }

    btn.addEventListener("click", () => {
      const rendered = getRenderedScheme();
      const target = rendered === "dark" ? "light" : "dark";
      const sys = getSystemScheme();

      if (target === sys) {
        try { localStorage.removeItem("color-scheme"); } catch (_) {}
        applyMeta(null);
      } else {
        try { localStorage.setItem("color-scheme", target); } catch (_) {}
        applyMeta(target);
      }
    });

    window.addEventListener("storage", (ev) => {
      if (ev.key === "color-scheme") {
        applyMeta(getStoredScheme());
      }
    });
  }

  /* ------------------------------------------------------------------------
     3. Reading Progress Bar Fallback + TOC Scroll-Spy + Accessible Tabs
     ------------------------------------------------------------------------ */
  function initScrollProgressFallback() {
    const bar = document.getElementById("reading-progress");
    if (!bar) return;
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    if (CSS.supports && CSS.supports("animation-timeline", "scroll()")) return;

    const update = () => {
      const scrollable = document.documentElement.scrollHeight - window.innerHeight;
      const pct = scrollable > 0 ? Math.min(1, Math.max(0, window.scrollY / scrollable)) : 0;
      bar.style.transform = `scaleX(${pct})`;
    };
    window.addEventListener("scroll", update, { passive: true });
    update();
  }

  function initTocScrollSpy() {
    const links = Array.from(document.querySelectorAll("#toc-list a"));
    if (!links.length) return;
    const sections = links
      .map((a) => document.querySelector(a.getAttribute("href")))
      .filter(Boolean);

    const setActive = (id) => {
      for (const a of links) {
        if (a.getAttribute("href") === `#${id}`) {
          a.setAttribute("aria-current", "location");
        } else {
          a.removeAttribute("aria-current");
        }
      }
    };

    const obs = new IntersectionObserver(
      (entries) => {
        const visible = entries
          .filter((e) => e.isIntersecting)
          .sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
        if (visible.length) {
          setActive(visible[0].target.id);
        }
      },
      { rootMargin: "-15% 0px -70% 0px", threshold: 0 }
    );
    sections.forEach((s) => obs.observe(s));
  }

  function initTabs() {
    document.querySelectorAll("[data-tabs]").forEach((container) => {
      const tabs = Array.from(container.querySelectorAll('[role="tab"]'));
      const panels = Array.from(container.querySelectorAll('[role="tabpanel"]'));

      function selectTab(tab, focusTab = false) {
        tabs.forEach((t, idx) => {
          const isSel = t === tab;
          t.setAttribute("aria-selected", String(isSel));
          t.tabIndex = isSel ? 0 : -1;
          const panel = panels[idx];
          if (panel) {
            if (isSel) {
              panel.hidden = false;
              panel.setAttribute("tabindex", "0");
            } else {
              panel.hidden = "until-found";
              panel.removeAttribute("tabindex");
            }
          }
        });
        if (focusTab) {
          tab.focus();
          tab.scrollIntoView({ block: "nearest", inline: "nearest" });
        }
      }

      tabs.forEach((tab, idx) => {
        tab.tabIndex = tab.getAttribute("aria-selected") === "true" ? 0 : -1;
        tab.addEventListener("click", () => selectTab(tab, false));
        tab.addEventListener("keydown", (e) => {
          let next = null;
          if (e.key === "ArrowRight") next = tabs[(idx + 1) % tabs.length];
          else if (e.key === "ArrowLeft") next = tabs[(idx - 1 + tabs.length) % tabs.length];
          else if (e.key === "Home") next = tabs[0];
          else if (e.key === "End") next = tabs[tabs.length - 1];
          if (next) {
            e.preventDefault();
            selectTab(next, true);
          }
        });

        const panel = panels[idx];
        if (panel) {
          panel.addEventListener("beforematch", () => selectTab(tab, false));
        }
      });
    });
  }

  /* ------------------------------------------------------------------------
     4. Render Timeline (§2)
     ------------------------------------------------------------------------ */
  function initTimeline() {
    const track = document.getElementById("timeline-track");
    const buttons = Array.from(document.querySelectorAll("[data-tl-filter]"));
    if (!track) return;

    function render(filter) {
      const items =
        filter === "all"
          ? TIMELINE_MILESTONES
          : TIMELINE_MILESTONES.filter((m) => m.cat === filter || (filter === "anchor" && (m.isAnchor || m.date.includes("2013"))));

      track.innerHTML = items
        .map(
          (m) => `
          <article class="tl-item ${m.isAnchor ? "anchor" : `cat-${m.cat}`}">
            <div class="tl-top">
              <span class="tl-date">${escapeHtml(m.date)}</span>
              <span class="tl-delta">${escapeHtml(m.delta)}</span>
              <span class="tl-title">${escapeHtml(m.title)}</span>
            </div>
            <p class="tl-cite">${escapeHtml(m.cite)} · <a href="${escapeAttr(m.url)}" target="_blank" rel="noopener noreferrer">Primary source</a></p>
            <p class="tl-desc">${escapeHtml(m.desc)}</p>
          </article>`
        )
        .join("");
    }

    buttons.forEach((btn) => {
      btn.addEventListener("click", () => {
        buttons.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
        render(btn.dataset.tlFilter);
      });
    });
    render("all");
  }

  /* ------------------------------------------------------------------------
     5. SVG Helper Utilities
     ------------------------------------------------------------------------ */
  function svgEl(tag, attrs = {}, text = null) {
    const el = document.createElementNS(SVG_NS, tag);
    for (const [k, v] of Object.entries(attrs)) {
      el.setAttribute(k, String(v));
    }
    if (text !== null) el.textContent = text;
    return el;
  }

  function escapeHtml(s) {
    return String(s)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;");
  }

  function escapeAttr(s) {
    return escapeHtml(s).replaceAll("'", "&#39;");
  }

  function fmtSigned(v, dec = 2) {
    return `${v >= 0 ? "+" : "−"}${Math.abs(v).toFixed(dec)}`;
  }

  /* ------------------------------------------------------------------------
     6. Figure 1: Anisotropy Mirage Bars (§4)
     ------------------------------------------------------------------------ */
  function renderAnisotropy(audit) {
    const host = document.getElementById("anisotropy-visual");
    if (!host) return;
    const cards = [
      {
        label: "Raw Single-Verse Random Pairs",
        val: audit.raw_single_verse_cos_mean,
        std: audit.raw_single_verse_cos_std,
        pct: audit.raw_single_verse_cos_mean * 100,
        color: "var(--c-input)",
        note: "Baseline used by naive prog.py null test — ignores centroid averaging.",
      },
      {
        label: "Raw 30-Verse Random Centroids",
        val: audit.raw_random_30verse_centroid_cos_mean,
        std: audit.raw_random_30verse_centroid_cos_std,
        pct: audit.raw_random_30verse_centroid_cos_mean * 100,
        color: "var(--c-danger)",
        note: "THE MIRAGE: completely random 30-verse KJV sets average to 0.9205 cosine!",
      },
      {
        label: "Centered 30-Verse Random Centroids",
        val: audit.centered_random_30verse_centroid_cos_mean,
        std: audit.centered_random_30verse_centroid_cos_std,
        pct: Math.max(2, audit.centered_random_30verse_centroid_cos_mean * 100),
        color: "var(--c-output)",
        note: "After subtracting μ_KJV (Ethayarajh, 2019): clean isotropic null ≈ 0.012.",
      },
    ];

    host.innerHTML = cards
      .map(
        (c) => `
      <div class="aniso-bar-card">
        <div class="kpi-tag">${escapeHtml(c.label)}</div>
        <div class="aniso-num" style="color:${c.color}">${c.val.toFixed(4)} <span style="font-size:0.78rem; color:var(--ink-muted); font-weight:500">± ${c.std.toFixed(4)}</span></div>
        <div class="bar-track" aria-hidden="true"><div class="bar-fill" style="width:${Math.min(100, c.pct).toFixed(1)}%; background:${c.color}"></div></div>
        <p class="kpi-desc">${escapeHtml(c.note)}</p>
      </div>`
      )
      .join("");
  }

  /* ------------------------------------------------------------------------
     7. Figure 2 & Tables 2A/2B: Coupling vs Polarity Quadrant (§4)
     ------------------------------------------------------------------------ */
  function renderAuditSection(beatitudes) {
    // Tables 2A & 2B
    const tbHard = document.getElementById("tbody-hardened");
    const tbRaw = document.getElementById("tbody-raw");

    if (tbHard) {
      tbHard.innerHTML = beatitudes
        .map((b) => {
          const c = b.centered;
          const sigMatch = c.p_matched_centroid < 0.05;
          const sigSep = c.p_sep_perm < 0.05;
          return `
            <tr class="${b.index === 1 ? "highlight-row" : ""}">
              <th scope="row">${escapeHtml(b.verse_ref)}</th>
              <td data-label="Premise → Promise">${escapeHtml(b.input_label)} → ${escapeHtml(b.output_label)}</td>
              <td data-label="Pool" class="num">${b.n_pool}</td>
              <td data-label="In (C)" class="num">${c.input_strength.toFixed(4)}</td>
              <td data-label="Out (C)" class="num">${c.output_strength.toFixed(4)}</td>
              <td data-label="Z_match" class="num ${sigMatch ? "val-sig" : ""}">${fmtSigned(c.z_matched_centroid, 2)}σ</td>
              <td data-label="p_match" class="num">${c.p_matched_centroid.toFixed(4)}</td>
              <td data-label="Δ_sep" class="num">${fmtSigned(c.disjoint_sep_margin, 4)}</td>
              <td data-label="Z_sep" class="num ${sigSep ? "val-accent" : ""}">${fmtSigned(c.z_sep_perm, 2)}σ</td>
              <td data-label="Bridge Rk" class="num ${c.bridge_rank === 1 ? "val-sig" : ""}">#${c.bridge_rank}/10</td>
            </tr>`;
        })
        .join("");
    }

    if (tbRaw) {
      tbRaw.innerHTML = beatitudes
        .map((b) => {
          const r = b.raw;
          const c = b.centered;
          return `
            <tr class="${b.index === 1 ? "highlight-row" : ""}">
              <th scope="row">${escapeHtml(b.verse_ref)}</th>
              <td data-label="Nodes" class="num">${b.n_pool}</td>
              <td data-label="Raw In" class="num">${r.input_strength.toFixed(5)}</td>
              <td data-label="Raw Out" class="num">${r.output_strength.toFixed(5)}</td>
              <td data-label="Raw Hid" class="num">${r.hidden_strength.toFixed(5)}</td>
              <td data-label="Z_naive" class="num val-warn">${fmtSigned(r.z_naive_single_verse, 2)}σ</td>
              <td data-label="Z_match,raw" class="num">${fmtSigned(r.z_matched_centroid, 2)}σ</td>
              <td data-label="Z_match,cen" class="num ${c.p_matched_centroid < 0.05 ? "val-sig" : ""}">${fmtSigned(c.z_matched_centroid, 2)}σ</td>
            </tr>`;
        })
        .join("");
    }

    // Quadrant SVG Chart
    const host = document.getElementById("chart-quadrant");
    if (!host) return;
    const W = 780, H = 400;
    const pad = { t: 28, r: 30, b: 54, l: 64 };
    const iw = W - pad.l - pad.r;
    const ih = H - pad.t - pad.b;

    const xMin = -2.0, xMax = 5.6;
    const yMin = -1.5, yMax = 10.0;
    const sx = (v) => pad.l + ((v - xMin) / (xMax - xMin)) * iw;
    const sy = (v) => pad.t + ih - ((v - yMin) / (yMax - yMin)) * ih;

    const svg = svgEl("svg", {
      viewBox: `0 0 ${W} ${H}`,
      class: "chart-svg",
      role: "img",
      "aria-label": "Scatter plot of Beatitudes semantic coupling Z-score versus branch polarity separation Z-score",
    });
    svg.appendChild(svgEl("title", {}, "Semantic Coupling vs. Branch Polarity across Matthew 5:3–12"));

    // Subtle quadrant highlight regions
    svg.appendChild(svgEl("rect", {
      x: sx(1.96), y: pad.t, width: sx(xMax) - sx(1.96), height: sy(1.96) - pad.t,
      fill: "var(--c-output)", opacity: "0.08",
    }));
    svg.appendChild(svgEl("rect", {
      x: pad.l, y: pad.t, width: sx(1.96) - pad.l, height: sy(1.96) - pad.t,
      fill: "var(--c-input)", opacity: "0.07",
    }));
    svg.appendChild(svgEl("rect", {
      x: sx(1.96), y: sy(1.96), width: sx(xMax) - sx(1.96), height: sy(yMin) - sy(1.96),
      fill: "var(--c-hidden)", opacity: "0.08",
    }));

    // Grid lines
    for (let x = -1; x <= 5; x += 1) {
      svg.appendChild(svgEl("line", {
        x1: sx(x), y1: pad.t, x2: sx(x), y2: pad.t + ih,
        stroke: "var(--border)", "stroke-width": x === 0 ? 1.4 : 0.8,
      }));
      svg.appendChild(svgEl("text", {
        x: sx(x), y: pad.t + ih + 18, "text-anchor": "middle",
        fill: "var(--ink-muted)", "font-size": 11, "font-family": "var(--font-mono)",
      }, `${x >= 0 ? "+" : ""}${x}σ`));
    }
    for (let y = 0; y <= 9; y += 3) {
      svg.appendChild(svgEl("line", {
        x1: pad.l, y1: sy(y), x2: pad.l + iw, y2: sy(y),
        stroke: "var(--border)", "stroke-width": y === 0 ? 1.4 : 0.8,
      }));
      svg.appendChild(svgEl("text", {
        x: pad.l - 10, y: sy(y) + 4, "text-anchor": "end",
        fill: "var(--ink-muted)", "font-size": 11, "font-family": "var(--font-mono)",
      }, `${y >= 0 ? "+" : ""}${y}σ`));
    }

    // p < 0.05 significance dashed thresholds (Z = 1.96)
    svg.appendChild(svgEl("line", {
      x1: sx(1.96), y1: pad.t, x2: sx(1.96), y2: pad.t + ih,
      stroke: "var(--c-output)", "stroke-dasharray": "5 4", "stroke-width": 1.3,
    }));
    svg.appendChild(svgEl("line", {
      x1: pad.l, y1: sy(1.96), x2: pad.l + iw, y2: sy(1.96),
      stroke: "var(--c-input)", "stroke-dasharray": "5 4", "stroke-width": 1.3,
    }));

    // Quadrant labels
    svg.appendChild(svgEl("text", {
      x: pad.l + 10, y: pad.t + 18, fill: "var(--c-input)", "font-size": 11, "font-weight": 700,
    }, "PARADOXICAL POLARITY (OT vs. NT Clusters)"));
    svg.appendChild(svgEl("text", {
      x: pad.l + iw - 10, y: pad.t + 18, "text-anchor": "end", fill: "var(--c-output)", "font-size": 11, "font-weight": 700,
    }, "COUPLED + SEPARABLE (p < 0.05 Both)"));
    svg.appendChild(svgEl("text", {
      x: pad.l + iw - 10, y: pad.t + ih - 10, "text-anchor": "end", fill: "var(--c-hidden)", "font-size": 11, "font-weight": 700,
    }, "SYMMETRIC CONVERGENCE (High I/O Overlap)"));

    // Axis titles
    svg.appendChild(svgEl("text", {
      x: pad.l + iw / 2, y: H - 10, "text-anchor": "middle",
      fill: "var(--ink-secondary)", "font-size": 12, "font-weight": 600,
    }, "Semantic Coupling: Z_match (Matched-Size TSK Centroid Null, Centered)"));
    const yLbl = svgEl("text", {
      x: 18, y: pad.t + ih / 2, "text-anchor": "middle",
      fill: "var(--ink-secondary)", "font-size": 12, "font-weight": 600,
      transform: `rotate(-90 18 ${pad.t + ih / 2})`,
    }, "Branch Polarity: Z_sep (FCM Label Permutation)");
    svg.appendChild(yLbl);

    // Plot 10 Beatitude points with crisp non-overlapping label offsets
    const labelOffsets = {
      1: [12, 4],
      2: [11, 4],
      3: [11, 4],
      4: [11, 4],
      5: [-12, -12],
      6: [11, 4],
      7: [11, -6],
      8: [11, 14],
      9: [-10, -11],
      10: [12, 4],
    };

    beatitudes.forEach((b) => {
      const cx = sx(b.centered.z_matched_centroid);
      const cy = sy(b.centered.z_sep_perm);
      const isTopBridge = b.centered.bridge_rank <= 4;
      const col = b.index === 1 ? "var(--accent)" : isTopBridge ? "var(--c-output)" : "var(--c-input)";

      const g = svgEl("g");
      g.appendChild(svgEl("circle", {
        cx, cy, r: b.index === 1 ? 8.5 : 6.5,
        fill: col, stroke: "var(--bg-surface)", "stroke-width": 2,
      }));
      g.appendChild(svgEl("title", {},
        `${b.verse_ref} (${b.input_label} → ${b.output_label}): Z_match=${fmtSigned(b.centered.z_matched_centroid)}σ (p=${b.centered.p_matched_centroid}), Z_sep=${fmtSigned(b.centered.z_sep_perm)}σ, Bridge Rank #${b.centered.bridge_rank}`
      ));

      const [dx, dy] = labelOffsets[b.index] || [10, 4];
      const anchor = dx < 0 ? "end" : "start";
      g.appendChild(svgEl("text", {
        x: cx + dx, y: cy + dy, "text-anchor": anchor,
        fill: "var(--ink-primary)", "font-size": b.index === 1 ? 12 : 11,
        "font-weight": b.index === 1 ? 700 : 600, "font-family": "var(--font-mono)",
      }, `${b.verse_ref}${b.centered.bridge_rank === 1 ? " ★" : ""}`));
      svg.appendChild(g);
    });

    host.innerHTML = "";
    host.appendChild(svg);
  }

  /* ------------------------------------------------------------------------
     8. Figure 3: Interactive Matthew 5:3 Contextual Branching Explorer (§5)
     ------------------------------------------------------------------------ */
  function initCase1Explorer(interactive) {
    const canvasHost = document.getElementById("case1-explorer-svg");
    if (!canvasHost || !interactive) return;

    const nodes = interactive.nodes;
    const edges = interactive.edges;
    const centroids = interactive.centroids;
    const nodeById = new Map(nodes.map((n) => [n.id, n]));

    let mode = "pca";
    let filter = "all";
    let selectedId = "Matt.5.3";

    const modeBtns = Array.from(document.querySelectorAll("[data-exp-mode]"));
    const filterBtns = Array.from(document.querySelectorAll("[data-exp-filter]"));

    function nodeColor(n) {
      if (n.role === "root" || n.role === "bridge_overlap" || n.role === "branch_root") {
        return "var(--c-hidden)";
      }
      if (n.role === "seed_input" || n.role === "branch_input") {
        return "var(--c-input)";
      }
      return "var(--c-output)";
    }

    function matchesFilter(n) {
      if (filter === "all") return true;
      if (filter === "seeds") return n.role === "root" || n.role === "seed_input" || n.role === "seed_output";
      if (filter === "ot") return n.testament === "OT" || n.role === "root";
      if (filter === "nt") return n.testament === "NT";
      if (filter === "ambiguous") return n.w[1] > 0.30 || n.role === "root";
      return true;
    }

    function updateInspector(id) {
      const n = nodeById.get(id) || nodes[0];
      selectedId = n.id;

      document.getElementById("insp-ref").textContent = `${n.id} (${n.book})`;
      const roleLabels = {
        root: ["Root Beatitude", "hidden"],
        seed_input: ["2013 Input Seed", "input"],
        branch_input: ["1-Hop TSK Input", "input"],
        seed_output: ["2013 Output Seed", "output"],
        branch_output: ["1-Hop TSK Output", "output"],
        bridge_overlap: ["I/O Bridge Overlap", "hidden"],
        branch_root: ["Matt.5.3 Direct TSK", "hidden"],
      };
      const [rTxt, rCls] = roleLabels[n.role] || [n.role, ""];
      document.getElementById("insp-badges").innerHTML = `
        <span class="chip ${rCls}">${escapeHtml(rTxt)}</span>
        <span class="chip">${n.testament === "OT" ? "Old Testament" : "New Testament"}</span>
        <span class="chip">Dominant: ${escapeHtml(n.dominant_cluster)}</span>`;
      document.getElementById("insp-text").textContent = n.text;

      const bars = [
        { lbl: "Input", val: n.w[0], col: "var(--c-input)" },
        { lbl: "Hidden", val: n.w[1], col: "var(--c-hidden)" },
        { lbl: "Output", val: n.w[2], col: "var(--c-output)" },
      ];
      document.getElementById("insp-bars").innerHTML = bars
        .map(
          (b) => `
          <div class="mbar-row">
            <span class="mbar-label">${b.lbl}</span>
            <div class="bar-track" style="margin:0"><div class="bar-fill" style="width:${(b.val * 100).toFixed(1)}%; background:${b.col}"></div></div>
            <span class="mbar-val">${b.val.toFixed(3)}</span>
          </div>`
        )
        .join("");

      const degOut = edges.filter((e) => e.source === n.id).length;
      const degIn = edges.filter((e) => e.target === n.id).length;
      document.getElementById("insp-meta").textContent =
        `Local subgraph connectivity: ${degOut} outgoing / ${degIn} incoming TSK edges · 2D PCA coords (${n.x.toFixed(2)}, ${n.y.toFixed(2)}).`;

      // Highlight selected circle
      canvasHost.querySelectorAll("[data-node-id]").forEach((el) => {
        const isSel = el.getAttribute("data-node-id") === selectedId;
        el.setAttribute("stroke", isSel ? "var(--ink-primary)" : "var(--bg-surface)");
        el.setAttribute("stroke-width", isSel ? "2.8" : "1.2");
      });
    }

    function renderExplorer() {
      const W = 620, H = 450;
      const svg = svgEl("svg", {
        viewBox: `0 0 ${W} ${H}`,
        class: "chart-svg",
        role: "img",
        "aria-label": `Interactive Matthew 5:3 contextual branching explorer in ${mode === "pca" ? "2D semantic PCA projection" : "2013 branching tree"} mode`,
      });
      svg.appendChild(svgEl("title", {}, "Matthew 5:3 Contextual Branching Graph & Fuzzy Clusters"));

      const activeNodes = nodes.filter(matchesFilter);
      const activeSet = new Set(activeNodes.map((n) => n.id));
      const pos = new Map();

      if (mode === "pca") {
        const allX = [...nodes.map((n) => n.x), ...centroids.map((c) => c.x)];
        const allY = [...nodes.map((n) => n.y), ...centroids.map((c) => c.y)];
        const minX = Math.min(...allX) - 0.08, maxX = Math.max(...allX) + 0.08;
        const minY = Math.min(...allY) - 0.08, maxY = Math.max(...allY) + 0.08;
        const pad = 42;
        const sx = (x) => pad + ((x - minX) / (maxX - minX)) * (W - 2 * pad);
        const sy = (y) => H - pad - ((y - minY) / (maxY - minY)) * (H - 2 * pad);

        // Origin crosshair
        svg.appendChild(svgEl("line", { x1: sx(0), y1: pad, x2: sx(0), y2: H - pad, stroke: "var(--border)", "stroke-dasharray": "4 4" }));
        svg.appendChild(svgEl("line", { x1: pad, y1: sy(0), x2: W - pad, y2: sy(0), stroke: "var(--border)", "stroke-dasharray": "4 4" }));

        nodes.forEach((n) => pos.set(n.id, { x: sx(n.x), y: sy(n.y) }));

        // Draw TSK edges between active nodes (top weighted first)
        const edgeGroup = svgEl("g", { opacity: "0.35" });
        edges
          .filter((e) => activeSet.has(e.source) && activeSet.has(e.target))
          .slice(0, 260)
          .forEach((e) => {
            const a = pos.get(e.source), b = pos.get(e.target);
            if (!a || !b) return;
            edgeGroup.appendChild(svgEl("line", {
              x1: a.x, y1: a.y, x2: b.x, y2: b.y,
              stroke: "var(--border-strong)",
              "stroke-width": Math.min(2.2, 0.5 + Math.log10(e.weight + 1) * 0.6),
            }));
          });
        svg.appendChild(edgeGroup);

        // Draw nodes
        activeNodes.forEach((n) => {
          const p = pos.get(n.id);
          const isSeed = n.role === "root" || n.role === "seed_input" || n.role === "seed_output";
          const r = n.role === "root" ? 9 : isSeed ? 6.2 : 4.4;
          const circ = svgEl("circle", {
            cx: p.x, cy: p.y, r,
            fill: nodeColor(n),
            stroke: n.id === selectedId ? "var(--ink-primary)" : "var(--bg-surface)",
            "stroke-width": n.id === selectedId ? 2.8 : 1.2,
            class: "explorer-node",
            tabindex: "0",
            role: "button",
            "data-node-id": n.id,
            "aria-label": `${n.id} (${n.book}, ${n.testament}): Input ${(n.w[0] * 100).toFixed(0)}%, Hidden ${(n.w[1] * 100).toFixed(0)}%, Output ${(n.w[2] * 100).toFixed(0)}%`,
          });
          circ.appendChild(svgEl("title", {}, `${n.id} — click to inspect KJV verse & FCM weights`));
          circ.addEventListener("click", () => updateInspector(n.id));
          circ.addEventListener("keydown", (ev) => {
            if (ev.key === "Enter" || ev.key === " ") {
              ev.preventDefault();
              updateInspector(n.id);
            }
          });
          svg.appendChild(circ);
        });

        // Draw converged centroids + static hidden anchor
        centroids.forEach((c) => {
          const cx = sx(c.x), cy = sy(c.y);
          const col =
            c.cluster === "Input" ? "var(--c-input)" :
            c.cluster === "Output" ? "var(--c-output)" :
            c.cluster === "Hidden" ? "var(--c-hidden)" : "var(--ink-primary)";
          const sz = 7.5;
          svg.appendChild(svgEl("polygon", {
            points: `${cx},${cy - sz} ${cx + sz},${cy} ${cx},${cy + sz} ${cx - sz},${cy}`,
            fill: col, stroke: "var(--bg-page)", "stroke-width": 2,
          }));
          svg.appendChild(svgEl("text", {
            x: cx + 10, y: cy + 4, fill: "var(--ink-primary)",
            "font-size": 10.5, "font-weight": 700, "font-family": "var(--font-mono)",
          }, c.label.split(" ")[0] === "Static" ? "Anchor H1" : c.label.replace(" Centroid ", " ")));
        });

        // Axis variance caption inside SVG
        const ev = interactive.explained_variance_2d;
        svg.appendChild(svgEl("text", {
          x: W - 12, y: H - 10, "text-anchor": "end",
          fill: "var(--ink-muted)", "font-size": 10, "font-family": "var(--font-mono)",
        }, `PC1 (${(ev[0] * 100).toFixed(1)}%) × PC2 (${(ev[1] * 100).toFixed(1)}%) · 384-d Centered Sphere`));
      } else {
        // 2013 Contextual Branching Tree Mode (Left = Input OT, Center = Root/Bridge, Right = Output NT)
        const rootX = W / 2, rootY = 44;
        const leftNodes = activeNodes.filter((n) => n.role === "seed_input" || n.role === "branch_input");
        const midNodes = activeNodes.filter((n) => n.role === "bridge_overlap" || n.role === "branch_root");
        const rightNodes = activeNodes.filter((n) => n.role === "seed_output" || n.role === "branch_output");

        pos.set("Matt.5.3", { x: rootX, y: rootY });

        // Column headers
        svg.appendChild(svgEl("text", { x: 115, y: 24, "text-anchor": "middle", fill: "var(--c-input)", "font-size": 11, "font-weight": 700 }, `INPUT BRANCH (${leftNodes.length})`));
        svg.appendChild(svgEl("text", { x: W / 2, y: 24, "text-anchor": "middle", fill: "var(--c-hidden)", "font-size": 11, "font-weight": 700 }, "ROOT & BRIDGE"));
        svg.appendChild(svgEl("text", { x: W - 115, y: 24, "text-anchor": "middle", fill: "var(--c-output)", "font-size": 11, "font-weight": 700 }, `OUTPUT BRANCH (${rightNodes.length})`));

        function layoutColumn(list, xCenter, spreadX) {
          const seeds = list.filter((n) => n.role.startsWith("seed_"));
          const branches = list.filter((n) => !n.role.startsWith("seed_"));
          seeds.forEach((n, i) => {
            const y = 92 + (i / Math.max(1, seeds.length - 1)) * (H - 130);
            pos.set(n.id, { x: xCenter, y: seeds.length === 1 ? 180 : y });
          });
          branches.forEach((n, i) => {
            const cols = 3;
            const col = i % cols;
            const row = Math.floor(i / cols);
            const rows = Math.max(1, Math.ceil(branches.length / cols));
            const x = xCenter + spreadX * (0.45 + col * 0.28);
            const y = 84 + (row / Math.max(1, rows - 1)) * (H - 116);
            pos.set(n.id, { x, y: rows === 1 ? 190 : y });
          });
        }

        layoutColumn(leftNodes, 155, -130);
        layoutColumn(rightNodes, W - 155, 130);
        midNodes.forEach((n, i) => {
          const y = 115 + (i / Math.max(1, midNodes.length - 1)) * (H - 165);
          pos.set(n.id, { x: rootX + (i % 2 === 0 ? -24 : 24), y: midNodes.length === 1 ? 200 : y });
        });

        // Draw curved tree connectors from Matt.5.3 -> seeds & TSK edges
        const eG = svgEl("g", { opacity: "0.32" });
        activeNodes.forEach((n) => {
          if (n.role === "seed_input" || n.role === "seed_output" || n.role === "branch_root") {
            const p = pos.get(n.id);
            if (!p) return;
            eG.appendChild(svgEl("path", {
              d: `M ${rootX} ${rootY} C ${rootX} ${(rootY + p.y) / 2}, ${p.x} ${(rootY + p.y) / 2}, ${p.x} ${p.y}`,
              fill: "none", stroke: nodeColor(n), "stroke-width": 1.1,
            }));
          }
        });
        edges
          .filter((e) => activeSet.has(e.source) && activeSet.has(e.target))
          .slice(0, 140)
          .forEach((e) => {
            const a = pos.get(e.source), b = pos.get(e.target);
            if (!a || !b) return;
            eG.appendChild(svgEl("line", {
              x1: a.x, y1: a.y, x2: b.x, y2: b.y,
              stroke: "var(--border-strong)", "stroke-width": 0.7,
            }));
          });
        svg.appendChild(eG);

        // Draw nodes
        activeNodes.forEach((n) => {
          const p = pos.get(n.id);
          if (!p) return;
          const isSeed = n.role === "root" || n.role.startsWith("seed_");
          const r = n.role === "root" ? 10 : isSeed ? 6 : 4;
          const circ = svgEl("circle", {
            cx: p.x, cy: p.y, r,
            fill: nodeColor(n),
            stroke: n.id === selectedId ? "var(--ink-primary)" : "var(--bg-surface)",
            "stroke-width": n.id === selectedId ? 2.8 : 1.2,
            class: "explorer-node",
            tabindex: "0",
            role: "button",
            "data-node-id": n.id,
            "aria-label": `${n.id} (${n.book}): ${n.dominant_cluster} dominant`,
          });
          circ.appendChild(svgEl("title", {}, `${n.id} (${n.book})`));
          circ.addEventListener("click", () => updateInspector(n.id));
          circ.addEventListener("keydown", (ev) => {
            if (ev.key === "Enter" || ev.key === " ") {
              ev.preventDefault();
              updateInspector(n.id);
            }
          });
          svg.appendChild(circ);

          if (n.role === "root" || (filter === "seeds" && isSeed)) {
            svg.appendChild(svgEl("text", {
              x: p.x + (n.role === "seed_input" ? -10 : 10),
              y: p.y + 3.5,
              "text-anchor": n.role === "seed_input" ? "end" : "start",
              fill: "var(--ink-primary)", "font-size": n.role === "root" ? 11.5 : 9.5,
              "font-weight": n.role === "root" ? 700 : 600, "font-family": "var(--font-mono)",
            }, n.id));
          }
        });
      }

      canvasHost.innerHTML = "";
      canvasHost.appendChild(svg);
    }

    modeBtns.forEach((b) => {
      b.addEventListener("click", () => {
        mode = b.dataset.expMode;
        modeBtns.forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
        renderExplorer();
      });
    });

    filterBtns.forEach((b) => {
      b.addEventListener("click", () => {
        filter = b.dataset.expFilter;
        filterBtns.forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
        renderExplorer();
      });
    });

    renderExplorer();
    updateInspector(selectedId);
  }

  /* ------------------------------------------------------------------------
     9. Figure 4: Exact Convergence Trajectory (§5)
     ------------------------------------------------------------------------ */
  function renderConvergenceChart(trace, paper2013) {
    const host = document.getElementById("chart-convergence");
    if (!host || !trace.length) return;

    const W = 780, H = 310;
    const pad = { t: 28, r: 155, b: 46, l: 58 };
    const iw = W - pad.l - pad.r;
    const ih = H - pad.t - pad.b;

    const maxIter = Math.max(92, trace[trace.length - 1].iter);
    const sx = (it) => pad.l + ((it - 1) / (maxIter - 1)) * iw;
    const sy = (v) => pad.t + ih - (v / 1.0) * ih;

    const svg = svgEl("svg", {
      viewBox: `0 0 ${W} ${H}`,
      class: "chart-svg",
      role: "img",
      "aria-label": "Line chart showing 72-iteration exact FCM convergence for Matthew 5:3 compared with 2013 paper snapshots",
    });
    svg.appendChild(svgEl("title", {}, "Matthew 5:3 FCM Convergence Trajectory"));

    for (let y = 0; y <= 1.0; y += 0.2) {
      svg.appendChild(svgEl("line", { x1: pad.l, y1: sy(y), x2: pad.l + iw, y2: sy(y), stroke: "var(--border)", "stroke-width": 0.9 }));
      svg.appendChild(svgEl("text", { x: pad.l - 10, y: sy(y) + 4, "text-anchor": "end", fill: "var(--ink-muted)", "font-size": 11, "font-family": "var(--font-mono)" }, y.toFixed(1)));
    }
    [1, 12, 30, 47, 72, 89].forEach((it) => {
      const is2013 = it === 12 || it === 47 || it === 89;
      svg.appendChild(svgEl("line", {
        x1: sx(it), y1: pad.t, x2: sx(it), y2: pad.t + ih,
        stroke: is2013 ? "var(--accent-border)" : "var(--border)",
        "stroke-dasharray": is2013 ? "4 4" : "none",
        "stroke-width": is2013 ? 1.1 : 0.7,
        opacity: is2013 ? "0.7" : "0.6",
      }));
      svg.appendChild(svgEl("text", {
        x: sx(it), y: pad.t + ih + 18, "text-anchor": "middle",
        fill: is2013 ? "var(--accent)" : "var(--ink-muted)", "font-size": 10.5, "font-family": "var(--font-mono)",
      }, `t=${it}`));
    });

    function linePath(pts) {
      return pts.map((p, i) => `${i === 0 ? "M" : "L"} ${sx(p.x).toFixed(1)} ${sy(p.y).toFixed(1)}`).join(" ");
    }

    // 2026 continuous curves
    const series = [
      { pts: trace.map((r) => ({ x: r.iter, y: r.output_score })), col: "var(--c-output)", label: "2026 Output (C)" },
      { pts: trace.map((r) => ({ x: r.iter, y: r.input_score })), col: "var(--c-input)", label: "2026 Input (C)" },
      { pts: trace.map((r) => ({ x: r.iter, y: r.branch_margin })), col: "var(--c-hidden)", label: "2026 Margin Δ_sep" },
    ];
    series.forEach((s) => {
      svg.appendChild(svgEl("path", { d: linePath(s.pts), fill: "none", stroke: s.col, "stroke-width": 2.4 }));
    });

    // 2013 Paper 3-point dashed lines (iter 12, 47, 89)
    const p13 = paper2013.iterations;
    const oldSeries = [
      { key: "output", col: "var(--c-output)" },
      { key: "input", col: "var(--c-input)" },
      { key: "hidden", col: "var(--c-hidden)" },
    ];
    oldSeries.forEach((os) => {
      const pts = p13.map((r) => ({ x: r.iter, y: r[os.key] }));
      svg.appendChild(svgEl("path", {
        d: linePath(pts), fill: "none", stroke: os.col,
        "stroke-width": 1.6, "stroke-dasharray": "5 3", opacity: "0.75",
      }));
      pts.forEach((p) => {
        svg.appendChild(svgEl("circle", { cx: sx(p.x), cy: sy(p.y), r: 4, fill: "var(--bg-surface)", stroke: os.col, "stroke-width": 2 }));
      });
    });

    // Inline annotations
    svg.appendChild(svgEl("text", { x: sx(89) - 4, y: sy(0.8699) - 9, "text-anchor": "end", fill: "var(--c-output)", "font-size": 10.5, "font-family": "var(--font-mono)" }, "2013 Output (0.868)"));
    svg.appendChild(svgEl("text", { x: sx(89) - 4, y: sy(0.7446) - 9, "text-anchor": "end", fill: "var(--c-input)", "font-size": 10.5, "font-family": "var(--font-mono)" }, "2013 Input (0.735)"));
    svg.appendChild(svgEl("text", { x: sx(72) + 6, y: sy(0.649) + 3, fill: "var(--c-output)", "font-size": 10.5, "font-weight": 700, "font-family": "var(--font-mono)" }, "2026 Out 0.649 / In 0.647"));
    svg.appendChild(svgEl("text", { x: sx(72) + 6, y: sy(0.2959) + 4, fill: "var(--c-hidden)", "font-size": 10.5, "font-weight": 700, "font-family": "var(--font-mono)" }, "Δ_sep +0.296 (t=72)"));

    svg.appendChild(svgEl("text", {
      x: pad.l + iw / 2, y: H - 6, "text-anchor": "middle",
      fill: "var(--ink-secondary)", "font-size": 11.5, "font-weight": 600,
    }, "FCM Iteration (Solid = 2026 Exact Convergence to 10⁻⁶ · Dashed = 2013 Snapshots at t = 12, 47, 89)"));

    host.innerHTML = "";
    host.appendChild(svg);
  }

  /* ------------------------------------------------------------------------
     10. Table 3: Case 1 Seeding Sensitivity Audit (§5)
     ------------------------------------------------------------------------ */
  function renderSeedingTable(rows) {
    const tb = document.getElementById("tbody-seeding");
    if (!tb) return;
    const prettyNames = {
      exact_2013_pdf: "Exact 2013 PDF Seeds (p. 614)",
      prog_py_repaired: "2026 Prototype Repaired Seeds",
      unified_4plus4: "Unified 4+4 Budget (Matches Cases 2–10)",
      zero_seed_pure_tsk: "Zero-Seed Pure TSK (OT vs. NT Only)",
    };

    tb.innerHTML = rows
      .map(
        (r) => `
        <tr class="${r.protocol === "zero_seed_pure_tsk" ? "highlight-row" : ""}">
          <th scope="row">${escapeHtml(prettyNames[r.protocol] || r.protocol)}</th>
          <td data-label="Seeds" class="num">${r.n_in_seeds} / ${r.n_out_seeds}</td>
          <td data-label="Pool" class="num">${r.n_pool}</td>
          <td data-label="Raw In/Out" class="num ${r.raw_input === 0.5 ? "val-warn" : ""}">${r.raw_input.toFixed(4)} / ${r.raw_output.toFixed(4)}</td>
          <td data-label="Cen In/Out" class="num">${r.centered_input.toFixed(4)} / ${r.centered_output.toFixed(4)}</td>
          <td data-label="Δ_sep (Cen)" class="num val-sig">${fmtSigned(r.centered_margin, 4)}</td>
          <td data-label="Bridge B_1" class="num val-accent">${fmtSigned(r.centered_bridge_sim, 4)}</td>
          <td data-label="Out > In?">${r.output_gt_input_centered ? '<span class="chip output">Yes (Centered)</span>' : '<span class="chip danger">No</span>'}</td>
        </tr>`
      )
      .join("");
  }

  /* ------------------------------------------------------------------------
     11. Figures 5 & 6: Geodesic Bridge & Triadic Ablation (§6)
     ------------------------------------------------------------------------ */
  function renderAblationCharts(beatitudes, ablation) {
    // Figure 5: Geodesic Bridge (True Hidden vs Other-9 Mean)
    const bridgeHost = document.getElementById("chart-bridge");
    if (bridgeHost) {
      const W = 780, H = 340;
      const pad = { t: 28, r: 24, b: 64, l: 58 };
      const iw = W - pad.l - pad.r;
      const ih = H - pad.t - pad.b;

      const yMin = -0.14, yMax = 0.34;
      const sy = (v) => pad.t + ih - ((v - yMin) / (yMax - yMin)) * ih;
      const zeroY = sy(0);
      const groupW = iw / beatitudes.length;

      const svg = svgEl("svg", {
        viewBox: `0 0 ${W} ${H}`,
        class: "chart-svg",
        role: "img",
        "aria-label": "Grouped bar chart comparing true Hidden Layer geodesic bridge cosine alignment against the mean of the other 9 Beatitudes",
      });
      svg.appendChild(svgEl("title", {}, "Geodesic Midpoint Bridge Validation across Matthew 5:3–12"));

      [-0.1, 0, 0.1, 0.2, 0.3].forEach((y) => {
        svg.appendChild(svgEl("line", {
          x1: pad.l, y1: sy(y), x2: pad.l + iw, y2: sy(y),
          stroke: y === 0 ? "var(--ink-muted)" : "var(--border)",
          "stroke-width": y === 0 ? 1.5 : 0.8,
        }));
        svg.appendChild(svgEl("text", {
          x: pad.l - 10, y: sy(y) + 4, "text-anchor": "end",
          fill: "var(--ink-muted)", "font-size": 11, "font-family": "var(--font-mono)",
        }, y.toFixed(1)));
      });

      beatitudes.forEach((b, i) => {
        const gx = pad.l + i * groupW + groupW / 2;
        const bw = Math.min(20, groupW * 0.32);

        const tv = b.centered.true_bridge_sim;
        const ov = b.centered.other_bridge_mean;

        // True hidden bar
        const ty = tv >= 0 ? sy(tv) : zeroY;
        const th = Math.abs(sy(tv) - zeroY);
        const tCol = tv > ov ? "var(--c-hidden)" : "var(--c-danger)";
        svg.appendChild(svgEl("rect", {
          x: gx - bw - 1.5, y: ty, width: bw, height: Math.max(2, th), rx: 3, fill: tCol,
        }));

        // Other-9 negative control bar
        const oy = ov >= 0 ? sy(ov) : zeroY;
        const oh = Math.abs(sy(ov) - zeroY);
        svg.appendChild(svgEl("rect", {
          x: gx + 1.5, y: oy, width: bw, height: Math.max(2, oh), rx: 3, fill: "var(--border-strong)",
        }));

        if (b.centered.bridge_rank === 1) {
          svg.appendChild(svgEl("text", {
            x: gx - bw / 2 - 1.5, y: ty - 6, "text-anchor": "middle",
            fill: "var(--accent)", "font-size": 10.5, "font-weight": 700, "font-family": "var(--font-mono)",
          }, "#1"));
        }

        svg.appendChild(svgEl("text", {
          x: gx, y: pad.t + ih + 18, "text-anchor": "middle",
          fill: "var(--ink-primary)", "font-size": 10.5, "font-weight": 600, "font-family": "var(--font-mono)",
        }, b.verse_ref.replace("Matt.5.", "5:")));
      });

      // Legend
      svg.appendChild(svgEl("rect", { x: pad.l + 8, y: 8, width: 11, height: 11, rx: 2, fill: "var(--c-hidden)" }));
      svg.appendChild(svgEl("text", { x: pad.l + 24, y: 17, fill: "var(--ink-secondary)", "font-size": 11 }, "True Hidden Bridge (Wins 8/10, p = 0.0278)"));
      svg.appendChild(svgEl("rect", { x: pad.l + 275, y: 8, width: 11, height: 11, rx: 2, fill: "var(--border-strong)" }));
      svg.appendChild(svgEl("text", { x: pad.l + 291, y: 17, fill: "var(--ink-secondary)", "font-size": 11 }, "Other-9 Beatitudes Negative Control"));

      svg.appendChild(svgEl("text", {
        x: pad.l + iw / 2, y: H - 10, "text-anchor": "middle",
        fill: "var(--ink-secondary)", "font-size": 11.5, "font-weight": 600,
      }, "Matthew 5:3–12 Verse · Cosine Similarity ⟨h_i, m_IO⟩ to Empirical Input–Output Geodesic Midpoint"));

      bridgeHost.innerHTML = "";
      bridgeHost.appendChild(svg);
    }

    // Figure 6: c=2 vs c=3 True vs c=3 Shuffled Validity Indices
    const abHost = document.getElementById("chart-ablation");
    if (abHost) {
      const metrics = [
        { key: "v_pc_norm", label: "Normalized V_PC* (↑ crisper)", max: 0.40 },
        { key: "v_pe_norm", label: "Normalized V_PE* (↓ crisper)", max: 1.00 },
        { key: "v_xb", label: "Xie–Beni V_XB (↓ tighter)", max: 2.30 },
        { key: "silhouette", label: "Cosine Silhouette (↑ better)", max: 0.14 },
      ];
      const configs = [
        { k: "c2_mean", name: "c=2 Dyadic (Winner)", col: "var(--c-output)" },
        { k: "c3_true_mean", name: "c=3 True Hidden", col: "var(--c-input)" },
        { k: "c3_shuffled_mean", name: "c=3 Shuffled Control", col: "var(--c-hidden)" },
      ];

      const W = 780, H = 290;
      const svg = svgEl("svg", {
        viewBox: `0 0 ${W} ${H}`,
        class: "chart-svg",
        role: "img",
        "aria-label": "Four-panel bar chart comparing fuzzy cluster validity for c=2 dyadic, c=3 true hidden, and c=3 shuffled hidden",
      });
      svg.appendChild(svgEl("title", {}, "Triadic Ablation Spatial Validity Indices"));

      // Top legend
      configs.forEach((cfg, idx) => {
        const lx = 26 + idx * 215;
        svg.appendChild(svgEl("rect", { x: lx, y: 10, width: 12, height: 12, rx: 3, fill: cfg.col }));
        svg.appendChild(svgEl("text", { x: lx + 18, y: 20, fill: "var(--ink-secondary)", "font-size": 11.5, "font-weight": 600 }, cfg.name));
      });

      const panelW = (W - 40) / 4;
      metrics.forEach((m, mi) => {
        const px = 20 + mi * panelW;
        const baseY = H - 48;
        const maxH = 165;

        svg.appendChild(svgEl("line", { x1: px + 14, y1: baseY, x2: px + panelW - 14, y2: baseY, stroke: "var(--border-strong)" }));

        configs.forEach((cfg, ci) => {
          const val = ablation[cfg.k][m.key];
          const bh = (val / m.max) * maxH;
          const bx = px + 26 + ci * 44;
          const by = baseY - bh;
          svg.appendChild(svgEl("rect", { x: bx, y: by, width: 32, height: Math.max(3, bh), rx: 4, fill: cfg.col }));
          svg.appendChild(svgEl("text", {
            x: bx + 16, y: by - 6, "text-anchor": "middle",
            fill: "var(--ink-primary)", "font-size": 10, "font-family": "var(--font-mono)", "font-weight": 600,
          }, val.toFixed(3)));
        });

        svg.appendChild(svgEl("text", {
          x: px + panelW / 2, y: baseY + 22, "text-anchor": "middle",
          fill: "var(--ink-primary)", "font-size": 11, "font-weight": 700,
        }, m.label.split(" (")[0]));
        svg.appendChild(svgEl("text", {
          x: px + panelW / 2, y: baseY + 37, "text-anchor": "middle",
          fill: "var(--ink-muted)", "font-size": 10,
        }, `(${m.label.split(" (")[1]}`));
      });

      abHost.innerHTML = "";
      abHost.appendChild(svg);
    }
  }

  /* ------------------------------------------------------------------------
     12. Figures 7A/7B & Table 4: Multi-Hop Decay (§7)
     ------------------------------------------------------------------------ */
  function renderMultihop(multihop) {
    function drawChart(hostId, rows, titleText) {
      const host = document.getElementById(hostId);
      if (!host) return;
      const W = 820, H = 330;
      const pad = { t: 38, r: 192, b: 50, l: 58 };
      const iw = W - pad.l - pad.r;
      const ih = H - pad.t - pad.b;

      const sx = (k) => pad.l + (k / 3) * iw;
      const sy = (v) => pad.t + ih - (v / 0.90) * ih;

      const svg = svgEl("svg", {
        viewBox: `0 0 ${W} ${H}`,
        class: "chart-svg",
        role: "img",
        "aria-label": titleText,
      });
      svg.appendChild(svgEl("title", {}, titleText));

      // Highlight Goldilocks k=1 vertical band
      svg.appendChild(svgEl("rect", {
        x: sx(1) - 24, y: pad.t, width: 48, height: ih,
        fill: "var(--accent)", opacity: "0.09", rx: 6,
      }));
      svg.appendChild(svgEl("text", {
        x: sx(1), y: pad.t - 10, "text-anchor": "middle",
        fill: "var(--accent)", "font-size": 10.5, "font-weight": 700, "font-family": "var(--font-mono)",
      }, "k = 1 GOLDILOCKS RADIUS"));

      [0, 0.2, 0.4, 0.6, 0.8].forEach((y) => {
        svg.appendChild(svgEl("line", { x1: pad.l, y1: sy(y), x2: pad.l + iw, y2: sy(y), stroke: "var(--border)", "stroke-width": 0.9 }));
        svg.appendChild(svgEl("text", { x: pad.l - 10, y: sy(y) + 4, "text-anchor": "end", fill: "var(--ink-muted)", "font-size": 11, "font-family": "var(--font-mono)" }, y.toFixed(1)));
      });

      rows.forEach((r) => {
        svg.appendChild(svgEl("line", { x1: sx(r.hops), y1: pad.t, x2: sx(r.hops), y2: pad.t + ih, stroke: "var(--border)", "stroke-dasharray": "3 3" }));
        svg.appendChild(svgEl("text", { x: sx(r.hops), y: pad.t + ih + 18, "text-anchor": "middle", fill: "var(--ink-primary)", "font-size": 11.5, "font-weight": 700, "font-family": "var(--font-mono)" }, `k = ${r.hops}`));
        svg.appendChild(svgEl("text", { x: sx(r.hops), y: pad.t + ih + 33, "text-anchor": "middle", fill: "var(--ink-muted)", "font-size": 10, "font-family": "var(--font-mono)" }, `~${r.mean_pool_nodes} nodes`));
      });

      const lines = [
        { key: "mean_io_centroid_cos", label: "I/O Centroid Cos (mixing ↑)", col: "var(--c-danger)", dash: "none" },
        { key: "mean_cohesion", label: "Intra-Branch Cohesion (↓)", col: "var(--c-input)", dash: "none" },
        { key: "mean_branch_margin", label: "FCM Margin Δ_sep (↓)", col: "var(--c-output)", dash: "none" },
        { key: "mean_jaccard_overlap", label: "I/O Jaccard Overlap (↑)", col: "var(--c-hidden)", dash: "6 3" },
      ];

      lines.forEach((ln) => {
        const d = rows.map((r, i) => `${i === 0 ? "M" : "L"} ${sx(r.hops).toFixed(1)} ${sy(r[ln.key]).toFixed(1)}`).join(" ");
        svg.appendChild(svgEl("path", { d, fill: "none", stroke: ln.col, "stroke-width": 2.6, "stroke-dasharray": ln.dash }));
        rows.forEach((r) => {
          const cx = sx(r.hops), cy = sy(r[ln.key]);
          svg.appendChild(svgEl("circle", { cx, cy, r: 4.5, fill: ln.col, stroke: "var(--bg-surface)", "stroke-width": 1.6 }));
        });
        const last = rows[rows.length - 1];
        const ly = sy(last[ln.key]);
        svg.appendChild(svgEl("text", {
          x: sx(3) + 12, y: ly + 4, fill: ln.col, "font-size": 10.5, "font-weight": 700,
        }, ln.label));
      });

      host.innerHTML = "";
      host.appendChild(svg);
    }

    drawChart("chart-hop-directed", multihop.directed, "Directed TSK Multi-Hop Decay Chart");
    drawChart("chart-hop-undirected", multihop.undirected, "Undirected TSK Multi-Hop Decay Chart");

    const tb = document.getElementById("tbody-multihop");
    if (tb) {
      const combined = [
        ...multihop.directed.map((r) => ({ ...r, mode: "Directed" })),
        ...multihop.undirected.map((r) => ({ ...r, mode: "Undirected" })),
      ];
      tb.innerHTML = combined
        .map(
          (r) => `
          <tr class="${r.hops === 1 ? "highlight-row" : ""}">
            <th scope="row">${r.mode}</th>
            <td data-label="Hops (k)" class="num">k = ${r.hops}</td>
            <td data-label="Mean Pool" class="num">${r.mean_pool_nodes.toFixed(1)}</td>
            <td data-label="Intra-Cohesion" class="num">${r.mean_cohesion.toFixed(4)}</td>
            <td data-label="Δ_sep Margin" class="num ${r.hops === 3 ? "val-warn" : r.hops <= 1 ? "val-sig" : ""}">${fmtSigned(r.mean_branch_margin, 4)}</td>
            <td data-label="I/O Cosine" class="num">${fmtSigned(r.mean_io_centroid_cos, 4)}</td>
            <td data-label="Bridge B" class="num ${r.hops === 1 && r.mode === "Undirected" ? "val-accent" : ""}">${fmtSigned(r.mean_bridge_sim, 4)}</td>
            <td data-label="Jaccard Overlap" class="num">${(r.mean_jaccard_overlap * 100).toFixed(1)}%</td>
          </tr>`
        )
        .join("");
    }
  }

  /* ------------------------------------------------------------------------
     13. Copy BibTeX + KaTeX Auto-Render
     ------------------------------------------------------------------------ */
  function initBibtexCopy() {
    const btn = document.getElementById("copy-bibtex-btn");
    const block = document.getElementById("bibtex-block");
    const status = document.getElementById("copy-status");
    if (!btn || !block || !status) return;

    btn.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(block.textContent.trim());
        status.textContent = "Copied BibTeX to clipboard.";
      } catch (_) {
        status.textContent = "Select and copy the BibTeX block manually.";
      }
      setTimeout(() => { status.textContent = ""; }, 3500);
    });
  }

  function renderMath() {
    if (typeof window.renderMathInElement === "function") {
      window.renderMathInElement(document.body, {
        delimiters: [
          { left: "$$", right: "$$", display: true },
          { left: "$", right: "$", display: false },
          { left: "\\(", right: "\\)", display: false },
          { left: "\\[", right: "\\]", display: true },
        ],
        throwOnError: false,
      });
    }
  }

  /* ------------------------------------------------------------------------
     14. Interactive Beatitudes Scripture & Inference Studio
     ------------------------------------------------------------------------ */
  function initStudyStudio(studio) {
    const pickerEl = document.getElementById("studio-beatitude-picker");
    const crumbList = document.getElementById("studio-breadcrumb-list");
    const spotlightEl = document.getElementById("studio-spotlight");
    const sliderPanel = document.getElementById("studio-slider-panel");
    const sliderEl = document.getElementById("triadic-blend-slider");
    const sliderReadout = document.getElementById("slider-readout");
    const channelBar = document.getElementById("studio-channel-filters");
    const testBtns = Array.from(document.querySelectorAll("[data-st-testament]"));
    const searchEl = document.getElementById("studio-search");
    const statusEl = document.getElementById("studio-status");
    const gridEl = document.getElementById("studio-support-grid");
    const surpriseBtn = document.getElementById("studio-surprise-btn");
    const copyTrailBtn = document.getElementById("studio-copy-trail-btn");
    const copyStatus = document.getElementById("studio-copy-status");

    if (!pickerEl || !studio || !studio.beatitudes) return;

    const beatitudes = studio.beatitudes;
    const verses = studio.verses;
    const beatByRef = new Map(beatitudes.map((b) => [b.verse_ref, b]));
    const beatByIndex = new Map(beatitudes.map((b) => [b.index, b]));
    const allUniverseIds = Object.keys(verses);

    let activeBeatIdx = 1;
    let trail = [beatitudes[0].verse_ref];
    let blend = 50;
    let channelFilter = "all";
    let testamentFilter = "all";
    let searchQuery = "";

    function syncSliderProps() {
      if (!sliderEl) return;
      sliderEl.style.setProperty("--attr-min", sliderEl.min || "0");
      sliderEl.style.setProperty("--attr-max", sliderEl.max || "100");
      sliderEl.style.setProperty("--control-value", String(blend));

      let phase = "Geodesic Hidden Bridge";
      if (blend <= 20) phase = "Premise Roots (Input Pole)";
      else if (blend < 45) phase = "Premise → Bridge Blend";
      else if (blend <= 55) phase = "Geodesic Hidden Bridge (m_IO)";
      else if (blend < 80) phase = "Bridge → Promise Blend";
      else phase = "Promise Echoes (Output Pole)";

      if (sliderReadout) sliderReadout.textContent = `${blend}% · ${phase}`;
      sliderEl.setAttribute("aria-valuetext", `${blend} percent — ${phase}`);
    }

    function bernsteinScore(item, alpha) {
      const oneMinus = 1 - alpha;
      return (
        oneMinus * oneMinus * item.sim_in +
        2 * alpha * oneMinus * item.sim_bridge +
        alpha * alpha * item.sim_out
      );
    }

    function selectBeatitude(idx, focusSpotlight = false) {
      const b = beatByIndex.get(idx) || beatitudes[0];
      activeBeatIdx = b.index;
      trail = [b.verse_ref];
      channelFilter = "all";
      searchQuery = "";
      if (searchEl) searchEl.value = "";
      renderAll();
      if (focusSpotlight && spotlightEl) {
        spotlightEl.scrollIntoView({ behavior: "smooth", block: "nearest" });
      }
    }

    function drillIntoVerse(ref) {
      if (!verses[ref]) return;
      // If clicking one of the 10 Beatitudes directly, jump to that Beatitude cleanly
      if (beatByRef.has(ref) && trail.length > 0 && trail[0] !== ref) {
        selectBeatitude(beatByRef.get(ref).index, true);
        return;
      }
      const existingPos = trail.indexOf(ref);
      if (existingPos !== -1) {
        trail = trail.slice(0, existingPos + 1);
      } else {
        trail = [...trail, ref];
      }
      channelFilter = "all";
      searchQuery = "";
      if (searchEl) searchEl.value = "";
      renderAll();
      if (spotlightEl) {
        spotlightEl.scrollIntoView({ behavior: "smooth", block: "nearest" });
      }
    }

    function renderPicker() {
      pickerEl.innerHTML = beatitudes
        .map((b) => {
          const isActive = b.index === activeBeatIdx;
          const regCls =
            b.regime === "Paradoxical Polarity" ? "input" :
            b.regime === "Symmetric Coupling" ? "hidden" : "output";
          return `
            <button type="button" class="beat-card" data-beat-idx="${b.index}" aria-pressed="${isActive}">
              <div class="beat-card-top">
                <span class="beat-ref">${escapeHtml(b.pretty_ref)}</span>
                <span class="chip ${regCls}">${escapeHtml(b.regime)}</span>
              </div>
              <p class="beat-quote">“${escapeHtml(b.verse_text)}”</p>
              <div class="beat-pair">
                <span>${escapeHtml(b.input_label)}</span>
                <span aria-hidden="true">→</span>
                <span>${escapeHtml(b.output_label)}</span>
              </div>
            </button>`;
        })
        .join("");

      pickerEl.querySelectorAll("[data-beat-idx]").forEach((btn) => {
        btn.addEventListener("click", () => {
          selectBeatitude(Number(btn.dataset.beatIdx), true);
        });
      });
    }

    function renderBreadcrumbs() {
      if (!crumbList) return;
      crumbList.innerHTML = trail
        .map((ref, idx) => {
          const isLast = idx === trail.length - 1;
          const label = verses[ref] ? verses[ref].p : ref;
          const hopTag = idx === 0 ? "" : ` (k=${idx})`;
          return `
            <li>
              <button type="button" class="trail-link" data-crumb-idx="${idx}" ${isLast ? 'aria-current="step"' : ""}>
                ${escapeHtml(label + hopTag)}
              </button>
            </li>`;
        })
        .join("");

      crumbList.querySelectorAll("[data-crumb-idx]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const pos = Number(btn.dataset.crumbIdx);
          if (pos < trail.length - 1) {
            trail = trail.slice(0, pos + 1);
            channelFilter = "all";
            renderAll();
          }
        });
      });
    }

    function renderChannelButtons(isRootBeatitude) {
      if (!channelBar) return;
      const defs = isRootBeatitude
        ? [
            { id: "all", label: "All Supporting (32)" },
            { id: "input", label: "Input Roots" },
            { id: "bridge", label: "Hidden Bridge" },
            { id: "output", label: "Output Echoes" },
            { id: "inferred", label: "AI Discoveries (No TSK Link)" },
          ]
        : [
            { id: "all", label: "All Connected" },
            { id: "tsk", label: "TSK Cross-References" },
            { id: "inferred", label: "AI Model Echoes (No TSK Link)" },
          ];

      if (!defs.some((d) => d.id === channelFilter)) {
        channelFilter = "all";
      }

      channelBar.innerHTML = defs
        .map(
          (d) => `
          <button type="button" class="pill-btn" data-st-channel="${d.id}" aria-pressed="${channelFilter === d.id}">
            ${escapeHtml(d.label)}
          </button>`
        )
        .join("");

      channelBar.querySelectorAll("[data-st-channel]").forEach((btn) => {
        btn.addEventListener("click", () => {
          channelFilter = btn.dataset.stChannel;
          renderChannelButtons(isRootBeatitude);
          renderCards();
        });
      });
    }

    function renderSpotlight() {
      const currentRef = trail[trail.length - 1];
      const isRoot = trail.length === 1 && beatByRef.has(currentRef);

      if (sliderPanel) sliderPanel.hidden = !isRoot;

      if (isRoot) {
        const b = beatByRef.get(currentRef);
        spotlightEl.innerHTML = `
          <div class="spotlight-head">
            <h3 class="spotlight-title">${escapeHtml(b.pretty_ref)} · ${escapeHtml(b.input_label)} → ${escapeHtml(b.output_label)}</h3>
            <span class="chip hidden">${escapeHtml(b.regime)}</span>
          </div>
          <blockquote class="spotlight-quote">“${escapeHtml(b.verse_text)}”</blockquote>
          <p class="spotlight-insight">${escapeHtml(b.study_insight)}</p>
          <div class="triad-strip">
            <div class="triad-pill in"><strong>Input Layer (Premise)</strong>${escapeHtml(b.input_concept)}</div>
            <div class="triad-pill hid"><strong>Hidden Layer (Geodesic Bridge)</strong>${escapeHtml(b.hidden_concepts)}</div>
            <div class="triad-pill out"><strong>Output Layer (Promise)</strong>${escapeHtml(b.output_concept)}</div>
          </div>`;
      } else {
        const v = verses[currentRef];
        const rootBeat = beatByIndex.get(activeBeatIdx);
        const resonantBeat = beatByIndex.get(v.b);
        const hopDepth = trail.length - 1;
        spotlightEl.innerHTML = `
          <div class="spotlight-head">
            <h3 class="spotlight-title">${escapeHtml(v.p)}</h3>
            <div class="verse-card-badges">
              <span class="chip">${v.t === "OT" ? "Old Testament" : "New Testament"}</span>
              <span class="chip hidden">Hop k = ${hopDepth} from ${escapeHtml(rootBeat.pretty_ref)}</span>
            </div>
          </div>
          <blockquote class="spotlight-quote">“${escapeHtml(v.tx)}”</blockquote>
          <p class="spotlight-insight">
            Closest Beatitude resonance across all 10 geodesic bridges:
            <strong>${escapeHtml(resonantBeat.pretty_ref)}</strong> (${escapeHtml(resonantBeat.input_label)} → ${escapeHtml(resonantBeat.output_label)}).
            Click any connected verse below to keep traversing the Bible model, or return to the root Beatitude.
          </p>
          <div class="trail-actions">
            <button type="button" class="btn" id="studio-back-root-btn">← Back to ${escapeHtml(rootBeat.pretty_ref)}</button>
            ${
              resonantBeat.index !== rootBeat.index
                ? `<button type="button" class="btn" id="studio-jump-resonant-btn">Jump to ${escapeHtml(resonantBeat.pretty_ref)}</button>`
                : ""
            }
          </div>`;

        document.getElementById("studio-back-root-btn")?.addEventListener("click", () => {
          trail = [rootBeat.verse_ref];
          channelFilter = "all";
          renderAll();
        });
        document.getElementById("studio-jump-resonant-btn")?.addEventListener("click", () => {
          selectBeatitude(resonantBeat.index, true);
        });
      }
    }

    function renderCards() {
      const currentRef = trail[trail.length - 1];
      const isRoot = trail.length === 1 && beatByRef.has(currentRef);
      const q = searchQuery.trim().toLowerCase();

      let items = [];

      if (isRoot) {
        const b = beatByRef.get(currentRef);
        const alpha = blend / 100;
        items = b.supporting
          .map((s) => {
            const v = verses[s.id];
            return {
              id: s.id,
              pretty: v.p,
              testament: v.t,
              text: v.tx,
              channel: s.channel,
              source: s.source,
              votes: s.tsk_votes,
              score: bernsteinScore(s, alpha),
              w: s.w,
              globalMatch: false,
            };
          })
          .filter((it) => {
            if (channelFilter !== "all" && it.channel !== channelFilter) return false;
            if (testamentFilter !== "all" && it.testament !== testamentFilter) return false;
            if (q && !it.pretty.toLowerCase().includes(q) && !it.text.toLowerCase().includes(q)) return false;
            return true;
          })
          .sort((a, b2) => b2.score - a.score);
      } else {
        const vCur = verses[currentRef];
        items = (vCur.links || [])
          .filter((ln) => verses[ln.id])
          .map((ln) => {
            const v = verses[ln.id];
            return {
              id: ln.id,
              pretty: v.p,
              testament: v.t,
              text: v.tx,
              channel: ln.kind, // "tsk" | "inferred"
              source: ln.kind,
              votes: ln.votes,
              score: ln.sim,
              w: null,
              globalMatch: false,
            };
          })
          .filter((it) => {
            if (channelFilter !== "all" && it.channel !== channelFilter) return false;
            if (testamentFilter !== "all" && it.testament !== testamentFilter) return false;
            if (q && !it.pretty.toLowerCase().includes(q) && !it.text.toLowerCase().includes(q)) return false;
            return true;
          });
      }

      // If user typed a search query and local neighborhood has < 4 matches, append global study-universe matches
      let globalCount = 0;
      if (q.length >= 2 && items.length < 4) {
        const seen = new Set(items.map((x) => x.id));
        seen.add(currentRef);
        for (const id of allUniverseIds) {
          if (seen.has(id)) continue;
          const v = verses[id];
          if (testamentFilter !== "all" && v.t !== testamentFilter) continue;
          if (v.p.toLowerCase().includes(q) || v.tx.toLowerCase().includes(q)) {
            items.push({
              id,
              pretty: v.p,
              testament: v.t,
              text: v.tx,
              channel: "global",
              source: "global",
              votes: 0,
              score: null,
              w: null,
              globalMatch: true,
            });
            globalCount++;
            if (globalCount >= 8) break;
          }
        }
      }

      if (statusEl) {
        const focusName = verses[currentRef] ? verses[currentRef].p : currentRef;
        if (items.length === 0) {
          statusEl.textContent = `No verses match your current filter/search for ${focusName}. Try clearing the search or switching filters.`;
        } else if (isRoot) {
          statusEl.textContent = `Showing ${items.length} supporting Bible verses for ${focusName} (ranked at ${blend}% Triadic Lens${globalCount ? ` · includes ${globalCount} universe search matches` : ""}). Click any verse to explore its own supporting scriptures.`;
        } else {
          statusEl.textContent = `Showing ${items.length} connected Bible verses for ${focusName} (TSK cross-references + whole-Bible AI echoes${globalCount ? ` · +${globalCount} search matches` : ""}). Click any verse to continue your trail.`;
        }
      }

      gridEl.innerHTML = items
        .map((it) => {
          let srcBadge = "";
          if (it.globalMatch) {
            srcBadge = `<span class="chip">Study Universe Match</span>`;
          } else if (it.source === "inferred") {
            srcBadge = `<span class="chip hidden">AI Discovery · Unlinked</span>`;
          } else if (it.source === "seed") {
            srcBadge = `<span class="chip input">2013 Seed · TSK</span>`;
          } else {
            srcBadge = `<span class="chip output">TSK · ${it.votes} votes</span>`;
          }

          let roleChip = "";
          if (it.channel === "input") roleChip = `<span class="chip input">Premise</span>`;
          else if (it.channel === "bridge") roleChip = `<span class="chip hidden">Bridge</span>`;
          else if (it.channel === "output") roleChip = `<span class="chip output">Promise</span>`;

          const miniBar = it.w
            ? `
              <div class="triadic-mini-bar" title="Fuzzy membership: Input ${(it.w[0] * 100).toFixed(0)}% · Hidden ${(it.w[1] * 100).toFixed(0)}% · Output ${(it.w[2] * 100).toFixed(0)}%" aria-hidden="true">
                <span style="width:${(it.w[0] * 100).toFixed(1)}%; background:var(--c-input)"></span>
                <span style="width:${(it.w[1] * 100).toFixed(1)}%; background:var(--c-hidden)"></span>
                <span style="width:${(it.w[2] * 100).toFixed(1)}%; background:var(--c-output)"></span>
              </div>`
            : "";

          const scoreTxt = it.score !== null ? `Resonance ${fmtSigned(it.score, 3)}` : "Cross-corpus search";

          return `
            <button type="button" class="verse-card" data-drill-ref="${escapeAttr(it.id)}">
              <div>
                <div class="verse-card-head">
                  <span class="verse-card-ref">${escapeHtml(it.pretty)}</span>
                  <div class="verse-card-badges">
                    <span class="chip">${it.testament}</span>
                    ${roleChip}
                    ${srcBadge}
                  </div>
                </div>
                <p class="verse-card-text" style="margin-top:0.55rem">“${escapeHtml(it.text)}”</p>
              </div>
              <div>
                ${miniBar}
                <div class="verse-card-foot" style="margin-top:0.5rem">
                  <span>${escapeHtml(scoreTxt)}</span>
                  <span class="verse-card-cta">Explore links →</span>
                </div>
              </div>
            </button>`;
        })
        .join("");

      gridEl.querySelectorAll("[data-drill-ref]").forEach((btn) => {
        btn.addEventListener("click", () => {
          drillIntoVerse(btn.dataset.drillRef);
        });
      });
    }

    function renderAll() {
      const currentRef = trail[trail.length - 1];
      const isRoot = trail.length === 1 && beatByRef.has(currentRef);
      renderPicker();
      renderBreadcrumbs();
      renderSpotlight();
      renderChannelButtons(isRoot);
      renderCards();
    }

    // Event bindings
    if (sliderEl) {
      sliderEl.addEventListener("input", () => {
        blend = Number(sliderEl.value);
        syncSliderProps();
        renderCards();
      });
      syncSliderProps();
    }

    document.querySelectorAll("[data-slider-stop]").forEach((btn) => {
      btn.addEventListener("click", () => {
        blend = Number(btn.dataset.sliderStop);
        if (sliderEl) sliderEl.value = String(blend);
        syncSliderProps();
        renderCards();
      });
    });

    testBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        testamentFilter = btn.dataset.stTestament;
        testBtns.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
        renderCards();
      });
    });

    if (searchEl) {
      searchEl.addEventListener("input", () => {
        searchQuery = searchEl.value;
        renderCards();
      });
    }

    if (surpriseBtn) {
      surpriseBtn.addEventListener("click", () => {
        const randBeat = beatitudes[Math.floor(Math.random() * beatitudes.length)];
        const gems = randBeat.supporting.filter((s) => s.channel === "inferred");
        const pick = gems[Math.floor(Math.random() * gems.length)] || randBeat.supporting[0];
        activeBeatIdx = randBeat.index;
        trail = [randBeat.verse_ref, pick.id];
        channelFilter = "all";
        testamentFilter = "all";
        testBtns.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.stTestament === "all")));
        searchQuery = "";
        if (searchEl) searchEl.value = "";
        renderAll();
      });
    }

    if (copyTrailBtn) {
      copyTrailBtn.addEventListener("click", async () => {
        const lines = [
          "# Beatitudes Scripture Study Trail (2013 → 2026 Model)",
          "",
          ...trail.map((ref, idx) => {
            const v = verses[ref];
            return `${idx + 1}. **${v.p}** [${v.t}] — “${v.tx}”`;
          }),
        ];
        try {
          await navigator.clipboard.writeText(lines.join("\n"));
          if (copyStatus) copyStatus.textContent = "Copied study trail!";
        } catch (_) {
          if (copyStatus) copyStatus.textContent = "Copy unavailable in this browser context.";
        }
        setTimeout(() => { if (copyStatus) copyStatus.textContent = ""; }, 3000);
      });
    }

    renderAll();
  }

  /* ------------------------------------------------------------------------
     15. Bootstrap
     ------------------------------------------------------------------------ */
  async function boot() {
    initThemeToggle();
    initScrollProgressFallback();
    initTocScrollSpy();
    initTabs();
    initTimeline();
    initBibtexCopy();
    renderMath();

    try {
      const [resp, studioResp] = await Promise.all([
        fetch("./data/results.json"),
        fetch("./data/study_studio.json"),
      ]);
      if (!resp.ok) throw new Error(`results.json HTTP ${resp.status}`);
      const data = await resp.json();

      renderAnisotropy(data.anisotropy_audit);
      renderAuditSection(data.beatitudes);
      initCase1Explorer(data.case1_interactive);
      renderConvergenceChart(data.case1_convergence_trace, data.paper_2013_case1);
      renderSeedingTable(data.seeding_audit);
      renderAblationCharts(data.beatitudes, data.triadic_ablation);
      renderMultihop(data.multihop_decay);

      if (studioResp.ok) {
        const studioData = await studioResp.json();
        initStudyStudio(studioData);
      }

      const footerMeta = document.getElementById("footer-meta");
      if (footerMeta && data.metadata) {
        footerMeta.textContent =
          `Verified dataset: ${data.metadata.tsk_nodes.toLocaleString()} TSK nodes · ${data.metadata.tsk_directed_edges.toLocaleString()} directed edges · ${data.metadata.kjv_total_verses.toLocaleString()} KJV verses · ${data.metadata.model_name} (Python ${data.metadata.python_version}).`;
      }
    } catch (err) {
      console.error("Failed to load yellowpaper data:", err);
      const insp = document.getElementById("insp-text");
      if (insp) {
        insp.textContent = "Unable to load ./data/results.json. Serve this directory over HTTP (e.g. python -m http.server 8000 --directory docs) or via GitHub Pages.";
      }
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
  window.addEventListener("load", renderMath);
})();
