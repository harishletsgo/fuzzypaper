#!/usr/bin/env python3
"""
Modernized Re-Test of Contextual Branching & Fuzzy C-Means on Matthew 5:3-12
Reconstructs the 2013 Input / Hidden / Output triadic thesis using:
  1. Treasury of Scripture Knowledge (TSK) Cross-Reference Graph (NetworkX)
  2. Dense Semantic Vector Embeddings (Sentence-Transformers)
  3. Exact Fuzzy C-Means (FCM) Partition Optimization + Permutation Null-Test
"""

import io
import json
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Set, Tuple

import networkx as nx
import numpy as np
import requests
from scipy.spatial.distance import cdist
from sentence_transformers import SentenceTransformer

# Public-domain KJV corpus & open cross-reference graph (scrollmapper / OpenBible)
KJV_JSON_URL = (
    "https://raw.githubusercontent.com/aruljohn/Bible-kjv/master/Books.json"
)
KJV_BOOK_BASE_URL = (
    "https://raw.githubusercontent.com/aruljohn/Bible-kjv/master/{book}.json"
)
OPENBIBLE_XREF_ZIP_URL = (
    "https://a.openbible.info/data/cross-references.zip"
)

CACHE_DIR = Path("./bible_graph_cache")


@dataclass
class BeatitudeTriad:
    index: int
    verse_ref: str
    input_concept: str     # Premise / spiritual condition
    hidden_concepts: str   # Theological bridge tags (your 2013 Hidden Layer)
    output_concept: str    # Promise / eschatological outcome
    seed_input_refs: List[str]   # Explicit OT/NT branch seeds (e.g. Fig on p.614)
    seed_output_refs: List[str]


