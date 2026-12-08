#!/usr/bin/env python3
"""
Hardened 2026 Empirical Benchmark Suite for:
  "Contextual Branching & Triadic Fuzzy C-Means on Matthew 5:3-12 (2013 -> 2026)"

Preserves prog.py untouched as the initial 2026 prototype and runs a fully
deterministic, statistically hardened experimental suite covering:
  1. Deterministic Baseline (prog.py exact math with sorted refs) vs. 2013 Paper
  2. Anisotropy Audit & Corpus Mean-Centering (Ethayarajh, 2019)
  3. Matched-Size TSK-Topology Permutation Null Tests (centroid-vs-centroid)
  4. Case 1 Seeding Sensitivity Audit (exact 2013 PDF vs. prog.py vs. 4+4 vs. zero-seed)
  5. Triadic Ablation (c=2 vs. c=3 vs. shuffled-hidden control; V_PC*, V_PE*, V_XB, Silhouette, Geodesic Bridge)
  6. Multi-Hop Contextual Branching Decay (k in {0, 1, 2, 3}, directed & undirected)
  7. Convergence Trajectory & Interactive 2D Semantic + Graph Payload for Matt. 5:3

Exports all verified outputs to docs/data/results.json.
"""

from __future__ import annotations

import json
import math
import platform
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set, Tuple

import networkx as nx
import numpy as np
import requests
import scipy
import sentence_transformers
import sklearn
import torch
from scipy import stats
from scipy.spatial.distance import cdist
from sentence_transformers import SentenceTransformer
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score

from prog import (
    BEATITUDE_TRIADS,
    CACHE_DIR,
    KJV_BOOK_BASE_URL,
    OSIS_TO_KJV_BOOK,
    BeatitudeTriad,
    expand_context_branch,
    fuzzy_c_means,
    load_cross_reference_graph,
)

OUTPUT_JSON = Path(__file__).parent / "docs" / "data" / "results.json"

OT_BOOKS = {
    "Gen", "Exod", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth",
    "1Sam", "2Sam", "1Kgs", "2Kgs", "1Chr", "2Chr", "Ezra", "Neh",
    "Esth", "Job", "Ps", "Prov", "Eccl", "Song", "Isa", "Jer",
    "Lam", "Ezek", "Dan", "Hos", "Joel", "Amos", "Obad", "Jonah",
    "Mic", "Nah", "Hab", "Zeph", "Hag", "Zech", "Mal",
}

# Exact references printed in Figure on p. 614 of Rajkumar et al. (2013)
EXACT_2013_PDF_CASE1_INPUT = [
    "Ps.9.18", "Ps.10.2", "Ps.14.6", "Ps.18.27", "Ps.34.6",
    "Ps.69.33", "Ps.72.15", "Ps.113.7", "Ps.140.12",
    "Prov.18.23", "Prov.31.20", "Job.5.15", "Job.24.5",
    "Job.36.15", "Jas.2.5", "1Sam.2.8", "Eccl.9.15",
]
EXACT_2013_PDF_CASE1_OUTPUT = [
    "Matt.12.28", "Matt.19.24", "Matt.21.43", "Matt.21.31", "Matt.6.10",
    "Mark.1.15", "Mark.4.11", "Mark.4.17", "Mark.4.26", "Mark.9.1",
    "Mark.14.25", "Luke.4.42",
]

# Standardized 4+4 Case 1 seeds for fair size comparison with Cases 2-10
UNIFIED_4PLUS4_CASE1_INPUT = ["Ps.34.6", "Ps.18.27", "Jas.2.5", "Prov.18.23"]
UNIFIED_4PLUS4_CASE1_OUTPUT = ["Matt.12.28", "Matt.6.10", "Mark.1.15", "Luke.4.43"]

BEATITUDE_SHORT_LABELS = {
    1: ("Poor in Spirit", "Kingdom of Heaven"),
    2: ("Those Who Mourn", "Will Be Comforted"),
    3: ("The Meek", "Inherit the Earth"),
    4: ("Hunger for Righteousness", "Will Be Filled"),
    5: ("The Merciful", "Shown Mercy"),
    6: ("Pure in Heart", "Will See God"),
    7: ("Peacemakers", "Children of God"),
    8: ("Persecuted for Righteousness", "Kingdom of Heaven"),
    9: ("Reviled & Slandered", "Blessed Vindication"),
    10: ("Rejoice With the Prophets", "Great Reward in Heaven"),
}


def fetch_all_kjv_verses() -> Dict[str, str]:
    """Loads all 66 public-domain KJV books (fetching the few uncached books once)."""
    books_dir = CACHE_DIR / "kjv_books"
    books_dir.mkdir(parents=True, exist_ok=True)
    verses: Dict[str, str] = {}

    for osis_book in sorted(OSIS_TO_KJV_BOOK.keys()):
        kjv_name = OSIS_TO_KJV_BOOK[osis_book]
        book_file = books_dir / f"{kjv_name}.json"
        if not book_file.exists():
            url = KJV_BOOK_BASE_URL.format(book=kjv_name)
            r = requests.get(url, timeout=20)
            if r.status_code == 200:
                book_file.write_bytes(r.content)
            else:
                continue

        data = json.loads(book_file.read_text(encoding="utf-8"))
        for ch_obj in data.get("chapters", []):
            ch_num = ch_obj["chapter"]
            for v_obj in ch_obj.get("verses", []):
                v_num = v_obj["verse"]
                osis_id = f"{osis_book}.{ch_num}.{v_num}"
                verses[osis_id] = v_obj["text"]
    return verses


def expand_multihop(
    G: nx.Graph,
    root_refs: Sequence[str],
    hops: int,
    max_neighbors_per_node: int = 5,
    max_total_nodes: int = 260,
) -> Tuple[List[str], int]:
    """
    Deterministic weighted BFS expansion up to `hops` hops.
    Returns (sorted_capped_refs, uncapped_discovered_count).
    """
    visited: Set[str] = set(root_refs)
    frontier: List[str] = sorted(set(root_refs))
    ordered: List[str] = list(frontier)

    for _ in range(hops):
        next_candidates: Dict[str, int] = {}
        for ref in frontier:
            if ref not in G:
                continue
            nbrs = sorted(
                G[ref].items(),
                key=lambda kv: (-kv[1].get("weight", 1), kv[0]),
            )[:max_neighbors_per_node]
            for n, attr in nbrs:
                if n not in visited:
                    w = attr.get("weight", 1)
                    if n not in next_candidates or w > next_candidates[n]:
                        next_candidates[n] = w
        sorted_new = [
            n for n, _ in sorted(next_candidates.items(), key=lambda kv: (-kv[1], kv[0]))
        ]
        for n in sorted_new:
            visited.add(n)
            ordered.append(n)
        frontier = sorted_new
        if len(ordered) >= max_total_nodes:
            break

    uncapped = len(ordered)
    return sorted(ordered[:max_total_nodes]), uncapped


def normalize_vec(v: np.ndarray) -> np.ndarray:
    norm = float(np.linalg.norm(v))
    return v / max(norm, 1e-12)


def center_vec(v: np.ndarray, mean_vec: np.ndarray) -> np.ndarray:
    return normalize_vec(v - mean_vec)


