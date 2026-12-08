#!/usr/bin/env python3
"""
Builds docs/data/study_studio.json for the Interactive Beatitudes Scripture & Inference Studio.

Uses the full 31,102-verse KJV corpus, the 341,478-edge OpenBible/TSK cross-reference graph,
and anisotropy-corrected 384-d spherical embeddings (all-MiniLM-L6-v2) to enable:
  1. Clicking any Beatitude (Matthew 5:3-12) to reveal supporting verses across:
       - Input Premise Roots (TSK-linked)
       - Hidden Geodesic Bridge Verses (TSK-linked mediators along m_IO)
       - Output Promise Echoes (TSK-linked)
       - Model-Inferred Unlinked Gems (whole-Bible 31,102-verse semantic echoes with NO direct TSK edge!)
  2. Live Triadic Blend Inference Slider (Premise <-> Geodesic Bridge <-> Promise)
  3. Recursive click-through on ANY verse in the studio to discover supporting verses elsewhere
     in the Bible model (both TSK cross-references and cross-book semantic echoes) with zero dead ends.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Sequence, Set, Tuple

import networkx as nx
import numpy as np
import torch
from sentence_transformers import SentenceTransformer

from experiments import (
    BEATITUDE_SHORT_LABELS,
    OT_BOOKS,
    branch_centroid,
    center_vec,
    fcm_with_trace,
    fetch_all_kjv_verses,
    normalize_vec,
)
from prog import (
    BEATITUDE_TRIADS,
    CACHE_DIR,
    OSIS_TO_KJV_BOOK,
    expand_context_branch,
    load_cross_reference_graph,
)

EMBED_CACHE_FILE = CACHE_DIR / "kjv_all_minilm_embeddings.npz"
OUTPUT_JSON = Path(__file__).parent / "docs" / "data" / "study_studio.json"

BEATITUDE_REFS_SET = {t.verse_ref for t in BEATITUDE_TRIADS}

# Short human-readable theological explanations of each Beatitude's 2013->2026 regime
BEATITUDE_STUDY_NOTES = {
    1: {
        "regime": "Paradoxical Polarity",
        "insight": "Links Old Testament humility and material/spiritual dependence (Psalms, Proverbs, Job) to New Testament Kingdom eschatology—bridged by contrite emptiness before God.",
    },
    2: {
        "regime": "Symmetric Coupling",
        "insight": "Grief over brokenness and divine consolation occupy tightly coupled neighborhoods (+3.53σ, Rank #1 geodesic bridge), anchored in Isaiah 61 and the Psalms of lament.",
    },
    3: {
        "regime": "Coupled + Separable",
        "insight": "Directly echoes Psalm 37:11 while expanding into covenant stewardship and inheritance across both Testaments (+2.54σ coupling, +5.13σ separation).",
    },
    4: {
        "regime": "Symmetric Coupling",
        "insight": "Strongest lexical-thematic unity between spiritual appetite and divine satisfaction (+3.92σ, Rank #1 geodesic bridge) across Psalms, Isaiah 55, and John 6.",
    },
    5: {
        "regime": "Symmetric Coupling",
        "insight": "Peak matched-topology coupling across all 10 Beatitudes (+4.92σ, p = 0.002, Rank #1 bridge): reciprocal mercy weaves seamlessly through Proverbs, Micah, James, and the Gospels.",
    },
    6: {
        "regime": "Coupled + Separable",
        "insight": "Connects inward integrity and ritual/moral purity (Psalms 24 & 51) to the beatific vision of God in Hebrews, 1 John, and Revelation (+3.19σ coupling, +3.55σ separation).",
    },
    7: {
        "regime": "Coupled + Separable",
        "insight": "Reproduces the exact 2013 Output > Input > Hidden hierarchy: practical reconciliation in Romans and James branches into divine sonship and adoption (+4.37σ separation).",
    },
    8: {
        "regime": "Coupled + Separable",
        "insight": "Closes the Beatitudes' opening inclusio ('theirs is the kingdom of heaven'), linking steadfast endurance under injustice to kingdom citizenship (+3.41σ coupling).",
    },
    9: {
        "regime": "Coupled + Separable",
        "insight": "Shifts into direct second-person address ('Blessed are ye'), connecting slander and prophetic reproach to vindication in 1 Peter, Psalms, and Isaiah (+2.44σ coupling, Rank #2 bridge).",
    },
    10: {
        "regime": "Paradoxical Polarity",
        "insight": "Strongest OT-vs-NT separation margin (+0.4133, +5.13σ): historical accounts of persecuted prophets (2 Chronicles, Nehemiah, Acts 7) pivot sharply into transcendent heavenly joy.",
    },
}


def load_or_encode_full_kjv(verses: Dict[str, str]) -> Tuple[List[str], np.ndarray]:
    """Encodes all 31,102 KJV verses with all-MiniLM-L6-v2 and caches them locally."""
    all_refs = sorted(verses.keys())
    if EMBED_CACHE_FILE.exists():
        data = np.load(EMBED_CACHE_FILE, allow_pickle=False)
        cached_refs = data["refs"].tolist()
        if cached_refs == all_refs:
            print(f"      Loaded cached full-KJV embeddings from {EMBED_CACHE_FILE.name} ({len(all_refs):,} verses)")
            return all_refs, data["vecs"].astype(np.float32)

    device = "mps" if torch.backends.mps.is_available() else "cpu"
    print(f"      Encoding all {len(all_refs):,} KJV verses with all-MiniLM-L6-v2 on {device.upper()}...")
    model = SentenceTransformer("all-MiniLM-L6-v2", device=device)
    vecs = model.encode(
        [verses[r] for r in all_refs],
        normalize_embeddings=True,
        batch_size=256,
        show_progress_bar=False,
        convert_to_numpy=True,
    ).astype(np.float32)
    EMBED_CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(EMBED_CACHE_FILE, refs=np.array(all_refs), vecs=vecs)
    return all_refs, vecs


def spherical_fcm_membership(vec: np.ndarray, centers: np.ndarray, m: float = 1.6) -> List[float]:
    """Computes exact spherical cosine FCM soft membership vector [w_0, w_1, w_2] for a single unit vector."""
    dists = np.maximum(1.0 - (centers @ vec), 1e-12)
    power = 2.0 / (m - 1.0)
    inv_ratio = (dists[:, None] / dists[None, :]) ** power
    w = 1.0 / np.sum(inv_ratio, axis=1)
    return [round(float(x), 4) for x in w]


def chapter_key(ref: str) -> str:
    parts = ref.split(".")
    return f"{parts[0]}.{parts[1]}" if len(parts) >= 2 else ref


def book_key(ref: str) -> str:
    return ref.split(".")[0]


def pretty_ref(ref: str) -> str:
    parts = ref.split(".")
    if len(parts) == 3:
        bname = OSIS_TO_KJV_BOOK.get(parts[0], parts[0])
        # Insert spaces for numbered / compound book names
        for prefix in ("1", "2", "3"):
            if bname.startswith(prefix) and len(bname) > 1 and bname[1] != " ":
                bname = f"{prefix} {bname[1:]}"
        if bname == "SongofSolomon":
            bname = "Song of Solomon"
        return f"{bname} {parts[1]}:{parts[2]}"
    return ref


def main() -> None:
    print("[1/5] Loading TSK cross-reference graph & full 66-book KJV corpus...")
    G_dir = load_cross_reference_graph()
    G_undir = G_dir.to_undirected()
    for u, v, d in G_dir.edges(data=True):
        w = d.get("weight", 1)
        if G_undir.has_edge(u, v):
            G_undir[u][v]["weight"] = max(G_undir[u][v].get("weight", 1), w)
        else:
            G_undir.add_edge(u, v, weight=w)

    verses = fetch_all_kjv_verses()
    all_refs, raw_mat = load_or_encode_full_kjv(verses)
    ref_to_global = {r: i for i, r in enumerate(all_refs)}

    print("[2/5] Applying full-corpus Ethayarajh (2019) anisotropy centering...")
    mu_kjv = np.mean(raw_mat, axis=0)
    cen_mat = raw_mat - mu_kjv[None, :]
    norms = np.linalg.norm(cen_mat, axis=1, keepdims=True)
    cen_mat = (cen_mat / np.maximum(norms, 1e-12)).astype(np.float32)

    centered_embed: Dict[str, np.ndarray] = {r: cen_mat[i] for i, r in enumerate(all_refs)}

    # Encode 30 concept anchors on CPU (tiny) and center against anchor mean
    model = SentenceTransformer("all-MiniLM-L6-v2", device="cpu")
    anchor_texts: Dict[str, str] = {}
    for t in BEATITUDE_TRIADS:
        anchor_texts[f"in_{t.index}"] = t.input_concept
        anchor_texts[f"hid_{t.index}"] = t.hidden_concepts
        anchor_texts[f"out_{t.index}"] = t.output_concept
    a_keys = sorted(anchor_texts.keys())
    a_vecs = model.encode(
        [anchor_texts[k] for k in a_keys],
        normalize_embeddings=True,
        show_progress_bar=False,
    )
    mu_anchor = np.mean(a_vecs, axis=0)
    centered_anchors = {k: center_vec(a_vecs[i], mu_anchor) for i, k in enumerate(a_keys)}

    print("[3/5] Computing triadic supporting verses & whole-Bible AI inferences for Matthew 5:3-12...")
    beatitude_entries = []
    primary_verse_set: Set[str] = set(BEATITUDE_REFS_SET)
    beatitude_poles: Dict[int, np.ndarray] = {}

    for t in BEATITUDE_TRIADS:
        in_branch = [r for r in expand_context_branch(G_dir, t.seed_input_refs, 6) if r in centered_embed]
        out_branch = [r for r in expand_context_branch(G_dir, t.seed_output_refs, 6) if r in centered_embed]
        root_branch = [r for r in expand_context_branch(G_dir, [t.verse_ref], 15) if r in centered_embed]
        pool_refs = list(dict.fromkeys(in_branch + root_branch + out_branch))

        X_cen = np.vstack([centered_embed[r] for r in pool_refs])
        init_cen = np.vstack([
            centered_anchors[f"in_{t.index}"],
            centered_anchors[f"hid_{t.index}"],
            centered_anchors[f"out_{t.index}"],
        ])
        c_cen, _, _ = fcm_with_trace(X_cen, n_clusters=3, m=1.6, init_centers=init_cen)

        emp_in = branch_centroid(in_branch, centered_embed)
        emp_out = branch_centroid(out_branch, centered_embed)
        mid_io = normalize_vec(emp_in + emp_out)
        # Blend geodesic midpoint + hidden concept anchor for continuous bridge projection
        bridge_pole = normalize_vec(0.65 * mid_io + 0.35 * centered_anchors[f"hid_{t.index}"])
        triadic_poles = np.vstack([emp_in, bridge_pole, emp_out]).astype(np.float32)
        beatitude_poles[t.index] = triadic_poles

        in_seeds_set = set(t.seed_input_refs)
        out_seeds_set = set(t.seed_output_refs)
        in_set = set(in_branch)
        out_set = set(out_branch)
        root_nbr_set = set(G_undir[t.verse_ref].keys()) if t.verse_ref in G_undir else set()

        # Max TSK vote weight connecting candidate ref to this Beatitude or its seeds
        all_seeds = set(t.seed_input_refs) | set(t.seed_output_refs) | {t.verse_ref}
        tsk_pool_candidates = [r for r in pool_refs if r not in BEATITUDE_REFS_SET]

        def tsk_weight_for(ref: str) -> int:
            best = 0
            if ref in G_undir:
                for s in all_seeds:
                    if G_undir.has_edge(ref, s):
                        best = max(best, int(G_undir[ref][s].get("weight", 1)))
            if ref in in_seeds_set or ref in out_seeds_set:
                best = max(best, 50)  # Highlight explicit seed anchors
            return best

        def make_support_item(ref: str, channel: str, source_type: str) -> Dict:
            v = centered_embed[ref]
            sim_in = float(np.dot(v, emp_in))
            sim_br = float(np.dot(v, bridge_pole))
            sim_out = float(np.dot(v, emp_out))
            w = spherical_fcm_membership(v, triadic_poles, m=1.6)
            return {
                "id": ref,
                "channel": channel,          # "input" | "bridge" | "output" | "inferred"
                "source": source_type,       # "seed" | "tsk" | "inferred"
                "tsk_votes": tsk_weight_for(ref) if source_type != "inferred" else 0,
                "direct_root_tsk": bool(ref in root_nbr_set),
                "sim_in": round(sim_in, 4),
                "sim_bridge": round(sim_br, 4),
                "sim_out": round(sim_out, 4),
                "w": w,
            }

        # Rank TSK candidates into Input (8), Geodesic Bridge (8), Output (8) with chapter diversity
        chosen_ids: Set[str] = set()

        def pick_top_diverse(candidates: List[str], score_fn, k: int, max_per_ch: int = 2) -> List[str]:
            ranked = sorted(candidates, key=lambda r: (-score_fn(r), r))
            out: List[str] = []
            ch_counts: Dict[str, int] = {}
            for r in ranked:
                if r in chosen_ids:
                    continue
                ck = chapter_key(r)
                if ch_counts.get(ck, 0) >= max_per_ch:
                    continue
                out.append(r)
                chosen_ids.add(r)
                ch_counts[ck] = ch_counts.get(ck, 0) + 1
                if len(out) >= k:
                    break
            return out

        # 1. Input Premise Roots (from in_branch, preferring strong Input affinity & separation)
        in_picks = pick_top_diverse(
            [r for r in tsk_pool_candidates if r in in_set],
            lambda r: float(np.dot(centered_embed[r], emp_in)) - 0.25 * float(np.dot(centered_embed[r], emp_out)) + (0.08 if r in in_seeds_set else 0.0),
            k=8,
            max_per_ch=2,
        )
        # 2. Output Promise Echoes (from out_branch, preferring strong Output affinity)
        out_picks = pick_top_diverse(
            [r for r in tsk_pool_candidates if r in out_set],
            lambda r: float(np.dot(centered_embed[r], emp_out)) - 0.25 * float(np.dot(centered_embed[r], emp_in)) + (0.08 if r in out_seeds_set else 0.0),
            k=8,
            max_per_ch=2,
        )
        # 3. Hidden Geodesic Bridge (from full pool, highest balance between Input, Output & Hidden bridge)
        br_picks = pick_top_diverse(
            tsk_pool_candidates,
            lambda r: float(np.dot(centered_embed[r], bridge_pole)) + 0.35 * min(float(np.dot(centered_embed[r], emp_in)), float(np.dot(centered_embed[r], emp_out))),
            k=8,
            max_per_ch=2,
        )

        # 4. Whole-Bible Pure Model-Inferred Unlinked Gems (ZERO direct TSK edge to Beatitude or its 1-hop pool!)
        excluded_for_inference = set(pool_refs) | root_nbr_set | BEATITUDE_REFS_SET | chosen_ids
        # Exclude exact Matthew 5 chapter so discoveries truly come from ELSEWHERE in the Bible!
        scores_in_all = cen_mat @ emp_in
        scores_br_all = cen_mat @ bridge_pole
        scores_out_all = cen_mat @ emp_out
        # Combined thematic resonance score highlighting verses that illuminate the Beatitude bridge & poles
        combined_gem_score = 0.50 * scores_br_all + 0.25 * np.maximum(scores_in_all, scores_out_all) + 0.25 * np.minimum(scores_in_all, scores_out_all)

        top_global_idx = np.argpartition(combined_gem_score, -250)[-250:]
        top_global_idx = top_global_idx[np.argsort(-combined_gem_score[top_global_idx])]

        inferred_picks: List[str] = []
        inf_ch_counts: Dict[str, int] = {}
        inf_ot_count = 0
        inf_nt_count = 0
        for idx in top_global_idx:
            ref = all_refs[int(idx)]
            if ref in excluded_for_inference or chapter_key(ref) == "Matt.5":
                continue
            # Ensure genuinely NO direct TSK edge to the Beatitude root
            if t.verse_ref in G_undir and G_undir.has_edge(t.verse_ref, ref):
                continue
            ck = chapter_key(ref)
            if inf_ch_counts.get(ck, 0) >= 1:
                continue
            # Encourage balanced OT + NT representation (at most 5 from one testament out of 8)
            is_ot = book_key(ref) in OT_BOOKS
            if is_ot and inf_ot_count >= 5:
                continue
            if not is_ot and inf_nt_count >= 5:
                continue
            inferred_picks.append(ref)
            chosen_ids.add(ref)
            inf_ch_counts[ck] = 1
            if is_ot:
                inf_ot_count += 1
            else:
                inf_nt_count += 1
            if len(inferred_picks) >= 8:
                break

        supporting = []
        for r in in_picks:
            supporting.append(make_support_item(r, "input", "seed" if r in in_seeds_set else "tsk"))
        for r in br_picks:
            supporting.append(make_support_item(r, "bridge", "seed" if (r in in_seeds_set or r in out_seeds_set) else "tsk"))
        for r in out_picks:
            supporting.append(make_support_item(r, "output", "seed" if r in out_seeds_set else "tsk"))
        for r in inferred_picks:
            supporting.append(make_support_item(r, "inferred", "inferred"))

        for s in supporting:
            primary_verse_set.add(s["id"])

        in_lbl, out_lbl = BEATITUDE_SHORT_LABELS[t.index]
        notes = BEATITUDE_STUDY_NOTES[t.index]
        beatitude_entries.append({
            "index": t.index,
            "verse_ref": t.verse_ref,
            "pretty_ref": pretty_ref(t.verse_ref),
            "verse_text": verses[t.verse_ref],
            "input_label": in_lbl,
            "output_label": out_lbl,
            "input_concept": t.input_concept,
            "hidden_concepts": t.hidden_concepts,
            "output_concept": t.output_concept,
            "regime": notes["regime"],
            "study_insight": notes["insight"],
            "supporting": supporting,
        })

    print(f"[4/5] Building recursive verse-to-verse graph for {len(primary_verse_set):,} primary verses across the full Bible...")
    # Level 1 expansion: for every primary verse, find 3 top TSK neighbors + 3 top whole-Bible cross-book semantic echoes!
    level1_links: Dict[str, List[Dict]] = {}
    all_universe_refs: Set[str] = set(primary_verse_set)

    # Batch compute similarity of all primary verses against all 31,102 KJV verses!
    primary_sorted = sorted(primary_verse_set)
    p_indices = np.array([ref_to_global[r] for r in primary_sorted])
    p_mat = cen_mat[p_indices]  # (P, 384)
    sim_p_to_all = p_mat @ cen_mat.T  # (P, 31102) — fast matrix multiply (~50ms!)

    for pi, u in enumerate(primary_sorted):
        u_book = book_key(u)
        u_ch = chapter_key(u)
        sims = sim_p_to_all[pi]

        # 3 top TSK cross-references (preferring strong votes + strong semantic similarity)
        tsk_items: List[Dict] = []
        used_nbrs: Set[str] = {u}
        if u in G_undir:
            cand = []
            for v, attr in G_undir[u].items():
                if v == u or v not in ref_to_global:
                    continue
                votes = int(attr.get("weight", 1))
                sim_uv = float(sims[ref_to_global[v]])
                # Combine historical TSK authority with semantic resonance
                score = np.log1p(votes) * 0.45 + sim_uv * 1.1
                cand.append((score, votes, sim_uv, v))
            cand.sort(key=lambda x: (-x[0], x[3]))
            seen_ch: Set[str] = {u_ch}
            for _, votes, sim_uv, v in cand:
                if chapter_key(v) in seen_ch and len(cand) > 6:
                    continue
                tsk_items.append({
                    "id": v,
                    "kind": "tsk",
                    "votes": votes,
                    "sim": round(sim_uv, 4),
                })
                used_nbrs.add(v)
                seen_ch.add(chapter_key(v))
                all_universe_refs.add(v)
                if len(tsk_items) >= 4:
                    break

        # 4 top whole-Bible cross-book semantic echoes (NO direct TSK edge!)
        top_idx = np.argpartition(sims, -80)[-80:]
        top_idx = top_idx[np.argsort(-sims[top_idx])]
        sem_items: List[Dict] = []
        seen_books: Set[str] = {u_book}
        for gi in top_idx:
            v = all_refs[int(gi)]
            if v in used_nbrs:
                continue
            if u in G_undir and G_undir.has_edge(u, v):
                continue
            if book_key(v) in seen_books:
                continue
            sem_items.append({
                "id": v,
                "kind": "inferred",
                "votes": 0,
                "sim": round(float(sims[int(gi)]), 4),
            })
            used_nbrs.add(v)
            seen_books.add(book_key(v))
            all_universe_refs.add(v)
            if len(sem_items) >= 4:
                break

        level1_links[u] = tsk_items + sem_items

    # Level 2 closure: for every secondary verse in all_universe_refs \ primary_verse_set,
    # compute 6 supporting neighbors WITHIN all_universe_refs (TSK + semantic) so users can hop endlessly without dead ends!
    secondary_sorted = sorted(all_universe_refs - primary_verse_set)
    universe_sorted = sorted(all_universe_refs)
    u_to_local = {r: i for i, r in enumerate(universe_sorted)}
    u_mat = cen_mat[np.array([ref_to_global[r] for r in universe_sorted])]

    sec_indices = np.array([u_to_local[r] for r in secondary_sorted])
    sim_sec_to_u = u_mat[sec_indices] @ u_mat.T  # (S, U)

    print(f"[5/5] Closing recursive links for {len(secondary_sorted):,} secondary verses (total study universe: {len(universe_sorted):,} verses)...")
    for si, u in enumerate(secondary_sorted):
        u_book = book_key(u)
        sims = sim_sec_to_u[si]
        links: List[Dict] = []
        used: Set[str] = {u}

        # Up to 3 TSK links inside universe
        if u in G_undir:
            tsk_c = []
            for v, attr in G_undir[u].items():
                if v != u and v in u_to_local:
                    votes = int(attr.get("weight", 1))
                    sim_uv = float(sims[u_to_local[v]])
                    tsk_c.append((np.log1p(votes) * 0.45 + sim_uv, votes, sim_uv, v))
            tsk_c.sort(key=lambda x: (-x[0], x[3]))
            for _, votes, sim_uv, v in tsk_c[:3]:
                links.append({"id": v, "kind": "tsk", "votes": votes, "sim": round(sim_uv, 4)})
                used.add(v)

        # Fill remaining up to 6 with highest cross-book semantic neighbors inside universe
        top_local = np.argsort(-sims)[:40]
        seen_books: Set[str] = {u_book}
        for li in top_local:
            v = universe_sorted[int(li)]
            if v in used or book_key(v) in seen_books:
                continue
            links.append({"id": v, "kind": "inferred", "votes": 0, "sim": round(float(sims[int(li)]), 4)})
            used.add(v)
            seen_books.add(book_key(v))
            if len(links) >= 6:
                break

        level1_links[u] = links

    # Build compact verse dictionary (id -> [pretty_ref, testament, text, links])
    # Also precompute each universe verse's closest Beatitude index (1..10) so visitors see which Beatitude resonates most!
    bridge_matrix = np.vstack([beatitude_poles[i][1] for i in range(1, 11)])  # (10, 384)
    u_beat_sims = u_mat @ bridge_matrix.T  # (U, 10)

    verses_catalog: Dict[str, Dict] = {}
    for ui, ref in enumerate(universe_sorted):
        best_b = int(np.argmax(u_beat_sims[ui])) + 1
        verses_catalog[ref] = {
            "p": pretty_ref(ref),
            "t": "OT" if book_key(ref) in OT_BOOKS else "NT",
            "tx": verses[ref],
            "b": best_b,
            "links": level1_links.get(ref, []),
        }

    payload = {
        "metadata": {
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "kjv_searched_verses": len(all_refs),
            "study_universe_verses": len(universe_sorted),
            "primary_beatitude_supports": len(primary_verse_set) - 10,
            "model_name": "sentence-transformers/all-MiniLM-L6-v2",
            "centering": "full_31102_kjv_mean_centered",
        },
        "beatitudes": beatitude_entries,
        "verses": verses_catalog,
    }

    OUTPUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    # Compact JSON (no indentation) to keep GitHub Pages payload ultra-fast!
    OUTPUT_JSON.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    size_kb = OUTPUT_JSON.stat().st_size / 1024.0
    print(f"\nSaved interactive study studio graph to {OUTPUT_JSON} ({size_kb:.1f} KB)")

    # Print sample discoveries so we can quality-check the biblical richness!
    print("\n=== SAMPLE MODEL-INFERRED UNLINKED GEMS (NO DIRECT TSK EDGE!) ===")
    for b in beatitude_entries[:4]:
        gems = [s for s in b["supporting"] if s["channel"] == "inferred"][:3]
        print(f"\n{b['pretty_ref']} ({b['input_label']} -> {b['output_label']}):")
        for g in gems:
            v = verses_catalog[g["id"]]
            print(f"  * {v['p']} [{v['t']}] (bridge={g['sim_bridge']:+.3f}) — {v['tx'][:100]}")


if __name__ == "__main__":
    main()