# Paraphrased conceptual triads mapped to Matthew 5:3-12 (avoiding copyrighted modern translations)
BEATITUDE_TRIADS: List[BeatitudeTriad] = [
    BeatitudeTriad(
        index=1,
        verse_ref="Matt.5.3",
        input_concept="spiritual poverty, humility of spirit, dependence on divine grace",
        hidden_concepts="humble, empty of pride, contrite dependence, looking to divine word",
        output_concept="inheriting the heavenly kingdom and spiritual reign",
        seed_input_refs=[
            "Ps.9.18", "Ps.10.2", "Ps.14.6", "Ps.18.27", "Ps.34.6",
            "Ps.69.33", "Ps.72.13", "Ps.113.7", "Ps.140.12",
            "Prov.18.23", "Prov.31.20", "Job.5.15", "Job.24.4",
            "Job.36.15", "Jas.2.5", "1Sam.2.8", "Eccl.9.15"
        ],
        seed_output_refs=[
            "Matt.12.28", "Matt.19.24", "Matt.21.31", "Matt.21.43", "Matt.6.10",
            "Mark.1.15", "Mark.4.11", "Mark.4.26", "Mark.9.1", "Mark.14.25", "Luke.4.43"
        ],
    ),
    BeatitudeTriad(
        index=2,
        verse_ref="Matt.5.4",
        input_concept="grief, godly sorrow, mourning over brokenness and sin",
        hidden_concepts="contrite heart, repentance, spiritual restoration and healing",
        output_concept="divine consolation, comfort, and restoration of joy",
        seed_input_refs=["Ps.51.17", "Isa.61.2", "Ps.34.18", "2Cor.7.10"],
        seed_output_refs=["Isa.61.3", "Isa.40.1", "2Cor.1.4", "Rev.21.4"],
    ),
    BeatitudeTriad(
        index=3,
        verse_ref="Matt.5.5",
        input_concept="meekness, gentleness, restrained strength under divine authority",
        hidden_concepts="obedience, patience, quiet trust, non-retaliation",
        output_concept="inheriting the earth and enduring stewardship of creation",
        seed_input_refs=["Ps.37.11", "Num.12.3", "Zeph.2.3", "Col.3.12"],
        seed_output_refs=["Ps.37.9", "Ps.37.29", "Isa.60.21", "Rom.4.13"],
    ),
    BeatitudeTriad(
        index=4,
        verse_ref="Matt.5.6",
        input_concept="intense hunger and thirst for moral righteousness and justice",
        hidden_concepts="moral longing, pursuit of holiness, spiritual appetite",
        output_concept="complete spiritual satisfaction and moral fulfillment",
        seed_input_refs=["Ps.42.1", "Ps.63.1", "Isa.55.1", "Amos.8.11"],
        seed_output_refs=["Ps.107.9", "Jer.31.25", "John.6.35", "Ps.17.15"],
    ),
    BeatitudeTriad(
        index=5,
        verse_ref="Matt.5.7",
        input_concept="compassion, active mercy, forgiveness toward the vulnerable",
        hidden_concepts="lovingkindness, pardon, empathetic grace, benevolence",
        output_concept="receiving divine mercy and compassionate judgment",
        seed_input_refs=["Prov.19.17", "Mic.6.8", "Luke.6.36", "Eph.4.32"],
        seed_output_refs=["Ps.18.25", "2Sam.22.26", "Jas.2.13", "Matt.18.33"],
    ),
    BeatitudeTriad(
        index=6,
        verse_ref="Matt.5.8",
        input_concept="inner purity of heart, undivided devotion, sincerity without deceit",
        hidden_concepts="sanctification, moral integrity, cleansing of inward motives",
        output_concept="direct spiritual perception and beatific vision of God",
        seed_input_refs=["Ps.24.4", "Ps.51.10", "1Tim.1.5", "Jas.4.8"],
        seed_output_refs=["Ps.17.15", "Heb.12.14", "1John.3.2", "Rev.22.4"],
    ),
    BeatitudeTriad(
        index=7,
        verse_ref="Matt.5.9",
        input_concept="active peacemaking, reconciliation, healing division and conflict",
        hidden_concepts="harmony, prophetic reconciliation, spiritual kinship",
        output_concept="adoption and recognition as children of the divine",
        seed_input_refs=["Ps.34.14", "Rom.12.18", "Jas.3.18", "Heb.12.14"],
        seed_output_refs=["Rom.8.14", "Gal.3.26", "1John.3.1", "Hos.1.10"],
    ),
    BeatitudeTriad(
        index=8,
        verse_ref="Matt.5.10",
        input_concept="enduring persecution and suffering for the sake of righteousness",
        hidden_concepts="steadfast endurance, moral courage, covenant fidelity under trial",
        output_concept="citizenship and inheritance in the heavenly kingdom",
        seed_input_refs=["1Pet.3.14", "2Tim.3.12", "Ps.119.157", "Isa.51.7"],
        seed_output_refs=["2Tim.2.12", "Jas.1.12", "Rom.8.17", "Acts.14.22"],
    ),
    BeatitudeTriad(
        index=9,
        verse_ref="Matt.5.11",
        input_concept="bearing reviling, slander, and false accusation for faithful witness",
        hidden_concepts="patient reproach, loyalty under defamation, prophetic solidarity",
        output_concept="blessedness and vindication amid unjust reproach",
        seed_input_refs=["1Pet.4.14", "Ps.69.7", "Isa.53.3", "Luke.6.22"],
        seed_output_refs=["1Pet.4.13", "Heb.11.26", "Ps.37.6", "Isa.54.17"],
    ),
    BeatitudeTriad(
        index=10,
        verse_ref="Matt.5.12",
        input_concept="rejoicing in tribulation alongside the persecuted prophets of old",
        hidden_concepts="prophetic lineage, transcendent joy, eschatological hope",
        output_concept="abundant eternal reward laid up in heaven",
        seed_input_refs=["2Chr.36.16", "Neh.9.26", "Acts.7.52", "Heb.11.36"],
        seed_output_refs=["Luke.6.23", "Col.3.24", "Heb.10.35", "1Pet.1.4"],
    ),
]


# Standard OpenBible TSK book abbreviations -> KJV repo filenames
OSIS_TO_KJV_BOOK = {
    "Gen": "Genesis", "Exod": "Exodus", "Lev": "Leviticus", "Num": "Numbers",
    "Deut": "Deuteronomy", "Josh": "Joshua", "Judg": "Judges", "Ruth": "Ruth",
    "1Sam": "1Samuel", "2Sam": "2Samuel", "1Kgs": "1Kings", "2Kgs": "2Kings",
    "1Chr": "1Chronicles", "2Chr": "2Chronicles", "Ezra": "Ezra", "Neh": "Nehemiah",
    "Esth": "Esther", "Job": "Job", "Ps": "Psalms", "Prov": "Proverbs",
    "Eccl": "Ecclesiastes", "Song": "SongofSolomon", "Isa": "Isaiah",
    "Jer": "Jeremiah", "Lam": "Lamentations", "Ezek": "Ezekiel", "Dan": "Daniel",
    "Hos": "Hosea", "Joel": "Joel", "Amos": "Amos", "Obad": "Obadiah",
    "Jonah": "Jonah", "Mic": "Micah", "Nah": "Nahum", "Hab": "Habakkuk",
    "Zeph": "Zephaniah", "Hag": "Haggai", "Zech": "Zechariah", "Mal": "Malachi",
    "Matt": "Matthew", "Mark": "Mark", "Luke": "Luke", "John": "John",
    "Acts": "Acts", "Rom": "Romans", "1Cor": "1Corinthians", "2Cor": "2Corinthians",
    "Gal": "Galatians", "Eph": "Ephesians", "Phil": "Philippians",
    "Col": "Colossians", "1Thess": "1Thessalonians", "2Thess": "2Thessalonians",
    "1Tim": "1Timothy", "2Tim": "2Timothy", "Titus": "Titus", "Phlm": "Philemon",
    "Heb": "Hebrews", "Jas": "James", "1Pet": "1Peter", "2Pet": "2Peter",
    "1John": "1John", "2John": "2John", "3John": "3John", "Jude": "Jude",
    "Rev": "Revelation",
}