def fcm_with_trace(
    X: np.ndarray,
    n_clusters: int,
    m: float = 1.6,
    max_iter: int = 200,
    tol: float = 1e-6,
    init_centers: Optional[np.ndarray] = None,
    seed: int = 42,
) -> Tuple[np.ndarray, np.ndarray, List[Dict[str, float]]]:
    """
    Exact spherical cosine Fuzzy C-Means returning per-iteration objective & delta trace.
    """
    rng = np.random.default_rng(seed)
    n_samples = X.shape[0]
    power = 2.0 / (m - 1.0)

    if init_centers is not None:
        centers = init_centers.copy()
        dist = np.maximum(cdist(X, centers, metric="cosine"), 1e-12)
        inv_ratio = (dist[:, :, None] / dist[:, None, :]) ** power
        W = 1.0 / np.sum(inv_ratio, axis=2)
    else:
        W = rng.dirichlet(np.ones(n_clusters), size=n_samples)
        centers = np.zeros((n_clusters, X.shape[1]))

    trace: List[Dict[str, float]] = []
    for it in range(1, max_iter + 1):
        W_m = W ** m
        centers = (W_m.T @ X) / np.sum(W_m, axis=0)[:, None]
        norms = np.linalg.norm(centers, axis=1, keepdims=True)
        centers = centers / np.maximum(norms, 1e-12)

        dist = np.maximum(cdist(X, centers, metric="cosine"), 1e-12)
        ratio = (dist[:, :, None] / dist[:, None, :]) ** power
        W_new = 1.0 / np.sum(ratio, axis=2)

        delta = float(np.linalg.norm(W_new - W, ord="fro"))
        jm = float(np.sum((W_new ** m) * (dist ** 2)))
        trace.append({
            "iter": it,
            "delta_fro": delta,
            "objective_jm": jm,
            "W": W_new.copy(),
            "centers": centers.copy(),
        })
        W = W_new
        if delta < tol:
            break

    return centers, W, trace


def compute_validity_indices(
    X: np.ndarray, centers: np.ndarray, W: np.ndarray, m: float = 1.6
) -> Dict[str, float]:
    """
    Formal fuzzy cluster validity indices:
      - V_PC & normalized V_PC* in [0, 1] (higher = crisper)
      - V_PE & normalized V_PE* in [0, 1] (lower = crisper)
      - Xie-Beni V_XB (lower = tighter & better separated)
      - Cosine Silhouette on argmax hard clusters (higher = better separated)
    """
    n, c = W.shape
    v_pc = float(np.sum(W ** 2) / n)
    v_pc_norm = float((c * v_pc - 1.0) / (c - 1.0)) if c > 1 else 0.0

    w_safe = np.clip(W, 1e-12, 1.0)
    v_pe = float(-np.sum(w_safe * np.log(w_safe)) / n)
    v_pe_norm = float(v_pe / math.log(c)) if c > 1 else 0.0

    dist = np.maximum(cdist(X, centers, metric="cosine"), 1e-12)
    numerator = float(np.sum((W ** m) * (dist ** 2)))
    c_dist = cdist(centers, centers, metric="cosine")
    np.fill_diagonal(c_dist, np.inf)
    min_center_dist_sq = float(np.min(c_dist) ** 2)
    v_xb = float(numerator / (n * max(min_center_dist_sq, 1e-12)))

    hard_labels = np.argmax(W, axis=1)
    n_unique = len(np.unique(hard_labels))
    if n_unique >= 2 and n_unique < n:
        sil = float(silhouette_score(X, hard_labels, metric="cosine"))
    else:
        sil = 0.0

    return {
        "v_pc": v_pc,
        "v_pc_norm": v_pc_norm,
        "v_pe": v_pe,
        "v_pe_norm": v_pe_norm,
        "v_xb": v_xb,
        "silhouette": sil,
        "active_clusters": int(n_unique),
    }


def branch_centroid(refs: Sequence[str], vec_map: Dict[str, np.ndarray]) -> np.ndarray:
    vecs = np.vstack([vec_map[r] for r in refs if r in vec_map])
    return normalize_vec(np.mean(vecs, axis=0))


def branch_cohesion(refs: Sequence[str], vec_map: Dict[str, np.ndarray]) -> float:
    """Mean cosine similarity of branch verses to their own branch centroid."""
    vecs = np.vstack([vec_map[r] for r in refs if r in vec_map])
    if len(vecs) == 0:
        return 0.0
    c = normalize_vec(np.mean(vecs, axis=0))
    return float(np.mean(vecs @ c))


def sample_random_tsk_branch_centroid(
    G: nx.Graph,
    candidate_nodes: Sequence[str],
    n_seeds: int,
    max_neighbors_per_seed: int,
    target_size: int,
    vec_map: Dict[str, np.ndarray],
    rng: np.random.Generator,
    hops: int = 1,
) -> Optional[np.ndarray]:
    """
    Draws a matched-topology random branch in TSK:
    picks `n_seeds` random graph nodes, expands `hops` hops, takes up to `target_size`
    valid embedded nodes, and returns their normalized centroid.
    """
    seeds = rng.choice(candidate_nodes, size=min(n_seeds, len(candidate_nodes)), replace=False).tolist()
    if hops == 0:
        refs = [r for r in seeds if r in vec_map]
    elif hops == 1:
        refs = [r for r in expand_context_branch(G, seeds, max_neighbors_per_seed=max_neighbors_per_seed) if r in vec_map]
    else:
        refs, _ = expand_multihop(G, seeds, hops=hops, max_neighbors_per_node=max_neighbors_per_seed, max_total_nodes=max(target_size, 60))
        refs = [r for r in refs if r in vec_map]

    if len(refs) == 0:
        return None
    if len(refs) > target_size:
        idx = rng.choice(len(refs), size=target_size, replace=False)
        refs = [refs[i] for i in idx]
    vecs = np.vstack([vec_map[r] for r in refs])
    return normalize_vec(np.mean(vecs, axis=0))


def main() -> None:
    print("[1/6] Loading TSK cross-reference graph & full 66-book KJV corpus...")
    G_dir = load_cross_reference_graph()
    G_undir = G_dir.to_undirected()
    # Preserve max weight on undirected edges
    for u, v, d in G_dir.edges(data=True):
        w = d.get("weight", 1)
        if G_undir.has_edge(u, v):
            G_undir[u][v]["weight"] = max(G_undir[u][v].get("weight", 1), w)
        else:
            G_undir.add_edge(u, v, weight=w)

    verses = fetch_all_kjv_verses()
    print(f"      TSK Directed: {G_dir.number_of_nodes():,} nodes, {G_dir.number_of_edges():,} edges")
    print(f"      TSK Undirected: {G_undir.number_of_nodes():,} nodes, {G_undir.number_of_edges():,} edges")
    print(f"      Full KJV Corpus: {len(verses):,} verses across 66 books")

    # Collect all references needed across ALL experiments + stratified corpus sample
    needed_refs: Set[str] = set()

    # Baseline + exact 2013 + unified 4+4 + zero-seed
    for t in BEATITUDE_TRIADS:
        needed_refs.update(expand_context_branch(G_dir, t.seed_input_refs, 6))
        needed_refs.update(expand_context_branch(G_dir, t.seed_output_refs, 6))
        needed_refs.update(expand_context_branch(G_dir, [t.verse_ref], 15))

    needed_refs.update(expand_context_branch(G_dir, EXACT_2013_PDF_CASE1_INPUT, 6))
    needed_refs.update(expand_context_branch(G_dir, EXACT_2013_PDF_CASE1_OUTPUT, 6))
    needed_refs.update(expand_context_branch(G_dir, UNIFIED_4PLUS4_CASE1_INPUT, 6))
    needed_refs.update(expand_context_branch(G_dir, UNIFIED_4PLUS4_CASE1_OUTPUT, 6))
    needed_refs.update(expand_context_branch(G_dir, ["Matt.5.3"], 30))

    # Multi-hop k=0..3 (directed & undirected)
    for G_cur in (G_dir, G_undir):
        for t in BEATITUDE_TRIADS:
            for k in (0, 1, 2, 3):
                in_r, _ = expand_multihop(G_cur, t.seed_input_refs, hops=k, max_neighbors_per_node=5, max_total_nodes=180)
                out_r, _ = expand_multihop(G_cur, t.seed_output_refs, hops=k, max_neighbors_per_node=5, max_total_nodes=180)
                root_r, _ = expand_multihop(G_cur, [t.verse_ref], hops=min(k, 2), max_neighbors_per_node=8, max_total_nodes=80)
                needed_refs.update(in_r)
                needed_refs.update(out_r)
                needed_refs.update(root_r)

    # Stratified random sample of 1,500 TSK-connected KJV verses for anisotropy mean + matched-topology null
    all_valid_graph_nodes = sorted(n for n in G_dir.nodes() if n in verses)
    rng_global = np.random.default_rng(2013)
    corpus_sample_refs = sorted(
        rng_global.choice(all_valid_graph_nodes, size=1500, replace=False).tolist()
    )
    needed_refs.update(corpus_sample_refs)

    # Also pre-expand 1-hop neighbors for a pool of 450 random null-test seeds so matched-topology null has real TSK branches
    null_seed_pool = sorted(
        rng_global.choice(all_valid_graph_nodes, size=450, replace=False).tolist()
    )
    for s in null_seed_pool:
        needed_refs.update(expand_context_branch(G_dir, [s], max_neighbors_per_seed=6))
        r2, _ = expand_multihop(G_dir, [s], hops=2, max_neighbors_per_node=5, max_total_nodes=60)
        needed_refs.update(r2)

    # Deterministic prog.py exact baseline subset (same 300 random baseline refs as prog.py)
    rng_prog = np.random.default_rng(2013)
    all_nodes_sorted = sorted(G_dir.nodes())
    prog_random_refs = sorted(
        rng_prog.choice(all_nodes_sorted, size=min(300, len(all_nodes_sorted)), replace=False).tolist()
    )
    needed_refs.update(prog_random_refs)

    valid_refs = sorted(r for r in needed_refs if r in verses)
    print(f"[2/6] Encoding {len(valid_refs):,} unique KJV verses & 30 concept anchors (all-MiniLM-L6-v2)...")
    model = SentenceTransformer("all-MiniLM-L6-v2")
    verse_vecs = model.encode(
        [verses[r] for r in valid_refs],
        normalize_embeddings=True,
        batch_size=128,
        show_progress_bar=False,
    )
    raw_embed: Dict[str, np.ndarray] = {r: verse_vecs[i] for i, r in enumerate(valid_refs)}

    # Anisotropy audit & corpus mean vector (Ethayarajh, 2019)
    sample_mat = np.vstack([raw_embed[r] for r in corpus_sample_refs])
    mu_kjv = np.mean(sample_mat, axis=0)
    mu_kjv_norm = float(np.linalg.norm(mu_kjv))

    centered_embed: Dict[str, np.ndarray] = {
        r: center_vec(v, mu_kjv) for r, v in raw_embed.items()
    }

    # Measure raw vs. centered random single-verse & random centroid anisotropy
    rng_aniso = np.random.default_rng(2026)
    idx_a = rng_aniso.integers(0, len(corpus_sample_refs), size=2000)
    idx_b = rng_aniso.integers(0, len(corpus_sample_refs), size=2000)
    mask_diff = idx_a != idx_b
    idx_a, idx_b = idx_a[mask_diff], idx_b[mask_diff]
    raw_pair_sims = np.sum(sample_mat[idx_a] * sample_mat[idx_b], axis=1)
    sample_mat_c = np.vstack([centered_embed[r] for r in corpus_sample_refs])
    cen_pair_sims = np.sum(sample_mat_c[idx_a] * sample_mat_c[idx_b], axis=1)

    # Also measure random 30-verse centroid-vs-centroid cosine similarity (raw vs. centered)
    raw_c30_sims, cen_c30_sims = [], []
    for _ in range(500):
        i1 = rng_aniso.choice(len(corpus_sample_refs), size=30, replace=False)
        i2 = rng_aniso.choice(len(corpus_sample_refs), size=30, replace=False)
        raw_c30_sims.append(float(np.dot(normalize_vec(sample_mat[i1].mean(0)), normalize_vec(sample_mat[i2].mean(0)))))
        cen_c30_sims.append(float(np.dot(normalize_vec(sample_mat_c[i1].mean(0)), normalize_vec(sample_mat_c[i2].mean(0)))))

    anisotropy_report = {
        "n_corpus_sample": len(corpus_sample_refs),
        "corpus_mean_norm": round(mu_kjv_norm, 5),
        "raw_single_verse_cos_mean": round(float(np.mean(raw_pair_sims)), 5),
        "raw_single_verse_cos_std": round(float(np.std(raw_pair_sims)), 5),
        "centered_single_verse_cos_mean": round(float(np.mean(cen_pair_sims)), 5),
        "centered_single_verse_cos_std": round(float(np.std(cen_pair_sims)), 5),
        "raw_random_30verse_centroid_cos_mean": round(float(np.mean(raw_c30_sims)), 5),
        "raw_random_30verse_centroid_cos_std": round(float(np.std(raw_c30_sims)), 5),
        "centered_random_30verse_centroid_cos_mean": round(float(np.mean(cen_c30_sims)), 5),
        "centered_random_30verse_centroid_cos_std": round(float(np.std(cen_c30_sims)), 5),
    }
    print(
        f"      Anisotropy Audit: raw random pair cos={anisotropy_report['raw_single_verse_cos_mean']:.4f}, "
        f"raw 30-verse centroid cos={anisotropy_report['raw_random_30verse_centroid_cos_mean']:.4f} "
        f"-> centered 30-verse centroid cos={anisotropy_report['centered_random_30verse_centroid_cos_mean']:.4f}"
    )

    # Encode anchors (raw + centered against anchor mean & KJV mean)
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
    raw_anchors = {k: a_vecs[i] for i, k in enumerate(a_keys)}
    mu_anchor = np.mean(a_vecs, axis=0)
    # Center anchors using their own modern-English domain mean so KJV-centered verses
    # and anchor-centered theological concepts both live on isotropic unit spheres
    centered_anchors = {k: center_vec(v, mu_anchor) for k, v in raw_anchors.items()}

    # ------------------------------------------------------------------
    # [3/6] Experiment A: Hardened 2026 Benchmark across Matthew 5:3-12
    # ------------------------------------------------------------------
    print("[3/6] Running Experiment A: Hardened 2026 Benchmark & Matched-Topology Null Tests...")
    N_NULL = 500
    beatitude_results = []
    case1_convergence_trace = []

    for t in BEATITUDE_TRIADS:
        in_branch = [r for r in expand_context_branch(G_dir, t.seed_input_refs, 6) if r in raw_embed]
        out_branch = [r for r in expand_context_branch(G_dir, t.seed_output_refs, 6) if r in raw_embed]
        root_branch = [r for r in expand_context_branch(G_dir, [t.verse_ref], 15) if r in raw_embed]
        pool_refs = list(dict.fromkeys(in_branch + root_branch + out_branch))
        ref_to_idx = {r: i for i, r in enumerate(pool_refs)}
        in_idx = [ref_to_idx[r] for r in in_branch]
        out_idx = [ref_to_idx[r] for r in out_branch]

        # 1) Raw FCM (exact prog.py math, deterministic)
        X_raw = np.vstack([raw_embed[r] for r in pool_refs])
        init_raw = np.vstack([
            raw_anchors[f"in_{t.index}"],
            raw_anchors[f"hid_{t.index}"],
            raw_anchors[f"out_{t.index}"],
        ])
        c_raw, W_raw, trace_raw = fcm_with_trace(X_raw, n_clusters=3, m=1.6, init_centers=init_raw)

        in_score_raw = min(1.0, float(np.mean(W_raw[in_idx, 0] + 0.5 * W_raw[in_idx, 1])))
        out_score_raw = min(1.0, float(np.mean(W_raw[out_idx, 2] + 0.5 * W_raw[out_idx, 1])))
        c_hid_raw = raw_anchors[f"hid_{t.index}"]
        sim_in_hid_raw = float(np.dot(c_raw[0], c_hid_raw))
        sim_out_hid_raw = float(np.dot(c_raw[2], c_hid_raw))
        sim_in_out_raw = float(np.dot(c_raw[0], c_raw[2]))
        hid_score_raw = float(np.clip((sim_in_hid_raw + sim_out_hid_raw + sim_in_out_raw) / 3.0, 0.0, 1.0))
        mean_raw = (in_score_raw + out_score_raw + hid_score_raw) / 3.0

        # Converged hidden centroid diagnostics (raw)
        conv_hid_align_raw = float(np.dot(c_raw[1], c_hid_raw))
        branch_margin_raw = 0.5 * (
            float(np.mean(W_raw[in_idx, 0] - W_raw[in_idx, 2]))
            + float(np.mean(W_raw[out_idx, 2] - W_raw[out_idx, 0]))
        )

        # 2) Centered (anisotropy-corrected) FCM
        X_cen = np.vstack([centered_embed[r] for r in pool_refs])
        init_cen = np.vstack([
            centered_anchors[f"in_{t.index}"],
            centered_anchors[f"hid_{t.index}"],
            centered_anchors[f"out_{t.index}"],
        ])
        c_cen, W_cen, trace_cen = fcm_with_trace(X_cen, n_clusters=3, m=1.6, init_centers=init_cen)

        in_score_cen = min(1.0, float(np.mean(W_cen[in_idx, 0] + 0.5 * W_cen[in_idx, 1])))
        out_score_cen = min(1.0, float(np.mean(W_cen[out_idx, 2] + 0.5 * W_cen[out_idx, 1])))
        c_hid_cen = centered_anchors[f"hid_{t.index}"]
        conv_hid_align_cen = float(np.dot(c_cen[1], c_hid_cen))
        branch_margin_cen = 0.5 * (
            float(np.mean(W_cen[in_idx, 0] - W_cen[in_idx, 2]))
            + float(np.mean(W_cen[out_idx, 2] - W_cen[out_idx, 0]))
        )

        # Empirical branch centroids (purely corpus-driven, no anchor text bias!)
        emp_in_raw = branch_centroid(in_branch, raw_embed)
        emp_out_raw = branch_centroid(out_branch, raw_embed)
        emp_io_sim_raw = float(np.dot(emp_in_raw, emp_out_raw))

        emp_in_cen = branch_centroid(in_branch, centered_embed)
        emp_out_cen = branch_centroid(out_branch, centered_embed)
        emp_io_sim_cen = float(np.dot(emp_in_cen, emp_out_cen))

        # Geodesic midpoint bridge test (does THIS Beatitude's hidden concept sit closer to
        # the midpoint between empirical Input & Output centroids than the OTHER 9 hidden concepts?)
        mid_cen = normalize_vec(emp_in_cen + emp_out_cen)
        true_bridge_sim = float(np.dot(c_hid_cen, mid_cen))
        other_bridge_sims = [
            float(np.dot(centered_anchors[f"hid_{other.index}"], mid_cen))
            for other in BEATITUDE_TRIADS if other.index != t.index
        ]
        other_bridge_mean = float(np.mean(other_bridge_sims))
        bridge_margin = true_bridge_sim - other_bridge_mean
        bridge_rank = 1 + sum(1 for s in other_bridge_sims if s > true_bridge_sim)

        # 3) Null tests:
        #   (a) Naive single-verse null (reproducing prog.py's exact test deterministically)
        rng_null = np.random.default_rng(t.index * 101)
        naive_null = []
        for _ in range(N_NULL):
            s_idx = rng_null.choice(len(corpus_sample_refs), size=2, replace=False)
            naive_null.append(float(np.dot(sample_mat[s_idx[0]], sample_mat[s_idx[1]])))
        z_naive = (sim_in_out_raw - float(np.mean(naive_null))) / (float(np.std(naive_null)) + 1e-9)

        #   (b) Matched-size TSK-topology centroid null (raw & centered)
        matched_null_raw = []
        matched_null_cen = []
        n_in_seeds = len(t.seed_input_refs)
        n_out_seeds = len(t.seed_output_refs)
        for _ in range(N_NULL):
            c1_r = sample_random_tsk_branch_centroid(
                G_dir, null_seed_pool, n_in_seeds, 6, len(in_branch), raw_embed, rng_null, hops=1
            )
            c2_r = sample_random_tsk_branch_centroid(
                G_dir, null_seed_pool, n_out_seeds, 6, len(out_branch), raw_embed, rng_null, hops=1
            )
            if c1_r is not None and c2_r is not None:
                matched_null_raw.append(float(np.dot(c1_r, c2_r)))

            c1_c = sample_random_tsk_branch_centroid(
                G_dir, null_seed_pool, n_in_seeds, 6, len(in_branch), centered_embed, rng_null, hops=1
            )
            c2_c = sample_random_tsk_branch_centroid(
                G_dir, null_seed_pool, n_out_seeds, 6, len(out_branch), centered_embed, rng_null, hops=1
            )
            if c1_c is not None and c2_c is not None:
                matched_null_cen.append(float(np.dot(c1_c, c2_c)))

        z_matched_raw = (emp_io_sim_raw - float(np.mean(matched_null_raw))) / (float(np.std(matched_null_raw)) + 1e-9)
        p_matched_raw = (1 + sum(1 for v in matched_null_raw if v >= emp_io_sim_raw)) / (len(matched_null_raw) + 1)

        z_matched_cen = (emp_io_sim_cen - float(np.mean(matched_null_cen))) / (float(np.std(matched_null_cen)) + 1e-9)
        p_matched_cen = (1 + sum(1 for v in matched_null_cen if v >= emp_io_sim_cen)) / (len(matched_null_cen) + 1)

        #   (c) Branch-label permutation test for FCM cluster separability (centered)
        #   Tests whether Input and Output branches actually land in opposite FCM clusters
        #   significantly more strongly than random splits of the same verse pool!
        sep_perm_null = []
        disjoint_in = [i for i in in_idx if i not in set(out_idx)]
        disjoint_out = [i for i in out_idx if i not in set(in_idx)]
        obs_sep_cen = 0.5 * (
            float(np.mean(W_cen[disjoint_in, 0] - W_cen[disjoint_in, 2]))
            + float(np.mean(W_cen[disjoint_out, 2] - W_cen[disjoint_out, 0]))
        ) if disjoint_in and disjoint_out else branch_margin_cen
        all_disjoint = disjoint_in + disjoint_out
        n_di = len(disjoint_in)
        for _ in range(1000):
            perm = rng_null.permutation(all_disjoint)
            p_in, p_out = perm[:n_di], perm[n_di:]
            sep_perm_null.append(
                0.5 * (
                    float(np.mean(W_cen[p_in, 0] - W_cen[p_in, 2]))
                    + float(np.mean(W_cen[p_out, 2] - W_cen[p_out, 0]))
                )
            )
        z_sep_cen = (obs_sep_cen - float(np.mean(sep_perm_null))) / (float(np.std(sep_perm_null)) + 1e-9)
        p_sep_cen = (1 + sum(1 for v in sep_perm_null if v >= obs_sep_cen)) / (len(sep_perm_null) + 1)

        # Export convergence trajectory for Case 1 (Matt. 5:3)
        if t.index == 1:
            for step in trace_cen:
                Wt = step["W"]
                ct = step["centers"]
                in_s = min(1.0, float(np.mean(Wt[in_idx, 0] + 0.5 * Wt[in_idx, 1])))
                out_s = min(1.0, float(np.mean(Wt[out_idx, 2] + 0.5 * Wt[out_idx, 1])))
                hid_s = float(np.clip((float(np.dot(ct[0], c_hid_cen)) + float(np.dot(ct[2], c_hid_cen)) + float(np.dot(ct[0], ct[2]))) / 3.0, 0.0, 1.0))
                case1_convergence_trace.append({
                    "iter": int(step["iter"]),
                    "delta_fro": round(step["delta_fro"], 6),
                    "objective_jm": round(step["objective_jm"], 4),
                    "input_score": round(in_s, 5),
                    "output_score": round(out_s, 5),
                    "hidden_score": round(hid_s, 5),
                    "branch_margin": round(
                        0.5 * (float(np.mean(Wt[in_idx, 0] - Wt[in_idx, 2])) + float(np.mean(Wt[out_idx, 2] - Wt[out_idx, 0]))),
                        5,
                    ),
                })

        in_lbl, out_lbl = BEATITUDE_SHORT_LABELS[t.index]
        beatitude_results.append({
            "index": t.index,
            "verse_ref": t.verse_ref,
            "verse_text": verses.get(t.verse_ref, ""),
            "input_label": in_lbl,
            "output_label": out_lbl,
            "input_concept": t.input_concept,
            "hidden_concepts": t.hidden_concepts,
            "output_concept": t.output_concept,
            "n_pool": len(pool_refs),
            "n_in": len(in_branch),
            "n_out": len(out_branch),
            "n_overlap": len(set(in_branch) & set(out_branch)),
            "iters_raw": len(trace_raw),
            "iters_centered": len(trace_cen),
            "raw": {
                "input_strength": round(in_score_raw, 5),
                "output_strength": round(out_score_raw, 5),
                "hidden_strength": round(hid_score_raw, 5),
                "mean_score": round(mean_raw, 5),
                "conv_hidden_align": round(conv_hid_align_raw, 5),
                "branch_margin": round(branch_margin_raw, 5),
                "emp_io_cos": round(emp_io_sim_raw, 5),
                "z_naive_single_verse": round(z_naive, 2),
                "z_matched_centroid": round(z_matched_raw, 2),
                "p_matched_centroid": round(p_matched_raw, 4),
                "null_matched_mean": round(float(np.mean(matched_null_raw)), 5),
            },
            "centered": {
                "input_strength": round(in_score_cen, 5),
                "output_strength": round(out_score_cen, 5),
                "conv_hidden_align": round(conv_hid_align_cen, 5),
                "branch_margin": round(branch_margin_cen, 5),
                "disjoint_sep_margin": round(obs_sep_cen, 5),
                "z_sep_perm": round(z_sep_cen, 2),
                "p_sep_perm": round(p_sep_cen, 4),
                "emp_io_cos": round(emp_io_sim_cen, 5),
                "z_matched_centroid": round(z_matched_cen, 2),
                "p_matched_centroid": round(p_matched_cen, 4),
                "null_matched_mean": round(float(np.mean(matched_null_cen)), 5),
                "true_bridge_sim": round(true_bridge_sim, 5),
                "other_bridge_mean": round(other_bridge_mean, 5),
                "bridge_margin": round(bridge_margin, 5),
                "bridge_rank": int(bridge_rank),
            },
        })

    # Geodesic bridge paired t-test across all 10 Beatitudes
    true_bridges = [b["centered"]["true_bridge_sim"] for b in beatitude_results]
    other_bridges = [b["centered"]["other_bridge_mean"] for b in beatitude_results]
    t_stat, p_bridge = stats.ttest_rel(true_bridges, other_bridges)
    bridge_wins = sum(1 for tb, ob in zip(true_bridges, other_bridges) if tb > ob)
    top1_wins = sum(1 for b in beatitude_results if b["centered"]["bridge_rank"] == 1)

    print(
        f"      Geodesic Bridge Validation: {bridge_wins}/10 beat other-Beatitude mean "
        f"({top1_wins}/10 Rank #1), paired t={t_stat:.2f}, p={p_bridge:.6f}"
    )

    # ------------------------------------------------------------------
    # [4/6] Experiment B: Case 1 Seeding Sensitivity Audit
    # ------------------------------------------------------------------
    print("[4/6] Running Experiment B: Case 1 (Matt. 5:3) Seeding Sensitivity Audit...")
    t1 = BEATITUDE_TRIADS[0]

    def eval_case1_protocol(name: str, desc: str, in_seeds: List[str], out_seeds: List[str], zero_seed: bool = False) -> Dict:
        if zero_seed:
            # Pure TSK expansion directly from Matt.5.3 with zero hand-picked seeds;
            # split by testament (OT = premise roots vs. NT = synoptic promise branches)
            expanded = [r for r in expand_context_branch(G_dir, ["Matt.5.3"], 30) if r in centered_embed]
            in_b = [r for r in expanded if r.split(".")[0] in OT_BOOKS]
            out_b = [r for r in expanded if r.split(".")[0] not in OT_BOOKS and r != "Matt.5.3"]
            pool = list(dict.fromkeys(in_b + ["Matt.5.3"] + out_b))
        else:
            in_b = [r for r in expand_context_branch(G_dir, in_seeds, 6) if r in centered_embed]
            out_b = [r for r in expand_context_branch(G_dir, out_seeds, 6) if r in centered_embed]
            root_b = [r for r in expand_context_branch(G_dir, ["Matt.5.3"], 15) if r in centered_embed]
            pool = list(dict.fromkeys(in_b + root_b + out_b))

        r2i = {r: i for i, r in enumerate(pool)}
        ii = [r2i[r] for r in in_b]
        oi = [r2i[r] for r in out_b]

        X_r = np.vstack([raw_embed[r] for r in pool])
        init_r = np.vstack([raw_anchors["in_1"], raw_anchors["hid_1"], raw_anchors["out_1"]])
        cr, Wr, _ = fcm_with_trace(X_r, 3, 1.6, init_centers=init_r)
        in_r = min(1.0, float(np.mean(Wr[ii, 0] + 0.5 * Wr[ii, 1])))
        out_r = min(1.0, float(np.mean(Wr[oi, 2] + 0.5 * Wr[oi, 1])))
        hid_r = float(np.clip((float(np.dot(cr[0], raw_anchors["hid_1"])) + float(np.dot(cr[2], raw_anchors["hid_1"])) + float(np.dot(cr[0], cr[2]))) / 3.0, 0.0, 1.0))

        X_c = np.vstack([centered_embed[r] for r in pool])
        init_c = np.vstack([centered_anchors["in_1"], centered_anchors["hid_1"], centered_anchors["out_1"]])
        cc, Wc, _ = fcm_with_trace(X_c, 3, 1.6, init_centers=init_c)
        in_c = min(1.0, float(np.mean(Wc[ii, 0] + 0.5 * Wc[ii, 1])))
        out_c = min(1.0, float(np.mean(Wc[oi, 2] + 0.5 * Wc[oi, 1])))
        margin_c = 0.5 * (
            float(np.mean(Wc[ii, 0] - Wc[ii, 2])) + float(np.mean(Wc[oi, 2] - Wc[oi, 0]))
        )
        e_in = branch_centroid(in_b, centered_embed)
        e_out = branch_centroid(out_b, centered_embed)
        io_c = float(np.dot(e_in, e_out))
        bridge_c = float(np.dot(centered_anchors["hid_1"], normalize_vec(e_in + e_out)))

        return {
            "protocol": name,
            "description": desc,
            "n_in_seeds": 0 if zero_seed else len(in_seeds),
            "n_out_seeds": 0 if zero_seed else len(out_seeds),
            "n_pool": len(pool),
            "n_in_nodes": len(in_b),
            "n_out_nodes": len(out_b),
            "raw_input": round(in_r, 5),
            "raw_output": round(out_r, 5),
            "raw_hidden": round(hid_r, 5),
            "raw_mean": round((in_r + out_r + hid_r) / 3.0, 5),
            "centered_input": round(in_c, 5),
            "centered_output": round(out_c, 5),
            "centered_margin": round(margin_c, 5),
            "centered_emp_io_cos": round(io_c, 5),
            "centered_bridge_sim": round(bridge_c, 5),
            "output_gt_input_raw": bool(out_r > in_r),
            "output_gt_input_centered": bool(out_c > in_c),
        }

    seeding_audit = [
        eval_case1_protocol(
            "exact_2013_pdf",
            "Exact 17 Input + 12 Output refs printed on p. 614 of Rajkumar et al. (2013)",
            EXACT_2013_PDF_CASE1_INPUT,
            EXACT_2013_PDF_CASE1_OUTPUT,
        ),
        eval_case1_protocol(
            "prog_py_repaired",
            "17 Input + 11 Output refs from initial 2026 prototype (correcting Ps.72.13, Job.24.4, Luke.4.43)",
            t1.seed_input_refs,
            t1.seed_output_refs,
        ),
        eval_case1_protocol(
            "unified_4plus4",
            "Standardized 4 Input + 4 Output seeds matching Cases 2-10 branch budget",
            UNIFIED_4PLUS4_CASE1_INPUT,
            UNIFIED_4PLUS4_CASE1_OUTPUT,
        ),
        eval_case1_protocol(
            "zero_seed_pure_tsk",
            "Zero hand-picked seeds: pure top-30 1-hop TSK expansion from Matt.5.3 split by OT vs. NT",
            [],
            [],
            zero_seed=True,
        ),
    ]

    # ------------------------------------------------------------------
    # [5/6] Experiment C: Triadic Ablation (c=2 vs. c=3 vs. Shuffled Hidden)
    # ------------------------------------------------------------------
    print("[5/6] Running Experiment C: Triadic Ablation (c=2 vs. c=3 vs. Shuffled Hidden)...")
    ablation_per_beatitude = []
    for t in BEATITUDE_TRIADS:
        in_branch = [r for r in expand_context_branch(G_dir, t.seed_input_refs, 6) if r in centered_embed]
        out_branch = [r for r in expand_context_branch(G_dir, t.seed_output_refs, 6) if r in centered_embed]
        root_branch = [r for r in expand_context_branch(G_dir, [t.verse_ref], 15) if r in centered_embed]
        pool_refs = list(dict.fromkeys(in_branch + root_branch + out_branch))
        r2i = {r: i for i, r in enumerate(pool_refs)}
        in_idx = [r2i[r] for r in in_branch]
        out_idx = [r2i[r] for r in out_branch]
        root_only_idx = [r2i[r] for r in root_branch if r not in set(in_branch) and r not in set(out_branch)]

        X = np.vstack([centered_embed[r] for r in pool_refs])
        c_in_a = centered_anchors[f"in_{t.index}"]
        c_hid_a = centered_anchors[f"hid_{t.index}"]
        c_out_a = centered_anchors[f"out_{t.index}"]
        # Shuffled hidden control: maximally distant beatitude index (index + 5 mod 10)
        wrong_idx = ((t.index + 4) % 10) + 1
        c_wrong_hid = centered_anchors[f"hid_{wrong_idx}"]

        # c=2 (Dyadic: Input vs Output only)
        c2, W2, tr2 = fcm_with_trace(X, n_clusters=2, m=1.6, init_centers=np.vstack([c_in_a, c_out_a]))
        v2 = compute_validity_indices(X, c2, W2, m=1.6)
        margin_c2 = 0.5 * (
            float(np.mean(W2[in_idx, 0] - W2[in_idx, 1]))
            + float(np.mean(W2[out_idx, 1] - W2[out_idx, 0]))
        )

        # c=3 (Triadic: Input, True Hidden, Output)
        c3, W3, tr3 = fcm_with_trace(X, n_clusters=3, m=1.6, init_centers=np.vstack([c_in_a, c_hid_a, c_out_a]))
        v3 = compute_validity_indices(X, c3, W3, m=1.6)
        margin_c3 = 0.5 * (
            float(np.mean(W3[in_idx, 0] - W3[in_idx, 2]))
            + float(np.mean(W3[out_idx, 2] - W3[out_idx, 0]))
        )
        # How strongly does the converged Hidden cluster absorb ambiguous/root-bridge verses?
        root_hid_mass = float(np.mean(W3[root_only_idx, 1])) if root_only_idx else float(np.mean(W3[:, 1]))
        all_hid_mass = float(np.mean(W3[:, 1]))
        hid_conv_sim_true = float(np.dot(c3[1], c_hid_a))

        # c=3 Shuffled-Hidden Control
        c3w, W3w, _ = fcm_with_trace(X, n_clusters=3, m=1.6, init_centers=np.vstack([c_in_a, c_wrong_hid, c_out_a]))
        v3w = compute_validity_indices(X, c3w, W3w, m=1.6)
        hid_conv_sim_wrong = float(np.dot(c3w[1], c_wrong_hid))

        ablation_per_beatitude.append({
            "index": t.index,
            "verse_ref": t.verse_ref,
            "c2": {
                **{k: round(v, 5) if isinstance(v, float) else v for k, v in v2.items()},
                "branch_margin": round(margin_c2, 5),
                "iters": len(tr2),
            },
            "c3_true": {
                **{k: round(v, 5) if isinstance(v, float) else v for k, v in v3.items()},
                "branch_margin": round(margin_c3, 5),
                "iters": len(tr3),
                "hidden_mass_all": round(all_hid_mass, 5),
                "hidden_mass_root_bridge": round(root_hid_mass, 5),
                "conv_hidden_anchor_sim": round(hid_conv_sim_true, 5),
            },
            "c3_shuffled_hidden": {
                **{k: round(v, 5) if isinstance(v, float) else v for k, v in v3w.items()},
                "conv_hidden_anchor_sim": round(hid_conv_sim_wrong, 5),
            },
        })

    def mean_key(rows: List[Dict], grp: str, key: str) -> float:
        return round(float(np.mean([r[grp][key] for r in rows])), 5)

    ablation_summary = {
        "c2_mean": {
            "v_pc": mean_key(ablation_per_beatitude, "c2", "v_pc"),
            "v_pc_norm": mean_key(ablation_per_beatitude, "c2", "v_pc_norm"),
            "v_pe_norm": mean_key(ablation_per_beatitude, "c2", "v_pe_norm"),
            "v_xb": mean_key(ablation_per_beatitude, "c2", "v_xb"),
            "silhouette": mean_key(ablation_per_beatitude, "c2", "silhouette"),
            "branch_margin": mean_key(ablation_per_beatitude, "c2", "branch_margin"),
        },
        "c3_true_mean": {
            "v_pc": mean_key(ablation_per_beatitude, "c3_true", "v_pc"),
            "v_pc_norm": mean_key(ablation_per_beatitude, "c3_true", "v_pc_norm"),
            "v_pe_norm": mean_key(ablation_per_beatitude, "c3_true", "v_pe_norm"),
            "v_xb": mean_key(ablation_per_beatitude, "c3_true", "v_xb"),
            "silhouette": mean_key(ablation_per_beatitude, "c3_true", "silhouette"),
            "branch_margin": mean_key(ablation_per_beatitude, "c3_true", "branch_margin"),
            "hidden_mass_all": mean_key(ablation_per_beatitude, "c3_true", "hidden_mass_all"),
            "conv_hidden_anchor_sim": mean_key(ablation_per_beatitude, "c3_true", "conv_hidden_anchor_sim"),
        },
        "c3_shuffled_mean": {
            "v_pc": mean_key(ablation_per_beatitude, "c3_shuffled_hidden", "v_pc"),
            "v_pc_norm": mean_key(ablation_per_beatitude, "c3_shuffled_hidden", "v_pc_norm"),
            "v_pe_norm": mean_key(ablation_per_beatitude, "c3_shuffled_hidden", "v_pe_norm"),
            "v_xb": mean_key(ablation_per_beatitude, "c3_shuffled_hidden", "v_xb"),
            "silhouette": mean_key(ablation_per_beatitude, "c3_shuffled_hidden", "silhouette"),
            "conv_hidden_anchor_sim": mean_key(ablation_per_beatitude, "c3_shuffled_hidden", "conv_hidden_anchor_sim"),
        },
        "geodesic_bridge_validation": {
            "true_bridge_mean": round(float(np.mean(true_bridges)), 5),
            "other_bridge_mean": round(float(np.mean(other_bridges)), 5),
            "mean_margin": round(float(np.mean(np.array(true_bridges) - np.array(other_bridges))), 5),
            "wins_vs_other_mean": int(bridge_wins),
            "rank_1_wins": int(top1_wins),
            "paired_t": round(float(t_stat), 3),
            "paired_p": float(f"{p_bridge:.6g}"),
        },
        "per_beatitude": ablation_per_beatitude,
    }

    # ------------------------------------------------------------------
    # [6/6] Experiment D: Multi-Hop Contextual Branching Decay (k=0..3)
    # ------------------------------------------------------------------
    print("[6/6] Running Experiment D: Multi-Hop Decay (k=0..3, directed & undirected) + Case 1 Graph Export...")
    multihop_results = {"directed": [], "undirected": []}

    for mode_name, G_cur in (("directed", G_dir), ("undirected", G_undir)):
        for k in (0, 1, 2, 3):
            hop_rows = []
            for t in BEATITUDE_TRIADS:
                in_b, in_uncapped = expand_multihop(G_cur, t.seed_input_refs, hops=k, max_neighbors_per_node=5, max_total_nodes=180)
                out_b, out_uncapped = expand_multihop(G_cur, t.seed_output_refs, hops=k, max_neighbors_per_node=5, max_total_nodes=180)
                root_b, _ = expand_multihop(G_cur, [t.verse_ref], hops=min(k, 2), max_neighbors_per_node=8, max_total_nodes=80)

                in_v = [r for r in in_b if r in centered_embed]
                out_v = [r for r in out_b if r in centered_embed]
                root_v = [r for r in root_b if r in centered_embed]
                pool = list(dict.fromkeys(in_v + root_v + out_v))
                r2i = {r: i for i, r in enumerate(pool)}
                ii = [r2i[r] for r in in_v]
                oi = [r2i[r] for r in out_v]

                X_c = np.vstack([centered_embed[r] for r in pool])
                init_c = np.vstack([
                    centered_anchors[f"in_{t.index}"],
                    centered_anchors[f"hid_{t.index}"],
                    centered_anchors[f"out_{t.index}"],
                ])
                _, Wc, _ = fcm_with_trace(X_c, 3, 1.6, init_centers=init_c)
                margin = 0.5 * (
                    float(np.mean(Wc[ii, 0] - Wc[ii, 2]))
                    + float(np.mean(Wc[oi, 2] - Wc[oi, 0]))
                )
                in_coh = branch_cohesion(in_v, centered_embed)
                out_coh = branch_cohesion(out_v, centered_embed)
                e_in = branch_centroid(in_v, centered_embed)
                e_out = branch_centroid(out_v, centered_embed)
                io_cos = float(np.dot(e_in, e_out))
                bridge_sim = float(np.dot(centered_anchors[f"hid_{t.index}"], normalize_vec(e_in + e_out)))

                s_in, s_out = set(in_v), set(out_v)
                jaccard = len(s_in & s_out) / max(1, len(s_in | s_out))

                hop_rows.append({
                    "index": t.index,
                    "verse_ref": t.verse_ref,
                    "n_pool": len(pool),
                    "n_uncapped": in_uncapped + out_uncapped,
                    "in_cohesion": in_coh,
                    "out_cohesion": out_coh,
                    "mean_cohesion": 0.5 * (in_coh + out_coh),
                    "io_centroid_cos": io_cos,
                    "bridge_sim": bridge_sim,
                    "branch_margin": margin,
                    "branch_jaccard_overlap": jaccard,
                })

            c1_row = hop_rows[0]
            multihop_results[mode_name].append({
                "hops": k,
                "mean_pool_nodes": round(float(np.mean([r["n_pool"] for r in hop_rows])), 1),
                "mean_uncapped_nodes": round(float(np.mean([r["n_uncapped"] for r in hop_rows])), 1),
                "mean_in_cohesion": round(float(np.mean([r["in_cohesion"] for r in hop_rows])), 5),
                "mean_out_cohesion": round(float(np.mean([r["out_cohesion"] for r in hop_rows])), 5),
                "mean_cohesion": round(float(np.mean([r["mean_cohesion"] for r in hop_rows])), 5),
                "mean_io_centroid_cos": round(float(np.mean([r["io_centroid_cos"] for r in hop_rows])), 5),
                "mean_bridge_sim": round(float(np.mean([r["bridge_sim"] for r in hop_rows])), 5),
                "mean_branch_margin": round(float(np.mean([r["branch_margin"] for r in hop_rows])), 5),
                "mean_jaccard_overlap": round(float(np.mean([r["branch_jaccard_overlap"] for r in hop_rows])), 5),
                "case1": {
                    "n_pool": c1_row["n_pool"],
                    "mean_cohesion": round(c1_row["mean_cohesion"], 5),
                    "io_centroid_cos": round(c1_row["io_centroid_cos"], 5),
                    "bridge_sim": round(c1_row["bridge_sim"], 5),
                    "branch_margin": round(c1_row["branch_margin"], 5),
                    "jaccard_overlap": round(c1_row["branch_jaccard_overlap"], 5),
                },
            })

    # ------------------------------------------------------------------
    # Interactive Case 1 (Matt. 5:3) Subgraph + 2D Semantic Projection Payload
    # ------------------------------------------------------------------
    c1_in_seeds = set(t1.seed_input_refs)
    c1_out_seeds = set(t1.seed_output_refs)
    c1_in_branch = [r for r in expand_context_branch(G_dir, t1.seed_input_refs, 6) if r in centered_embed]
    c1_out_branch = [r for r in expand_context_branch(G_dir, t1.seed_output_refs, 6) if r in centered_embed]
    c1_root_branch = [r for r in expand_context_branch(G_dir, ["Matt.5.3"], 15) if r in centered_embed]
    c1_pool = list(dict.fromkeys(["Matt.5.3"] + c1_in_branch + c1_root_branch + c1_out_branch))

    X_c1 = np.vstack([centered_embed[r] for r in c1_pool])
    init_c1 = np.vstack([centered_anchors["in_1"], centered_anchors["hid_1"], centered_anchors["out_1"]])
    centers_c1, W_c1, _ = fcm_with_trace(X_c1, 3, 1.6, init_centers=init_c1)

    # Fit 2D PCA on Case 1 centered embeddings + the 3 converged centroids + static hidden anchor
    pca = PCA(n_components=2, random_state=2013)
    coords_verses = pca.fit_transform(X_c1)
    coords_centers = pca.transform(centers_c1)
    coords_hid_anchor = pca.transform(centered_anchors["hid_1"][None, :])[0]

    c1_in_set, c1_out_set = set(c1_in_branch), set(c1_out_branch)
    c1_nodes = []
    for i, ref in enumerate(c1_pool):
        book = ref.split(".")[0]
        testament = "OT" if book in OT_BOOKS else "NT"
        if ref == "Matt.5.3":
            role = "root"
        elif ref in c1_in_seeds:
            role = "seed_input"
        elif ref in c1_out_seeds:
            role = "seed_output"
        elif ref in c1_in_set and ref in c1_out_set:
            role = "bridge_overlap"
        elif ref in c1_in_set:
            role = "branch_input"
        elif ref in c1_out_set:
            role = "branch_output"
        else:
            role = "branch_root"

        w_vec = [round(float(W_c1[i, 0]), 4), round(float(W_c1[i, 1]), 4), round(float(W_c1[i, 2]), 4)]
        c1_nodes.append({
            "id": ref,
            "book": OSIS_TO_KJV_BOOK.get(book, book),
            "osis_book": book,
            "testament": testament,
            "role": role,
            "text": verses.get(ref, ""),
            "w": w_vec,
            "dominant_cluster": ["Input", "Hidden", "Output"][int(np.argmax(W_c1[i]))],
            "x": round(float(coords_verses[i, 0]), 4),
            "y": round(float(coords_verses[i, 1]), 4),
        })

    # Collect TSK edges within Case 1 pool (keeping top-weight edges for clean interactive graph)
    c1_pool_set = set(c1_pool)
    c1_edges = []
    for u in c1_pool:
        if u not in G_dir:
            continue
        nbrs = sorted(
            ((v, d.get("weight", 1)) for v, d in G_dir[u].items() if v in c1_pool_set and v != u),
            key=lambda kv: (-kv[1], kv[0]),
        )[:6]
        for v, w in nbrs:
            c1_edges.append({"source": u, "target": v, "weight": int(w)})

    case1_interactive = {
        "explained_variance_2d": [round(float(v), 4) for v in pca.explained_variance_ratio_],
        "centroids": [
            {"label": "Input Centroid (c0)", "cluster": "Input", "x": round(float(coords_centers[0, 0]), 4), "y": round(float(coords_centers[0, 1]), 4)},
            {"label": "Hidden Centroid (c1)", "cluster": "Hidden", "x": round(float(coords_centers[1, 0]), 4), "y": round(float(coords_centers[1, 1]), 4)},
            {"label": "Output Centroid (c2)", "cluster": "Output", "x": round(float(coords_centers[2, 0]), 4), "y": round(float(coords_centers[2, 1]), 4)},
            {"label": "Static Hidden Anchor (H1)", "cluster": "Anchor", "x": round(float(coords_hid_anchor[0]), 4), "y": round(float(coords_hid_anchor[1]), 4)},
        ],
        "nodes": c1_nodes,
        "edges": c1_edges,
    }

    # Compile final JSON payload
    payload = {
        "metadata": {
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "python_version": platform.python_version(),
            "model_name": "sentence-transformers/all-MiniLM-L6-v2",
            "embedding_dim": 384,
            "fcm_fuzzifier_m": 1.6,
            "fcm_tol": 1e-6,
            "n_null_trials": N_NULL,
            "tsk_nodes": G_dir.number_of_nodes(),
            "tsk_directed_edges": G_dir.number_of_edges(),
            "tsk_undirected_edges": G_undir.number_of_edges(),
            "kjv_total_verses": len(verses),
            "embedded_unique_verses": len(valid_refs),
            "versions": {
                "numpy": np.__version__,
                "scipy": scipy.__version__,
                "networkx": nx.__version__,
                "scikit_learn": sklearn.__version__,
                "sentence_transformers": sentence_transformers.__version__,
                "torch": torch.__version__,
            },
        },
        "paper_2013_case1": {
            "citation": "A. Rajkumar, A. Victor Devadoss, N.D.P. Harish Prasanna, IJARCSSE, Vol. 3, Issue 10, Oct 2013, pp. 611-616",
            "iterations": [
                {"iter": 12, "input": 0.72467, "output": 0.86590, "hidden": 0.56494},
                {"iter": 47, "input": 0.73434, "output": 0.86721, "hidden": 0.56844},
                {"iter": 89, "input": 0.74464, "output": 0.86987, "hidden": 0.56993},
            ],
            "average": {
                "input": 0.73455,
                "output": 0.86766,
                "hidden": 0.56777,
                "mean": 0.72332,
            },
        },
        "anisotropy_audit": anisotropy_report,
        "beatitudes": beatitude_results,
        "case1_convergence_trace": case1_convergence_trace,
        "seeding_audit": seeding_audit,
        "triadic_ablation": ablation_summary,
        "multihop_decay": multihop_results,
        "case1_interactive": case1_interactive,
    }

    OUTPUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\nSaved verified benchmark results to {OUTPUT_JSON} ({OUTPUT_JSON.stat().st_size / 1024:.1f} KB)")

    # Print crisp executive summary to stdout
    print("\n=== SUMMARY: RAW vs. ANISOTROPY-CORRECTED & MATCHED NULL ===")
    print(f"{'#':<3} {'Verse':<10} {'z_naive':>8} {'z_matchR':>9} {'z_matchC':>9} {'p_matchC':>9} {'sep_C':>8} {'z_sep':>7} {'bridgeRk':>9}")
    for b in beatitude_results:
        r, c = b["raw"], b["centered"]
        print(
            f"{b['index']:<3} {b['verse_ref']:<10} "
            f"{r['z_naive_single_verse']:>+8.2f} {r['z_matched_centroid']:>+9.2f} "
            f"{c['z_matched_centroid']:>+9.2f} {c['p_matched_centroid']:>9.4f} "
            f"{c['disjoint_sep_margin']:>+8.4f} {c['z_sep_perm']:>+7.2f} "
            f"{'#' + str(c['bridge_rank']):>9}"
        )

    print("\n=== SUMMARY: CASE 1 SEEDING SENSITIVITY ===")
    for s in seeding_audit:
        print(
            f"{s['protocol']:<20} pool={s['n_pool']:<4} "
            f"raw(in={s['raw_input']:.4f}, out={s['raw_output']:.4f}, hid={s['raw_hidden']:.4f}) "
            f"cen(in={s['centered_input']:.4f}, out={s['centered_output']:.4f}, margin={s['centered_margin']:+.4f}, bridge={s['centered_bridge_sim']:+.4f})"
        )

    print("\n=== SUMMARY: TRIADIC ABLATION (CENTERED, MEAN ACROSS 10 BEATITUDES) ===")
    for k in ("c2_mean", "c3_true_mean", "c3_shuffled_mean"):
        d = ablation_summary[k]
        print(f"{k:<18} V_PC*={d['v_pc_norm']:.4f} V_PE*={d['v_pe_norm']:.4f} V_XB={d['v_xb']:.4f} Sil={d['silhouette']:.4f}")

    print("\n=== SUMMARY: MULTI-HOP DECAY (DIRECTED vs. UNDIRECTED) ===")
    for mode in ("directed", "undirected"):
        print(f"  Mode: {mode}")
        for h in multihop_results[mode]:
            print(
                f"    k={h['hops']} nodes={h['mean_pool_nodes']:<5} "
                f"cohesion={h['mean_cohesion']:.4f} io_cos={h['mean_io_centroid_cos']:+.4f} "
                f"bridge={h['mean_bridge_sim']:+.4f} margin={h['mean_branch_margin']:+.4f} "
                f"jaccard={h['mean_jaccard_overlap']:.4f}"
            )


if __name__ == "__main__":
    main()