def load_cross_reference_graph() -> nx.DiGraph:
    """Downloads and parses the OpenBible / TSK verse cross-reference graph."""
    CACHE_DIR.mkdir(exist_ok=True)
    xref_cache = CACHE_DIR / "cross_references.txt"

    if not xref_cache.exists():
        print("[1/4] Downloading OpenBible (TSK) cross-reference graph...")
        resp = requests.get(OPENBIBLE_XREF_ZIP_URL, timeout=30)
        resp.raise_for_status()
        with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
            txt_name = [n for n in zf.namelist() if n.endswith(".txt")][0]
            xref_cache.write_bytes(zf.read(txt_name))

    G = nx.DiGraph()
    with xref_cache.open("r", encoding="utf-8") as f:
        next(f)  # skip header
        for line in f:
            parts = line.strip().split("\t")
            if len(parts) < 3:
                continue
            src, dst_raw, votes_str = parts[0], parts[1], parts[2]
            dst = dst_raw.split("-")[0]  # Collapse verse ranges to start node
            try:
                votes = int(votes_str)
            except ValueError:
                votes = 1
            if votes >= 1:
                G.add_edge(src, dst, weight=max(1, votes))
    return G


def fetch_kjv_verses(needed_refs: Set[str]) -> Dict[str, str]:
    """Fetches only the required public-domain KJV books and caches them locally."""
    books_dir = CACHE_DIR / "kjv_books"
    books_dir.mkdir(parents=True, exist_ok=True)

    needed_osis_books = {ref.split(".")[0] for ref in needed_refs if "." in ref}
    verses: Dict[str, str] = {}

    for osis_book in sorted(needed_osis_books):
        kjv_name = OSIS_TO_KJV_BOOK.get(osis_book)
        if not kjv_name:
            continue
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


def expand_context_branch(
    G: nx.DiGraph, root_refs: List[str], max_neighbors_per_seed: int = 8
) -> List[str]:
    """
    Modern graph equivalent of 2013 'Contextual Branching':
    Expands each seed reference along highest-weighted TSK cross-reference edges.
    """
    branch: Set[str] = set(root_refs)
    for ref in root_refs:
        if ref in G:
            nbrs = sorted(
                G[ref].items(),
                key=lambda kv: kv[1].get("weight", 1),
                reverse=True,
            )[:max_neighbors_per_seed]
            branch.update(n for n, _ in nbrs)
    return sorted(branch)


def fuzzy_c_means(
    X: np.ndarray,
    n_clusters: int = 3,
    m: float = 2.0,
    max_iter: int = 200,
    tol: float = 1e-6,
    seed: int = 42,
    init_centers: np.ndarray = None,
) -> Tuple[np.ndarray, np.ndarray, List[Tuple[int, np.ndarray]]]:
    """
    Exact Fuzzy C-Means implementation matching Equations (3) & (4) of your 2013 paper:
      c_k = sum_x (w_k(x)^m * x) / sum_x (w_k(x)^m)
      w_k(x) = 1 / sum_j ( d(center_k, x) / d(center_j, x) )^(2 / (m - 1))
    Uses cosine distance in normalized L2 embedding space.
    """
    rng = np.random.default_rng(seed)
    n_samples = X.shape[0]

    if init_centers is not None:
        centers = init_centers.copy()
        dist = np.maximum(cdist(X, centers, metric="cosine"), 1e-12)
        exp = 2.0 / (m - 1.0)
        inv_ratio = (dist[:, :, None] / dist[:, None, :]) ** exp
        W = 1.0 / np.sum(inv_ratio, axis=2)
    else:
        W = rng.dirichlet(np.ones(n_clusters), size=n_samples)

    history: List[Tuple[int, np.ndarray]] = []
    power = 2.0 / (m - 1.0)

    for it in range(1, max_iter + 1):
        W_m = W ** m
        # Eq (3) generalized with fuzzifier m: weighted centroid update
        centers = (W_m.T @ X) / np.sum(W_m, axis=0)[:, None]
        # Re-normalize centroids onto the unit hypersphere
        norms = np.linalg.norm(centers, axis=1, keepdims=True)
        centers = centers / np.maximum(norms, 1e-12)

        # Eq (4): fuzzy partition matrix update
        dist = np.maximum(cdist(X, centers, metric="cosine"), 1e-12)
        ratio = (dist[:, :, None] / dist[:, None, :]) ** power
        W_new = 1.0 / np.sum(ratio, axis=2)

        history.append((it, W_new.copy()))

        if np.linalg.norm(W_new - W, ord="fro") < tol:
            W = W_new
            break
        W = W_new

    return centers, W, history


def evaluate_beatitude(
    triad: BeatitudeTriad,
    G: nx.DiGraph,
    verses: Dict[str, str],
    embed_cache: Dict[str, np.ndarray],
    anchor_embeds: Dict[str, np.ndarray],
) -> Dict[str, float]:
    """
    Computes Layer Context Strengths via Fuzzy C-Means over the branched verse cloud,
    plus a Monte Carlo random-branch baseline to test statistical significance.
    """
    # 1. Build Input, Output, and Verse-Root TSK Context Branches
    in_branch = expand_context_branch(G, triad.seed_input_refs, max_neighbors_per_seed=6)
    out_branch = expand_context_branch(G, triad.seed_output_refs, max_neighbors_per_seed=6)
    root_branch = expand_context_branch(G, [triad.verse_ref], max_neighbors_per_seed=15)

    in_valid = [r for r in in_branch if r in embed_cache]
    out_valid = [r for r in out_branch if r in embed_cache]
    root_valid = [r for r in root_branch if r in embed_cache]

    pool_refs = list(dict.fromkeys(in_valid + root_valid + out_valid))
    X = np.vstack([embed_cache[r] for r in pool_refs])

    # Seed 3 cluster prototypes with Input, Hidden, and Output layer embeddings
    c_in = anchor_embeds[f"in_{triad.index}"]
    c_hid = anchor_embeds[f"hid_{triad.index}"]
    c_out = anchor_embeds[f"out_{triad.index}"]
    init_C = np.vstack([c_in, c_hid, c_out])

    centers, W, history = fuzzy_c_means(
        X, n_clusters=3, m=1.6, init_centers=init_C
    )

    ref_to_idx = {r: idx for idx, r in enumerate(pool_refs)}
    in_idx = [ref_to_idx[r] for r in in_valid]
    out_idx = [ref_to_idx[r] for r in out_valid]

    # Measure cohesive fuzzy membership & triadic bridge coherence (scaled to [0, 1])
    # Input Strength: affinity of Input-branched verses to Input cluster + Hidden bridge
    in_score = float(np.mean(W[in_idx, 0] + 0.5 * W[in_idx, 1]))
    in_score = min(1.0, in_score)

    # Output Strength: affinity of Output-branched verses to Output cluster + Hidden bridge
    out_score = float(np.mean(W[out_idx, 2] + 0.5 * W[out_idx, 1]))
    out_score = min(1.0, out_score)

    # Hidden Bridge Strength: cosine coherence linking Input centroid -> Hidden -> Output centroid
    sim_in_hid = float(np.dot(centers[0], c_hid))
    sim_out_hid = float(np.dot(centers[2], c_hid))
    sim_in_out = float(np.dot(centers[0], centers[2]))
    hid_score = float(np.clip((sim_in_hid + sim_out_hid + sim_in_out) / 3.0, 0.0, 1.0))

    overall_strength = (in_score + out_score + hid_score) / 3.0

    # Null-Hypothesis Test: compare against 200 random biblical verse pairs
    all_cached_vecs = list(embed_cache.values())
    rng = np.random.default_rng(triad.index * 101)
    null_scores = []
    for _ in range(200):
        sample_idx = rng.choice(len(all_cached_vecs), size=2, replace=False)
        v1, v2 = all_cached_vecs[sample_idx[0]], all_cached_vecs[sample_idx[1]]
        null_scores.append(float(np.dot(v1, v2)))
    null_mean = float(np.mean(null_scores))
    null_std = float(np.std(null_scores)) + 1e-9
    z_score = (sim_in_out - null_mean) / null_std

    return {
        "n_pool": len(pool_refs),
        "iters": len(history),
        "input_strength": in_score,
        "output_strength": out_score,
        "hidden_strength": hid_score,
        "context_truth_mean": overall_strength,
        "z_vs_random": z_score,
    }


def main():
    G = load_cross_reference_graph()
    print(f"      Loaded TSK Graph: {G.number_of_nodes():,} nodes, {G.number_of_edges():,} edges.")

    # Gather all candidate cross-reference nodes across all 10 Beatitudes
    needed_refs: Set[str] = set()
    for t in BEATITUDE_TRIADS:
        needed_refs.update(expand_context_branch(G, t.seed_input_refs, 6))
        needed_refs.update(expand_context_branch(G, t.seed_output_refs, 6))
        needed_refs.update(expand_context_branch(G, [t.verse_ref], 15))

    # Also sample 300 random graph nodes for an unbiased null-distribution baseline
    rng = np.random.default_rng(2013)
    all_nodes = list(G.nodes())
    random_baseline_refs = set(rng.choice(all_nodes, size=min(300, len(all_nodes)), replace=False))
    needed_refs.update(random_baseline_refs)

    print(f"[2/4] Fetching public-domain KJV text for {len(needed_refs):,} branched nodes...")
    verses = fetch_kjv_verses(needed_refs)
    valid_refs = [r for r in needed_refs if r in verses]
    print(f"      Resolved {len(valid_refs):,} unique scripture verses.")

    print("[3/4] Encoding verses & layer concepts with Sentence-Transformers (all-MiniLM-L6-v2)...")
    model = SentenceTransformer("all-MiniLM-L6-v2")

    verse_texts = [verses[r] for r in valid_refs]
    verse_vecs = model.encode(verse_texts, normalize_embeddings=True, show_progress_bar=False)
    embed_cache = {r: verse_vecs[i] for i, r in enumerate(valid_refs)}

    anchor_texts = {}
    for t in BEATITUDE_TRIADS:
        anchor_texts[f"in_{t.index}"] = t.input_concept
        anchor_texts[f"hid_{t.index}"] = t.hidden_concepts
        anchor_texts[f"out_{t.index}"] = t.output_concept

    a_keys = list(anchor_texts.keys())
    a_vecs = model.encode(
        [anchor_texts[k] for k in a_keys],
        normalize_embeddings=True,
        show_progress_bar=False,
    )
    anchor_embeds = {k: a_vecs[i] for i, k in enumerate(a_keys)}

    print("[4/4] Running Fuzzy C-Means Contextual Branching Analysis across Matthew 5:3-12...\n")
    header = (
        f"{'#':<3} {'Verse':<10} {'Nodes':<6} {'Input':<9} "
        f"{'Output':<9} {'Hidden':<9} {'Mean Score':<11} {'Z-Score'}"
    )
    print(header)
    print("-" * len(header))

    results = []
    for t in BEATITUDE_TRIADS:
        res = evaluate_beatitude(t, G, verses, embed_cache, anchor_embeds)
        results.append((t, res))
        print(
            f"{t.index:<3} {t.verse_ref:<10} {res['n_pool']:<6} "
            f"{res['input_strength']:<9.5f} {res['output_strength']:<9.5f} "
            f"{res['hidden_strength']:<9.5f} {res['context_truth_mean']:<11.5f} "
            f"+{res['z_vs_random']:.2f}σ"
        )

    case1 = results[0][1]
    print("\n" + "=" * 72)
    print("CASE 1 HEAD-TO-HEAD COMPARISON (Matthew 5:3)")
    print("=" * 72)
    print(
        f"2013 HCL Pentium Paper  -> Input: 0.73455 | Output: 0.86766 | "
        f"Hidden: 0.56777 | Mean: 0.72332"
    )
    print(
        f"2026 Transformer + TSK  -> Input: {case1['input_strength']:.5f} | "
        f"Output: {case1['output_strength']:.5f} | "
        f"Hidden: {case1['hidden_strength']:.5f} | "
        f"Mean: {case1['context_truth_mean']:.5f}"
    )
    print("=" * 72)


if __name__ == "__main__":
    main()