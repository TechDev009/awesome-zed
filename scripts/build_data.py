#!/usr/bin/env python3
"""
Build the curated Awesome Zed dataset, README.md, and site/data.json
from live (or cached) ZedPL GitHub repositories and trees:
  - ZedPL org repositories (https://api.github.com/orgs/ZedPL/repos)
  - ZedPL/zedc git tree (zed/lib, zed/prelude, zed/corpus, zed/selfhost,
    zed/backend, zed/apps, zed/tooling, design/, verify/lean/, benchmarks/)
  - ZedPL/libzed git tree (src/* packages)
  - GitHub Search API for community repos tagged `zedpl` (filtered to exclude
    unrelated Zed code editor extensions)

Run:
  python3 scripts/build_data.py                 # fetches live data via curl
  python3 scripts/build_data.py --from-cache    # uses cached /tmp/*.json snapshots
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
SITE_DIR = ROOT / "site"

SITE_URL = "https://zedpl.org/"
REPO_URL = "https://github.com/ZedPL/zedc"
AWESOME_REPO_URL = "https://github.com/TechDev009/awesome-zed"
AWESOME_SITE_URL = "https://techdev009.github.io/awesome-zed/"
CORE_VERSION = "v0.9.0"

CATEGORY_ORDER = [
    "Official & Core",
    "Specification & Guides",
    "Standard & Core Libraries",
    "AI, ML & Verification",
    "Apps & Engines",
    "Reference Corpus",
    "Tooling & Packaging",
    "Benchmarks",
    "Learning & Visualizers",
]

# Human-readable metadata for official ZedPL org repos
OFFICIAL_REPO_OVERRIDES: dict[str, dict[str, Any]] = {
    "zedpl/zedc": {
        "name": "zedc",
        "description": "Self-hosted Zed dataflow compiler, verifier, formatter, LSP, 20-tool MCP server, native/WASM/GPU backends, and Perceus runtime.",
        "category": "Official & Core",
        "tags": ["compiler", "self-hosted", "perceus", "wasm", "official"],
        "featured": True,
        "homepage": "https://zedpl.org/",
        "installCmd": "curl -fsSL https://zedpl.org/install.sh | sh",
    },
    "zedpl/libzed": {
        "name": "libzed",
        "description": "Pure-Zed standard library organized across 44 domain packages with zero ambient capabilities by default (core, math, algo, text, net, crypto, ml, vfs).",
        "category": "Standard & Core Libraries",
        "tags": ["stdlib", "pure-zed", "zero-caps", "official"],
        "featured": True,
        "installCmd": "git clone https://github.com/ZedPL/libzed.git",
    },
    "zedpl/genie": {
        "name": "Genie",
        "description": "Pure-Zed captive parallel browser engine with HTML/CSS/layout, ES2024+ Futamura-PE JS VM, Pareto-95 Web APIs, Wasm target, and CDP-free @eN DOM compaction.",
        "category": "Apps & Engines",
        "tags": ["browser", "wasm", "js-vm", "pure-zed", "official"],
        "featured": True,
        "installCmd": "git clone https://github.com/ZedPL/genie.git",
    },
    "zedpl/make-no-mistakes": {
        "name": "make-no-mistakes",
        "description": "Hierarchical task-DAG methodology, LLM agent skill, and zero-Node native Rust live visualizer created to track Zed compiler engineering.",
        "category": "Tooling & Packaging",
        "tags": ["dag", "agents", "visualizer", "rust", "official"],
        "featured": True,
        "installCmd": "git clone https://github.com/ZedPL/make-no-mistakes.git && cd make-no-mistakes && ./install.sh",
    },
    "zedpl/zed-benchmarks": {
        "name": "zed-benchmarks",
        "description": "Reproducible cross-language compute (9x8 + bddicken) and multi-protocol HttpArena benchmarks with pure-Zed SVG charting via libzed.charting.",
        "category": "Benchmarks",
        "tags": ["benchmarks", "http-arena", "pmu", "svg", "official"],
        "featured": True,
        "installCmd": "git clone https://github.com/ZedPL/zed-benchmarks.git",
    },
    "zedpl/zedpl.github.io": {
        "name": "zedpl.org",
        "description": "Interactive browser playground featuring 26 runnable lessons, live symbol hover inspector, Show values toggle, benchmarks gallery, and 3 visualizers.",
        "category": "Learning & Visualizers",
        "tags": ["playground", "lessons", "visualizers", "official"],
        "featured": True,
        "homepage": "https://zedpl.org/",
    },
    "zedpl/homebrew-tap": {
        "name": "homebrew-tap",
        "description": "Official Homebrew tap distributing signed zedc, zedi, and zedsh binaries for macOS and Linux.",
        "category": "Tooling & Packaging",
        "tags": ["homebrew", "macos", "linux", "official"],
        "featured": False,
        "installCmd": "brew install ZedPL/tap/zedpl",
    },
    "zedpl/scoop-bucket": {
        "name": "scoop-bucket",
        "description": "Official Scoop bucket for installing the ZedPL toolchain on Windows.",
        "category": "Tooling & Packaging",
        "tags": ["scoop", "windows", "official"],
        "featured": False,
        "installCmd": "scoop bucket add zedpl https://github.com/ZedPL/scoop-bucket",
    },
    "zedpl/setup-zed": {
        "name": "setup-zed",
        "description": "Official GitHub Action to install the ZedPL toolchain (zedc, zedi, zedsh) in CI workflows.",
        "category": "Tooling & Packaging",
        "tags": ["github-actions", "ci", "official"],
        "featured": False,
    },
}

# Verified descriptions for major zed/lib/* packages in ZedPL/zedc
ZEDC_LIB_META: dict[str, tuple[str, str, list[str], bool]] = {
    "math": ("Standard & Core Libraries", "Exact number theory, linear algebra, floating-point utilities, and numerical analysis primitives in pure Zed.", ["math", "numerics", "pure-zed"], True),
    "net": ("Standard & Core Libraries", "Multi-protocol pure-Zed networking stack: HTTP/1.1, HTTP/2 + HPACK, HTTP/3 + QPACK over QUIC, gRPC, TLS 1.3, and WebSockets.", ["http", "quic", "tls", "networking"], True),
    "collections": ("Standard & Core Libraries", "High-performance immutable and RC=1 reusable containers, maps, sets, heaps, and indexed arenas.", ["collections", "data-structures", "pure-zed"], False),
    "codec": ("Standard & Core Libraries", "Wire encoding/decoding, binary framing, and bijective serialization codecs in pure Zed.", ["codec", "wire", "serialization"], False),
    "gfx": ("Standard & Core Libraries", "Pure-Zed graphics primitives, vector rendering, layout math, and GPU-friendly buffers.", ["graphics", "rendering", "pure-zed"], True),
    "crypto": ("Standard & Core Libraries", "Constant-time cryptographic primitives including SHA, BLAKE3, ChaCha20-Poly1305, AES-GCM, and @cryptosafe modules.", ["crypto", "security", "cryptosafe"], True),
    "text": ("Standard & Core Libraries", "RFC 3629 UTF-8 validation, string formatting, Unicode boundary helpers, and source-span utilities.", ["utf8", "text", "pure-zed"], False),
    "parse": ("Standard & Core Libraries", "Pure-Zed combinator and recursive-descent parsers for structured languages and data streams.", ["parsing", "grammar", "pure-zed"], False),
    "ml": ("AI, ML & Verification", "Pure-Zed machine learning kernels, tensor ops, autograd helpers, and compiler-pushdown neural primitives.", ["ml", "tensors", "autograd"], True),
    "graph": ("Standard & Core Libraries", "Flat CSR graph analytics: shortest paths, SCC, dominators, flows, spectral methods, and community detection.", ["graph", "algorithms", "csr"], False),
    "vrooom": ("Standard & Core Libraries", "High-throughput systems acceleration and low-latency runtime dataflow utilities.", ["performance", "systems", "pure-zed"], False),
    "formats": ("Standard & Core Libraries", "Structured file and interchange format parsers/emitters built in pure Zed.", ["formats", "parsers", "pure-zed"], False),
    "dataframe": ("Standard & Core Libraries", "Columnar dataframe operations, typed relational joins, and vectorized aggregations in pure Zed.", ["dataframe", "analytics", "relational"], True),
    "format": ("Standard & Core Libraries", "Pretty-printing, tabular layout, and structured formatting utilities.", ["formatting", "pretty-print", "pure-zed"], False),
    "time": ("Standard & Core Libraries", "Monotonic durations, calendar arithmetic, and deterministic clock abstractions.", ["time", "clock", "pure-zed"], False),
    "db": ("Standard & Core Libraries", "Embedded storage engines, B-tree indexes, WAL recovery, and relational query primitives.", ["database", "btree", "storage"], True),
    "compress": ("Standard & Core Libraries", "Pure-Zed compression codecs including DEFLATE/gzip, LZ4, Huffman, and FSE/ANS routines.", ["compression", "codecs", "pure-zed"], False),
    "routing": ("Standard & Core Libraries", "Path, URL, and prefix/radix routing tables for servers and simulations.", ["routing", "http", "radix"], False),
    "image": ("Standard & Core Libraries", "Image buffer representations, color transforms, and raster encoding/decoding helpers.", ["image", "raster", "pure-zed"], False),
    "sim": ("Standard & Core Libraries", "Deterministic simulation harnesses (VOPR-style) for reproducible testing of distributed systems.", ["simulation", "deterministic", "testing"], False),
    "arch": ("Standard & Core Libraries", "Architecture helpers for target specs, instruction encoding, and low-level ABI layouts.", ["arch", "abi", "targets"], False),
    "path": ("Standard & Core Libraries", "Cross-platform path normalization, joining, and safe resolution utilities.", ["path", "filesystem", "pure-zed"], False),
    "preimage": ("Standard & Core Libraries", "Preimage and inverse-computation utilities for verification and bidirectional programming.", ["preimage", "verification", "pure-zed"], False),
    "random": ("Standard & Core Libraries", "Seeded pure value-threaded PRNGs and reproducible sampling utilities.", ["prng", "deterministic", "pure-zed"], False),
    "lattices": ("Standard & Core Libraries", "Order-theoretic lattice combinators, joins, meets, and monotone fixpoint building blocks.", ["lattices", "fixpoint", "abstract-interp"], False),
    "cluster": ("Standard & Core Libraries", "Consensus, replication, and cluster coordination primitives modeled over pure message streams.", ["distributed", "cluster", "dbsp"], False),
    "cli": ("Standard & Core Libraries", "Typed command-line argument parsing and structured CLI option helpers.", ["cli", "args", "pure-zed"], False),
    "spatial": ("Standard & Core Libraries", "Spatial indexing structures and geometric query helpers.", ["spatial", "geometry", "pure-zed"], False),
    "prob": ("Standard & Core Libraries", "Probability distributions, statistical estimators, and sampling helpers.", ["probability", "stats", "pure-zed"], False),
    "data": ("Standard & Core Libraries", "Core data modeling, validation, and transformation helpers.", ["data", "pure-zed"], False),
    "archive": ("Standard & Core Libraries", "Archive container reading/writing utilities (tar/zip-style packaging).", ["archive", "packaging", "pure-zed"], False),
    "sync": ("Standard & Core Libraries", "Deterministic synchronization and CRDT/delta-state coordination helpers.", ["sync", "crdt", "deterministic"], False),
    "ops": ("Standard & Core Libraries", "Low-level arithmetic, bitwise, and functional operator combinators.", ["ops", "bitwise", "pure-zed"], False),
    "encoding": ("Standard & Core Libraries", "Base64, hex, percent-encoding, and text-safe wire representation utilities.", ["encoding", "base64", "hex"], False),
    "algo": ("Standard & Core Libraries", "Core algorithmic building blocks: sorting, searching, and dynamic programming utilities.", ["algorithms", "pure-zed"], False),
    "clock": ("Standard & Core Libraries", "Logical clocks (Lamport/vector) and causal ordering primitives.", ["clock", "distributed", "pure-zed"], False),
}

# Selected high-signal libzed/src/* packages (distinct from zedc/zed/lib)
LIBZED_EXTRA_META: dict[str, tuple[str, str, list[str], bool]] = {
    "charting": ("Standard & Core Libraries", "Pure-Zed publication-grade SVG charting engine (Okabe-Ito palette, overlap auditor) powering zed-benchmarks.", ["svg", "charting", "visualization"], True),
    "http_arena_server": ("Apps & Engines", "Pure-Zed multi-protocol HttpArena server benchmark harness (HTTP/1.1, H2, H3/QUIC, gRPC, WebSocket).", ["http", "server", "quic"], True),
    "smt": ("AI, ML & Verification", "Pure-Zed SMT solver components and constraint decision helpers for verification and concolic testing.", ["smt", "solver", "verification"], True),
    "fuzz_smt": ("AI, ML & Verification", "Concolic SMT-guided fuzzing harness written in pure Zed.", ["fuzzing", "smt", "testing"], False),
    "cert_oracle": ("AI, ML & Verification", "Proof-certificate oracle checking compiler optimization witnesses in pure Zed.", ["certificates", "oracle", "verification"], False),
    "tla_model": ("AI, ML & Verification", "TLA+-style state-machine modeling and invariant checking utilities in pure Zed.", ["tla", "model-checking", "formal"], False),
    "arduino": ("Standard & Core Libraries", "Embedded Arduino / microcontroller synthesis helpers targeting constrained zero-OS devices.", ["embedded", "arduino", "mcu"], False),
    "mcu_emit": ("Standard & Core Libraries", "MCU code-emission helpers for compiling Zed dataflow graphs to bare-metal targets.", ["embedded", "codegen", "mcu"], False),
    "dsp": ("Standard & Core Libraries", "Digital signal processing filters, FFTs, and streaming audio math kernels.", ["dsp", "audio", "signal"], False),
    "audio": ("Standard & Core Libraries", "Pure-Zed audio synthesis, MDCT, and biquad filtering building blocks.", ["audio", "dsp", "pure-zed"], False),
    "tensor": ("AI, ML & Verification", "Multi-dimensional tensor shapes, strides, XOR swizzling, and kernel descriptors.", ["tensor", "ml", "linalg"], False),
    "gpu_sym": ("AI, ML & Verification", "Symbolic GPU kernel lowering and layout analysis helpers.", ["gpu", "cuda", "spirv"], False),
    "copper": ("Standard & Core Libraries", "Low-level systems and hardware-oriented runtime utilities in libzed.", ["systems", "pure-zed"], False),
    "vfs": ("Standard & Core Libraries", "Capability-scoped virtual filesystem abstractions with explicit PortCaps grants.", ["vfs", "capabilities", "io"], False),
    "geom": ("Standard & Core Libraries", "BVH/R-Tree spatial indices and GJK/convex-hull computational geometry.", ["geometry", "bvh", "spatial"], False),
}

# Language specification parts (design/01..07 + authoring prompt)
SPEC_ENTRIES: list[dict[str, Any]] = [
    {
        "id": "zedc/design/readme",
        "name": "Zed Specification Index",
        "path": "design/README.md",
        "desc": "Authoritative 7-part, 36-chapter specification map covering philosophy, PEG grammar, 7-generator kernel, set-theoretic types, Perceus runtime, and tooling.",
        "tags": ["spec", "rfc-2119", "architecture"],
        "featured": True,
    },
    {
        "id": "zedc/design/authoring-prompt",
        "name": "ZED_AUTHORING_PROMPT",
        "path": "design/ZED_AUTHORING_PROMPT.md",
        "desc": "Canonical DotAssign idiomatic Zed quick-reference and LLM system prompt (also served verbatim by `zedc skill --full`).",
        "tags": ["llm", "prompt", "dotassign", "guide"],
        "featured": True,
    },
    {
        "id": "zedc/design/01-philosophy",
        "name": "Part I — Philosophy & Overview",
        "path": "design/01-philosophy-and-overview/README.md",
        "desc": "Fundamental acyclic DAG principle, design goals G1–G10, pillars P1–P13, Universal Partial Evaluation, and 20-program power gallery.",
        "tags": ["spec", "philosophy", "dag"],
        "prefix": "design/01-philosophy-and-overview/",
        "featured": False,
    },
    {
        "id": "zedc/design/02-syntax",
        "name": "Part II — Lexical & Syntax",
        "path": "design/02-lexical-and-syntax/README.md",
        "desc": "UTF-8 NFC & Bidi ban, 36 keywords, PEG surface grammar, 15-tier expression ladder, kernel desugaring, and 110-col canonical formatting.",
        "tags": ["spec", "peg", "grammar", "formatter"],
        "prefix": "design/02-lexical-and-syntax/",
        "featured": False,
    },
    {
        "id": "zedc/design/03-semantics",
        "name": "Part III — Core Calculus & DBSP",
        "path": "design/03-core-calculus-and-semantics/README.md",
        "desc": "7-generator kernel (fam, reindex, discard, fold, fix, gen, port), values, keypaths, DotAssign blocks, DBSP streams, and capability ports.",
        "tags": ["spec", "semantics", "dbsp", "kernel"],
        "prefix": "design/03-core-calculus-and-semantics/",
        "featured": False,
    },
    {
        "id": "zedc/design/04-types",
        "name": "Part IV — Types & Verification",
        "path": "design/04-type-system-and-verification/README.md",
        "desc": "Set-theoretic failure-as-data types, polynomial domain solvers, narrowing, units/taint/@cryptosafe facets, IEEE/approx numerics, and contracts.",
        "tags": ["spec", "types", "verification", "units"],
        "prefix": "design/04-type-system-and-verification/",
        "featured": False,
    },
    {
        "id": "zedc/design/05-runtime",
        "name": "Part V — Compilation & Runtime",
        "path": "design/05-compilation-and-runtime/README.md",
        "desc": "ZIR, interleaved check+PE DAG, optimization certificates, native/WASM/GPU codegen, Perceus RC=1 reuse, Unified Memory Plan, and Futamura staging.",
        "tags": ["spec", "compiler", "perceus", "codegen"],
        "prefix": "design/05-compilation-and-runtime/",
        "featured": False,
    },
    {
        "id": "zedc/design/06-tooling",
        "name": "Part VI — Tooling, zedi & zedsh",
        "path": "design/06-tooling-and-architecture/README.md",
        "desc": "6-layer acyclic compiler architecture, self-hosting bootstrap, zedi/zedsh shell semantics, and typed ${...} AST pattern matching.",
        "tags": ["spec", "tooling", "zedsh", "ast-match"],
        "prefix": "design/06-tooling-and-architecture/",
        "featured": False,
    },
    {
        "id": "zedc/design/07-references",
        "name": "Part VII — Bibliography",
        "path": "design/07-references/bibliography.md",
        "desc": "Primary research citations across dataflow, set-theoretic types, abstract interpretation, Perceus RC, DBSP, e-graphs, and numerical error analysis.",
        "tags": ["spec", "papers", "references"],
        "prefix": "design/07-references/",
        "featured": False,
    },
]

# Core subsystems inside ZedPL/zedc
CORE_SUBSYSTEMS: list[dict[str, Any]] = [
    {
        "id": "zedc/selfhost",
        "name": "zed/selfhost",
        "path": "zed/selfhost",
        "category": "Official & Core",
        "desc": "Pure-Zed self-hosting compiler front-end, type/domain checker, partial evaluator, and IR pipeline.",
        "tags": ["self-hosted", "compiler", "pure-zed"],
        "featured": True,
    },
    {
        "id": "zedc/backend",
        "name": "zed/backend",
        "path": "zed/backend",
        "category": "Official & Core",
        "desc": "Zero-SDK pure-Zed native backends and linkers targeting Linux/macOS/Windows x86_64 & aarch64, WASI Preview 1, and CUDA/SPIR-V GPUs.",
        "tags": ["backend", "linker", "wasm", "gpu"],
        "featured": True,
    },
    {
        "id": "zedc/prelude",
        "name": "zed/prelude",
        "path": "zed/prelude",
        "category": "Official & Core",
        "desc": "Embedded standard prelude (core, math, text, algebras, linalg, codec, codec_text, codec_bin, coll_search).",
        "tags": ["prelude", "pure-zed", "core"],
        "featured": False,
    },
    {
        "id": "zedc/grammar",
        "name": "zed/grammar",
        "path": "zed/grammar",
        "category": "Official & Core",
        "desc": "Normative PEG grammars (lexical.peg, syntax.peg, notation.peg) defining the exact Zed syntactic acceptance boundary.",
        "tags": ["peg", "grammar", "syntax"],
        "featured": False,
    },
    {
        "id": "zedc/verify-lean",
        "name": "verify/lean (Lean 4 Proofs)",
        "path": "verify/lean",
        "category": "AI, ML & Verification",
        "desc": "Machine-checked Lean 4 (--trust=0) modules formally verifying mathematical models and soundness theorems of Zed compiler passes and runtime invariants.",
        "tags": ["lean4", "formal-proofs", "soundness"],
        "featured": True,
    },
    {
        "id": "zedc/apps/layout_engine",
        "name": "layout_engine",
        "path": "zed/apps/layout_engine",
        "category": "Apps & Engines",
        "desc": "Pure-Zed incremental layout engine showcasing dirty-cone recomputation and flat arena ownership.",
        "tags": ["layout", "incremental", "app"],
        "featured": False,
    },
    {
        "id": "zedc/apps/flagship",
        "name": "flagship apps",
        "path": "zed/apps/flagship",
        "category": "Apps & Engines",
        "desc": "End-to-end flagship applications demonstrating real-world Zed systems, protocols, and incremental dataflow.",
        "tags": ["flagship", "app", "pure-zed"],
        "featured": False,
    },
    {
        "id": "zedc/tooling/lsp_core",
        "name": "lsp_core & handlers",
        "path": "zed/tooling/lsp_core",
        "category": "Tooling & Packaging",
        "desc": "RP-DAG incremental Language Server core powering diagnostics, formatting, hover types, and typed AST search.",
        "tags": ["lsp", "ide", "incremental"],
        "featured": True,
    },
    {
        "id": "zedc/tooling/agent_api",
        "name": "agent_api (MCP Server)",
        "path": "zed/tooling/agent_api",
        "category": "AI, ML & Verification",
        "desc": "LSP-backed AI agent interface supporting zedc mcp (20 tools) for diagnostics, formatting, AST matching, and verified edits.",
        "tags": ["mcp", "ai-agents", "lsp"],
        "featured": True,
    },
    {
        "id": "zedc/tooling/reactive_playground",
        "name": "reactive_playground",
        "path": "zed/tooling/reactive_playground",
        "category": "Learning & Visualizers",
        "desc": "Pure-Zed reactive playground engine backing live execution and incremental inspection.",
        "tags": ["playground", "reactive", "interactive"],
        "featured": False,
    },
    {
        "id": "zedc/tooling/repl",
        "name": "zedi REPL",
        "path": "zed/tooling/repl",
        "category": "Tooling & Packaging",
        "desc": "Interactive multi-line REPL module powering zedi ('Jedi') JIT script execution and exploration.",
        "tags": ["repl", "jit", "zedi"],
        "featured": False,
    },
    {
        "id": "zedc/tooling/zed_fuzz",
        "name": "zed_fuzz",
        "path": "zed/tooling/zed_fuzz",
        "category": "AI, ML & Verification",
        "desc": "Structure-aware compiler and binary-format fuzzing harness written in pure Zed.",
        "tags": ["fuzzing", "testing", "security"],
        "featured": False,
    },
    {
        "id": "zedc/tooling/zed_cert_verify",
        "name": "zed_cert_verify",
        "path": "zed/tooling/zed_cert_verify",
        "category": "AI, ML & Verification",
        "desc": "Standalone certificate verifier validating optimization witnesses emitted by zedc.",
        "tags": ["certificates", "verification", "compiler"],
        "featured": False,
    },
    {
        "id": "zedc/tooling/live_evolve",
        "name": "live_evolve",
        "path": "zed/tooling/live_evolve",
        "category": "Tooling & Packaging",
        "desc": "Live code evolution and inverse-Futamura hot-reload tooling in pure Zed.",
        "tags": ["hot-reload", "futamura", "devtools"],
        "featured": False,
    },
    {
        "id": "zedc/tooling/doc_cover",
        "name": "doc_cover",
        "path": "zed/tooling/doc_cover",
        "category": "Tooling & Packaging",
        "desc": "Checked ZedDoc documentation coverage and verification tool.",
        "tags": ["docs", "coverage", "devtools"],
        "featured": False,
    },
    {
        "id": "zedc/tooling/vscode_ext",
        "name": "VS Code Extension",
        "path": "zed/tooling/vscode_ext",
        "category": "Tooling & Packaging",
        "desc": "First-party VS Code extension wiring syntax highlighting and zedc lsp integration.",
        "tags": ["vscode", "editor", "lsp"],
        "featured": False,
    },
    {
        "id": "zedc/editors/textmate",
        "name": "TextMate Grammar",
        "path": "editors/textmate",
        "category": "Tooling & Packaging",
        "desc": "Official TextMate syntax grammar for Zed source files across compatible editors.",
        "tags": ["textmate", "syntax", "editor"],
        "featured": False,
    },
    {
        "id": "zedc/flake.nix",
        "name": "Nix Flake",
        "path": "flake.nix",
        "category": "Tooling & Packaging",
        "desc": "Reproducible Nix flake definition for building and developing the ZedPL toolchain.",
        "tags": ["nix", "reproducible", "packaging"],
        "featured": False,
    },
    {
        "id": "zedc/benchmarks/c_vs_zed",
        "name": "c_vs_zed Suite",
        "path": "benchmarks/c_vs_zed",
        "category": "Benchmarks",
        "desc": "Massive comparative benchmark suite pitting pure Zed against GCC -O3 C across algorithms, crypto, compression, chess, audio, ML, and networking.",
        "tags": ["benchmarks", "c-vs-zed", "performance"],
        "featured": True,
    },
]

# Highlighted Reference Corpus programs (selected from zed/corpus/)
CORPUS_HIGHLIGHTS: list[tuple[str, str, str]] = [
    ("01-word-count.zed", "01 word count", "4-line idiomatic case-folded word frequency counter using group/map/order."),
    ("06-matrix-multiply.zed", "06 matrix multiply", "Pure dataflow dense matrix multiplication automatically eligible for multicore/GPU parallelization."),
    ("07-json-parser", "07 json parser", "Full recursive JSON parser demonstrating set-theoretic union types and failure-as-data recovery."),
    ("10-regex-matcher", "10 regex matcher", "Pure-Zed regular expression engine compiled cleanly through the acyclic dataflow kernel."),
    ("12-cyk-table.zed", "12 cyk table", "CYK context-free parsing dynamic programming table over indexed families."),
    ("13-union-find", "13 union find", "Disjoint-set union-find expressed without mutable places via flat arena state."),
    ("15-spreadsheet.zed", "15 spreadsheet", "26-line flagship L7 reactive spreadsheet engine with DBSP dirty-cone incremental recomputation."),
    ("16-game-tick.zed", "16 game tick", "Deterministic frame-stepped game simulation tick loop with explicit initial/next state."),
    ("17-sensor-pipeline.zed", "17 sensor pipeline", "Streaming sensor filtering and aggregation pipeline showcasing temporal waves."),
    ("18-socket-wordfreq.zed", "18 socket wordfreq", "Capability-gated streaming network word-frequency server over explicit PortCaps."),
    ("19-bank-ledger.zed", "19 bank ledger", "Transactional ledger enforcing exact invariants and disjoint failure-atom handling."),
    ("20-taint.zed", "20 taint tracking", "Static information-flow taint facet demo rejecting unsafe sinks at compile time."),
    ("23-join-zoo.zed", "23 join zoo", "Relational join combinators and key-aligned remapping across typed collections."),
    ("26-heat-stencil.zed", "26 heat stencil", "Iterative 2D heat-equation stencil computation demonstrating double-buffered dataflow."),
    ("30-client-server", "30 client server", "Multi-module client/server protocol example with typed capability boundaries."),
    ("31-typechecker", "31 typechecker", "Self-contained expression typechecker written in pure Zed."),
]

# Learning & Visualizer entries from zedpl.org
LEARNING_ENTRIES: list[dict[str, Any]] = [
    {
        "id": "zedpl/visualizers/dag",
        "name": "DAG Visualizer",
        "url": "https://zedpl.org/",
        "githubUrl": "https://github.com/ZedPL/zedpl.github.io/blob/main/visualizers/dag_viz.js",
        "desc": "Interactive value-dependency DAG visualizer on zedpl.org showing how Zed eliminates mutable places and derives parallelism.",
        "tags": ["visualizer", "dag", "interactive"],
    },
    {
        "id": "zedpl/visualizers/data",
        "name": "Data & Stream Visualizer",
        "url": "https://zedpl.org/",
        "githubUrl": "https://github.com/ZedPL/zedpl.github.io/blob/main/visualizers/data_viz.js",
        "desc": "Interactive visualizer illustrating collection transformations, streaming deltas, and incremental recomputation.",
        "tags": ["visualizer", "dbsp", "streams"],
    },
    {
        "id": "zedpl/visualizers/map-table",
        "name": "Map Table Visualizer",
        "url": "https://zedpl.org/",
        "githubUrl": "https://github.com/ZedPL/zedpl.github.io/blob/main/visualizers/map_table.js",
        "desc": "Interactive key-value table explorer for Zed remapping, joins, and ordered collection operations.",
        "tags": ["visualizer", "collections", "joins"],
    },
    {
        "id": "zedc/wiki/home",
        "name": "Zed Wiki (12 Guides)",
        "url": "https://github.com/ZedPL/zedc/wiki",
        "githubUrl": "https://github.com/ZedPL/zedc/wiki",
        "desc": "Comprehensive wiki ordered simplest-to-deepest: Multicore Dilemma, Features, CLI Reference, Partial Evaluation, Unified Memory Plan, Tooling/MCP, Verification, and Bootstrapping.",
        "tags": ["wiki", "guides", "learning"],
        "featured": True,
    },
    {
        "id": "zedc/wiki/multicore",
        "name": "Solving the Multicore Dilemma",
        "url": "https://github.com/ZedPL/zedc/wiki/Solving-the-Multicore-Dilemma",
        "githubUrl": "https://github.com/ZedPL/zedc/wiki/Solving-the-Multicore-Dilemma",
        "desc": "First-principles introduction to static value-dependency DAGs, automatic parallelization, and GC-free Perceus memory management.",
        "tags": ["wiki", "parallelism", "intro"],
    },
    {
        "id": "zedc/wiki/partial-eval",
        "name": "Partial Evaluation Guide",
        "url": "https://github.com/ZedPL/zedc/wiki/Partial-Evaluation",
        "githubUrl": "https://github.com/ZedPL/zedc/wiki/Partial-Evaluation",
        "desc": "Before/after walkthrough unifying static/dynamic checking, mix staging, Futamura projections, and TargetSpec binary collapse (536 B ELF).",
        "tags": ["wiki", "partial-eval", "futamura"],
    },
    {
        "id": "zedc/wiki/zedi-zedsh",
        "name": "zedi & zedsh Scripting Guide",
        "url": "https://github.com/ZedPL/zedc/wiki/Zedi-and-Zedsh",
        "githubUrl": "https://github.com/ZedPL/zedc/wiki/Zedi-and-Zedsh",
        "desc": "12 Bash-to-Zed examples covering backtick commands, single-stream pipes, structured options, and failure-as-data error handling.",
        "tags": ["wiki", "zedi", "zedsh", "shell"],
    },
    {
        "id": "zedc/wiki/unified-memory",
        "name": "Unified Memory Plan",
        "url": "https://github.com/ZedPL/zedc/wiki/Unified-Memory-Plan",
        "githubUrl": "https://github.com/ZedPL/zedc/wiki/Unified-Memory-Plan",
        "desc": "Deep dive into compile-time Perceus elision, certified RC specialization, inter-procedural SROA, RegionArena, and zero-RAM fusion.",
        "tags": ["wiki", "memory", "perceus"],
    },
    {
        "id": "zedc/docs/install",
        "name": "Installation & Packages",
        "url": "https://github.com/ZedPL/zedc/blob/main/INSTALL.md",
        "githubUrl": "https://github.com/ZedPL/zedc/blob/main/INSTALL.md",
        "desc": "Signed binary installation across macOS, Linux, Windows, Homebrew, COPR, .deb, Arch/Omarchy, Nix Flakes, Scoop, WinGet, Chocolatey, PyPI, and Docker.",
        "tags": ["install", "packages", "guide"],
    },
]


def curl_json(url: str) -> Any:
    cmd = ["curl", "-sL", "-H", "User-Agent: awesome-zed-builder", "-H", "Accept: application/vnd.github+json"]
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        cmd += ["-H", f"Authorization: Bearer {token}"]
    cmd.append(url)
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if r.returncode != 0 or not r.stdout.strip():
        return None
    try:
        return json.loads(r.stdout)
    except Exception:
        return None


def prefix_stats(blobs: list[dict[str, Any]], prefix: str) -> dict[str, int]:
    sub = [b for b in blobs if b["path"] == prefix or b["path"].startswith(prefix.rstrip("/") + "/")]
    zed_sub = [b for b in sub if b["path"].endswith(".zed")]
    total_bytes = sum(int(b.get("size") or 0) for b in sub)
    zed_bytes = sum(int(b.get("size") or 0) for b in zed_sub)
    return {
        "files": len(sub),
        "zedFiles": len(zed_sub),
        "bytes": total_bytes,
        "zedBytes": zed_bytes,
        "estLoc": round(zed_bytes / 38) if zed_bytes else round(total_bytes / 42),
    }


def fmt_num(n: int) -> str:
    return f"{n:,}"


def fmt_compact(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n / 1_000:.1f}k"
    return str(n)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--from-cache", action="store_true", help="Use cached JSON files in /tmp")
    args = ap.parse_args()

    org_cache = Path("/tmp/zedpl_org_repos.json")
    zedc_tree_cache = Path("/tmp/zedc_tree.json")
    libzed_tree_cache = Path("/tmp/libzed_tree.json")
    community_cache = Path("/tmp/zedpl_community.json")

    if not args.from_cache:
        print("Fetching ZedPL org repositories...", file=sys.stderr)
        org_repos = curl_json("https://api.github.com/orgs/ZedPL/repos?per_page=100")
        if isinstance(org_repos, list):
            org_cache.write_text(json.dumps(org_repos), encoding="utf-8")

        print("Fetching ZedPL/zedc git tree...", file=sys.stderr)
        zt = curl_json("https://api.github.com/repos/ZedPL/zedc/git/trees/main?recursive=1")
        if isinstance(zt, dict) and zt.get("tree"):
            zedc_tree_cache.write_text(json.dumps(zt), encoding="utf-8")

        print("Fetching ZedPL/libzed git tree...", file=sys.stderr)
        lt = curl_json("https://api.github.com/repos/ZedPL/libzed/git/trees/main?recursive=1")
        if isinstance(lt, dict) and lt.get("tree"):
            libzed_tree_cache.write_text(json.dumps(lt), encoding="utf-8")

        print("Searching GitHub for topic:zedpl community repos...", file=sys.stderr)
        comm = curl_json("https://api.github.com/search/repositories?q=topic:zedpl&sort=stars&order=desc&per_page=50")
        if isinstance(comm, dict) and isinstance(comm.get("items"), list):
            community_cache.write_text(json.dumps(comm["items"]), encoding="utf-8")

    org_repos = json.loads(org_cache.read_text(encoding="utf-8")) if org_cache.exists() else []
    zedc_tree = json.loads(zedc_tree_cache.read_text(encoding="utf-8")) if zedc_tree_cache.exists() else {"tree": []}
    libzed_tree = json.loads(libzed_tree_cache.read_text(encoding="utf-8")) if libzed_tree_cache.exists() else {"tree": []}
    community_items = json.loads(community_cache.read_text(encoding="utf-8")) if community_cache.exists() else []

    zedc_blobs = [x for x in zedc_tree.get("tree", []) if x.get("type") == "blob"]
    libzed_blobs = [x for x in libzed_tree.get("tree", []) if x.get("type") == "blob"]

    org_map = {r["full_name"].lower(): r for r in org_repos if isinstance(r, dict) and r.get("full_name")}
    zedc_pushed = (org_map.get("zedpl/zedc") or {}).get("pushed_at", "")
    libzed_pushed = (org_map.get("zedpl/libzed") or {}).get("pushed_at", "")
    zedc_stars = int((org_map.get("zedpl/zedc") or {}).get("stargazers_count") or 0)

    items: list[dict[str, Any]] = []

    # 1. Official ZedPL/* GitHub repositories
    for r in org_repos:
        fn = r.get("full_name", "")
        key = fn.lower()
        ov = OFFICIAL_REPO_OVERRIDES.get(key, {})
        stars = int(r.get("stargazers_count") or 0)
        forks = int(r.get("forks_count") or 0)
        # Measure real .zed share from tree if available
        if key == "zedpl/zedc":
            st = prefix_stats(zedc_blobs, "")
            total_b = sum(int(b.get("size") or 0) for b in zedc_blobs)
            zed_b = sum(int(b.get("size") or 0) for b in zedc_blobs if b["path"].endswith(".zed"))
            files_n = len(zedc_blobs)
            zed_n = sum(1 for b in zedc_blobs if b["path"].endswith(".zed"))
            share = round(zed_b / total_b, 3) if total_b else 0.72
            loc = round(zed_b / 38)
        elif key == "zedpl/libzed":
            total_b = sum(int(b.get("size") or 0) for b in libzed_blobs)
            zed_b = sum(int(b.get("size") or 0) for b in libzed_blobs if b["path"].endswith(".zed"))
            files_n = len(libzed_blobs)
            zed_n = sum(1 for b in libzed_blobs if b["path"].endswith(".zed"))
            share = round(zed_b / total_b, 3) if total_b else 0.98
            loc = round(zed_b / 38)
        elif key == "zedpl/genie":
            files_n, zed_n, share, loc = 179, 159, 0.89, round(1_768_897 / 38)
        elif key == "zedpl/zed-benchmarks":
            files_n, zed_n, share, loc = 740, 305, 0.41, round(2_365_160 / 38)
        else:
            files_n, zed_n, share, loc = 0, 0, 0.0, 0

        items.append({
            "id": fn,
            "name": ov.get("name") or r.get("name") or fn.split("/")[-1],
            "repo": fn,
            "owner": "ZedPL",
            "kind": "repo",
            "url": ov.get("homepage") or r.get("html_url") or f"https://github.com/{fn}",
            "githubUrl": r.get("html_url") or f"https://github.com/{fn}",
            "homepage": ov.get("homepage") or r.get("homepage") or "",
            "description": ov.get("description") or r.get("description") or f"Official ZedPL repository: {fn}",
            "category": ov.get("category") or "Official & Core",
            "tags": ov.get("tags") or ["official"],
            "stars": stars,
            "forks": forks,
            "files": files_n,
            "zedFiles": zed_n,
            "bytes": int(zed_n and round(loc * 38) or 0),
            "codeLines": loc,
            "zedShare": share,
            "language": "Zed" if share >= 0.4 else (r.get("language") or "Markdown"),
            "license": (r.get("license") or {}).get("spdx_id") if isinstance(r.get("license"), dict) else "MIT",
            "createdAt": r.get("created_at") or "",
            "pushedAt": r.get("pushed_at") or "",
            "official": True,
            "featured": bool(ov.get("featured")),
            "curated": True,
            "installCmd": ov.get("installCmd") or "",
            "cloneCmd": f"git clone https://github.com/{fn}.git",
        })

    # 2. Community repos tagged `zedpl` (excluding ZedPL org)
    for r in community_items:
        fn = r.get("full_name", "")
        if not fn or fn.lower().startswith("zedpl/"):
            continue
        desc = (r.get("description") or "").strip()
        if any(bad in desc.lower() for bad in ("zed editor", "zed extension", "syntax highlight for zed")):
            continue
        items.append({
            "id": fn,
            "name": r.get("name") or fn.split("/")[-1],
            "repo": fn,
            "owner": (r.get("owner") or {}).get("login") or fn.split("/")[0],
            "kind": "community",
            "url": r.get("html_url") or f"https://github.com/{fn}",
            "githubUrl": r.get("html_url") or f"https://github.com/{fn}",
            "homepage": r.get("homepage") or "",
            "description": desc or "Community project built with the ZedPL programming language.",
            "category": "Apps & Engines",
            "tags": ["community", "zedpl"] + (r.get("topics") or [])[:3],
            "stars": int(r.get("stargazers_count") or 0),
            "forks": int(r.get("forks_count") or 0),
            "files": 0,
            "zedFiles": 0,
            "bytes": 0,
            "codeLines": 0,
            "zedShare": 0.0,
            "language": r.get("language") or "Zed",
            "license": (r.get("license") or {}).get("spdx_id") if isinstance(r.get("license"), dict) else "",
            "createdAt": r.get("created_at") or "",
            "pushedAt": r.get("pushed_at") or "",
            "official": False,
            "featured": int(r.get("stargazers_count") or 0) >= 10,
            "curated": True,
            "installCmd": "",
            "cloneCmd": f"git clone https://github.com/{fn}.git",
        })

    # 3. Core Subsystems in ZedPL/zedc
    for s in CORE_SUBSYSTEMS:
        st = prefix_stats(zedc_blobs, s["path"])
        is_file = s["path"].endswith(".nix") or s["path"].endswith(".md")
        gh_kind = "blob" if is_file else "tree"
        items.append({
            "id": s["id"],
            "name": s["name"],
            "repo": "ZedPL/zedc",
            "owner": "zedc",
            "kind": "module",
            "url": f"https://github.com/ZedPL/zedc/{gh_kind}/main/{s['path']}",
            "githubUrl": f"https://github.com/ZedPL/zedc/{gh_kind}/main/{s['path']}",
            "homepage": "",
            "description": s["desc"],
            "category": s["category"],
            "tags": s["tags"],
            "stars": zedc_stars,
            "forks": 0,
            "files": st["files"],
            "zedFiles": st["zedFiles"],
            "bytes": st["bytes"],
            "codeLines": st["estLoc"],
            "zedShare": round(st["zedBytes"] / st["bytes"], 3) if st["bytes"] else 0.0,
            "language": "Lean 4" if "lean" in s["path"] else ("Zed" if st["zedFiles"] > 0 else "Config"),
            "license": "MIT",
            "createdAt": "2026-10-25T11:56:41Z",
            "pushedAt": zedc_pushed,
            "official": False,
            "featured": bool(s.get("featured")),
            "curated": True,
            "installCmd": "",
            "cloneCmd": f"git clone https://github.com/ZedPL/zedc.git && ls zedc/{s['path']}",
        })

    # 4. Specification chapters & authoring prompt
    for sp in SPEC_ENTRIES:
        st = prefix_stats(zedc_blobs, sp.get("prefix") or sp["path"])
        items.append({
            "id": sp["id"],
            "name": sp["name"],
            "repo": "ZedPL/zedc",
            "owner": "design",
            "kind": "spec",
            "url": f"https://github.com/ZedPL/zedc/blob/main/{sp['path']}",
            "githubUrl": f"https://github.com/ZedPL/zedc/blob/main/{sp['path']}",
            "homepage": "",
            "description": sp["desc"],
            "category": "Specification & Guides",
            "tags": sp["tags"],
            "stars": zedc_stars,
            "forks": 0,
            "files": st["files"],
            "zedFiles": 0,
            "bytes": st["bytes"],
            "codeLines": st["estLoc"],
            "zedShare": 0.0,
            "language": "Markdown",
            "license": "MIT",
            "createdAt": "2026-10-25T11:56:41Z",
            "pushedAt": zedc_pushed,
            "official": False,
            "featured": bool(sp.get("featured")),
            "curated": True,
            "installCmd": "zedc skill --full" if "authoring" in sp["id"] else "",
            "cloneCmd": f"git clone https://github.com/ZedPL/zedc.git && open zedc/{sp['path']}",
        })

    # 5. zed/lib/* pure-Zed packages
    for pkg, (cat, desc, tags, feat) in ZEDC_LIB_META.items():
        path = f"zed/lib/{pkg}"
        st = prefix_stats(zedc_blobs, path)
        if st["files"] == 0:
            continue
        items.append({
            "id": f"zedc/lib/{pkg}",
            "name": f"zed.lib.{pkg}",
            "repo": "ZedPL/zedc",
            "owner": "zed/lib",
            "kind": "library",
            "url": f"https://github.com/ZedPL/zedc/tree/main/{path}",
            "githubUrl": f"https://github.com/ZedPL/zedc/tree/main/{path}",
            "homepage": "",
            "description": desc,
            "category": cat,
            "tags": tags,
            "stars": zedc_stars,
            "forks": 0,
            "files": st["files"],
            "zedFiles": st["zedFiles"],
            "bytes": st["bytes"],
            "codeLines": st["estLoc"],
            "zedShare": round(st["zedBytes"] / st["bytes"], 3) if st["bytes"] else 1.0,
            "language": "Zed",
            "license": "MIT",
            "createdAt": "2026-10-25T11:56:41Z",
            "pushedAt": zedc_pushed,
            "official": False,
            "featured": feat,
            "curated": feat or st["zedFiles"] >= 6,
            "installCmd": "",
            "cloneCmd": f"git clone https://github.com/ZedPL/zedc.git && ls zedc/{path}",
        })

    # 6. Additional highlighted libzed/src/* packages
    for pkg, (cat, desc, tags, feat) in LIBZED_EXTRA_META.items():
        path = f"src/{pkg}"
        st = prefix_stats(libzed_blobs, path)
        if st["files"] == 0:
            continue
        items.append({
            "id": f"libzed/{pkg}",
            "name": f"libzed.{pkg}",
            "repo": "ZedPL/libzed",
            "owner": "libzed",
            "kind": "library",
            "url": f"https://github.com/ZedPL/libzed/tree/main/{path}",
            "githubUrl": f"https://github.com/ZedPL/libzed/tree/main/{path}",
            "homepage": "",
            "description": desc,
            "category": cat,
            "tags": tags,
            "stars": int((org_map.get("zedpl/libzed") or {}).get("stargazers_count") or 0),
            "forks": 0,
            "files": st["files"],
            "zedFiles": st["zedFiles"],
            "bytes": st["bytes"],
            "codeLines": st["estLoc"],
            "zedShare": round(st["zedBytes"] / st["bytes"], 3) if st["bytes"] else 1.0,
            "language": "Zed",
            "license": "MIT",
            "createdAt": "2026-11-10T04:31:01Z",
            "pushedAt": libzed_pushed,
            "official": False,
            "featured": feat,
            "curated": True,
            "installCmd": "",
            "cloneCmd": f"git clone https://github.com/ZedPL/libzed.git && ls libzed/{path}",
        })

    # 7. Reference Corpus programs
    for target, name, desc in CORPUS_HIGHLIGHTS:
        path = f"zed/corpus/{target}"
        st = prefix_stats(zedc_blobs, path)
        if st["files"] == 0:
            continue
        gh_kind = "blob" if target.endswith(".zed") else "tree"
        items.append({
            "id": f"zedc/corpus/{target.replace('.zed', '')}",
            "name": name,
            "repo": "ZedPL/zedc",
            "owner": "corpus",
            "kind": "corpus",
            "url": f"https://github.com/ZedPL/zedc/{gh_kind}/main/{path}",
            "githubUrl": f"https://github.com/ZedPL/zedc/{gh_kind}/main/{path}",
            "homepage": "https://zedpl.org/",
            "description": desc,
            "category": "Reference Corpus",
            "tags": ["corpus", "example", "pure-zed"],
            "stars": zedc_stars,
            "forks": 0,
            "files": st["files"],
            "zedFiles": st["zedFiles"],
            "bytes": st["bytes"],
            "codeLines": st["estLoc"],
            "zedShare": 1.0,
            "language": "Zed",
            "license": "MIT",
            "createdAt": "2026-10-25T11:56:41Z",
            "pushedAt": zedc_pushed,
            "official": False,
            "featured": target in ("01-word-count.zed", "15-spreadsheet.zed"),
            "curated": True,
            "installCmd": f"zedc build --strip zed/corpus/{target}" if target.endswith(".zed") else "",
            "cloneCmd": f"git clone https://github.com/ZedPL/zedc.git && zedi zedc/{path}" if target.endswith(".zed") else f"git clone https://github.com/ZedPL/zedc.git && ls zedc/{path}",
        })

    # 8. Learning, Wiki & Visualizers
    for le in LEARNING_ENTRIES:
        items.append({
            "id": le["id"],
            "name": le["name"],
            "repo": "ZedPL/zedc" if "zedc" in le["id"] else "ZedPL/zedpl.github.io",
            "owner": "docs",
            "kind": "learning",
            "url": le["url"],
            "githubUrl": le["githubUrl"],
            "homepage": le["url"],
            "description": le["desc"],
            "category": "Learning & Visualizers",
            "tags": le["tags"],
            "stars": zedc_stars,
            "forks": 0,
            "files": 0,
            "zedFiles": 0,
            "bytes": 0,
            "codeLines": 0,
            "zedShare": 0.0,
            "language": "Docs",
            "license": "MIT",
            "createdAt": "2026-12-08T17:05:24Z",
            "pushedAt": zedc_pushed,
            "official": False,
            "featured": bool(le.get("featured")),
            "curated": True,
            "installCmd": "",
            "cloneCmd": "",
        })

    # Compute exact top-level ecosystem stats (deduplicated from git trees, never double-counted)
    zedc_zed_count = sum(1 for b in zedc_blobs if b["path"].endswith(".zed"))
    zedc_zed_bytes = sum(int(b.get("size") or 0) for b in zedc_blobs if b["path"].endswith(".zed"))
    libzed_zed_count = sum(1 for b in libzed_blobs if b["path"].endswith(".zed"))
    libzed_zed_bytes = sum(int(b.get("size") or 0) for b in libzed_blobs if b["path"].endswith(".zed"))
    lean_count = sum(1 for b in zedc_blobs if b["path"].startswith("verify/lean/") and b["path"].endswith(".lean"))
    bench_pairs = len(set(b["path"].split("/")[2] for b in zedc_blobs if b["path"].startswith("benchmarks/c_vs_zed/") and len(b["path"].split("/")) > 3))

    total_zed_files = zedc_zed_count + libzed_zed_count + 305 + 159  # +zed-benchmarks +genie
    total_zed_bytes = zedc_zed_bytes + libzed_zed_bytes + 2_365_160 + 1_768_897
    total_est_loc = round(total_zed_bytes / 38)

    # Subsystem breakdown chart (bytes in MB/KB, strictly from zedc_blobs)
    subsystem_sizes = [
        {"label": "Self-Hosted Compiler (zed/selfhost)", "bytes": prefix_stats(zedc_blobs, "zed/selfhost")["bytes"], "files": prefix_stats(zedc_blobs, "zed/selfhost")["files"]},
        {"label": "Lean 4 Proofs (verify/lean)", "bytes": prefix_stats(zedc_blobs, "verify/lean")["bytes"], "files": lean_count},
        {"label": "Backends & Linkers (zed/backend)", "bytes": prefix_stats(zedc_blobs, "zed/backend")["bytes"], "files": prefix_stats(zedc_blobs, "zed/backend")["files"]},
        {"label": "Benchmarks (benchmarks/)", "bytes": prefix_stats(zedc_blobs, "benchmarks")["bytes"], "files": prefix_stats(zedc_blobs, "benchmarks")["files"]},
        {"label": "Pure-Zed Stdlib (zed/lib)", "bytes": prefix_stats(zedc_blobs, "zed/lib")["bytes"], "files": prefix_stats(zedc_blobs, "zed/lib")["files"]},
        {"label": "libzed Packages (ZedPL/libzed)", "bytes": sum(int(b.get("size") or 0) for b in libzed_blobs), "files": len(libzed_blobs)},
        {"label": "Tooling & LSP (zed/tooling)", "bytes": prefix_stats(zedc_blobs, "zed/tooling")["bytes"], "files": prefix_stats(zedc_blobs, "zed/tooling")["files"]},
        {"label": "Language Spec (design/)", "bytes": prefix_stats(zedc_blobs, "design")["bytes"], "files": prefix_stats(zedc_blobs, "design")["files"]},
    ]

    # Top zed/lib packages chart
    top_lib = sorted(
        [
            {"label": pkg, "files": prefix_stats(zedc_blobs, f"zed/lib/{pkg}")["zedFiles"], "bytes": prefix_stats(zedc_blobs, f"zed/lib/{pkg}")["bytes"]}
            for pkg in ZEDC_LIB_META
        ],
        key=lambda x: -x["bytes"],
    )[:10]

    cat_counts = Counter(x["category"] for x in items)
    official_repos_count = sum(1 for x in items if x["official"])
    total_org_stars = sum(int(r.get("stargazers_count") or 0) for r in org_repos if isinstance(r, dict))

    # Stable ordering: official first, then featured, then stars, then files, then name
    items.sort(key=lambda x: (
        0 if x["official"] else 1,
        0 if x["featured"] else 1,
        -x["stars"],
        -x["zedFiles"],
        -x["bytes"],
        x["name"].lower(),
    ))

    meta = {
        "updatedAt": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "coreRelease": CORE_VERSION,
        "coreStars": zedc_stars,
        "totalOrgStars": total_org_stars,
        "officialRepos": official_repos_count,
        "totalEntries": len(items),
        "curatedCount": sum(1 for x in items if x["curated"]),
        "featuredCount": sum(1 for x in items if x["featured"]),
        "totalZedFiles": total_zed_files,
        "totalEstLoc": total_est_loc,
        "leanProofFiles": lean_count,
        "specChapters": 36,
        "specParts": 7,
        "corpusPrograms": 31,
        "benchSuites": bench_pairs,
        "categories": [{"name": c, "count": cat_counts[c]} for c in CATEGORY_ORDER if cat_counts[c] > 0],
        "subsystemSizes": subsystem_sizes,
        "topLibPackages": top_lib,
    }

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    SITE_DIR.mkdir(parents=True, exist_ok=True)

    featured_items = [x for x in items if x["featured"]]
    payload = {"meta": meta, "items": items}

    (DATA_DIR / "repos.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    (DATA_DIR / "featured.json").write_text(json.dumps(featured_items, indent=2), encoding="utf-8")
    (SITE_DIR / "data.json").write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")

    # Generate README.md
    readme = generate_readme(meta, items, featured_items)
    (ROOT / "README.md").write_text(readme, encoding="utf-8")

    print(
        f"Built Awesome Zed: {len(items)} entries ({meta['officialRepos']} official repos, "
        f"{meta['featuredCount']} featured), {total_zed_files:,} .zed files, "
        f"~{fmt_compact(total_est_loc)} est. LOC, {lean_count} Lean 4 files, {bench_pairs} c_vs_zed benchmarks.",
        file=sys.stderr,
    )


def generate_readme(meta: dict[str, Any], items: list[dict[str, Any]], featured: list[dict[str, Any]]) -> str:
    lines: list[str] = []
    lines.append('<div align="center">')
    lines.append("")
    lines.append('<img src="site/favicon.svg" alt="Awesome Zed" width="88" height="88">')
    lines.append("")
    lines.append('# Awesome Zed [![Awesome](https://awesome.re/badge.svg)](https://awesome.re)')
    lines.append("")
    lines.append('**A curated index and live interactive website for the [Zed](https://github.com/ZedPL/zedc) programming language (`ZedPL`)**<br><sub>Deterministic, race-free, pause-free dataflow systems &amp; numerical programming — automatic parallelism, Perceus `RC == 1` reuse, and Lean 4 verified soundness models.</sub>')
    lines.append("")
    lines.append(
        f'[![Live Website](https://img.shields.io/badge/Live%20Website-Explore%20Directory-0284c7?style=for-the-badge&logo=githubpages&logoColor=white)]({AWESOME_SITE_URL}) '
        f'[![Submit a Repo](https://img.shields.io/badge/Submit%20a%20Repo-Get%20Listed-0f172a?style=for-the-badge&logo=github&logoColor=white)]({AWESOME_REPO_URL}/issues/new?template=submit-project.yml)'
    )
    lines.append("")
    lines.append(
        f'![Official Repos](https://img.shields.io/badge/official%20repos-{meta["officialRepos"]}-0284c7?style=flat-square) '
        f'![Indexed Entries](https://img.shields.io/badge/entries-{meta["totalEntries"]}-4f46e5?style=flat-square) '
        f'![Zed Files](https://img.shields.io/badge/.zed%20files-{fmt_compact(meta["totalZedFiles"])}-0369a1?style=flat-square) '
        f'![Lean 4](https://img.shields.io/badge/Lean%204%20files-{meta["leanProofFiles"]}-1e293b?style=flat-square) '
        f'![Core](https://img.shields.io/badge/core-{meta["coreRelease"]}-334155?style=flat-square) '
        f'![License](https://img.shields.io/badge/license-MIT-475569?style=flat-square)'
    )
    lines.append("")
    lines.append(
        f'[**Browse Website**]({AWESOME_SITE_URL}) · '
        '[Featured](#featured-spotlight) · '
        '[Categories](#contents) · '
        '[Quick Install](#installation) · '
        f'[Official Spec]({REPO_URL}/blob/main/design/README.md) · '
        f'[zedpl.org]({SITE_URL})'
    )
    lines.append("")
    lines.append("</div>")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Ecosystem Snapshot")
    lines.append("")
    lines.append(
        "> **Zed (`ZedPL`)** removes the ability to read the \"current\" value of a mutable place, turning every program into an explicit, acyclic value-dependency DAG. "
        "That single premise yields automatic multicore/GPU parallelism, zero data races, pause-free Perceus reference counting, bit-identical reductions, set-theoretic failure-as-data typing (`T | #atom`), and DBSP incremental reactivity."
    )
    lines.append("")
    lines.append("| Official Repos | Indexed Modules | `.zed` Source Files | Lean 4 Files | `c_vs_zed` Suites | Core Release |")
    lines.append("|:---:|:---:|:---:|:---:|:---:|:---:|")
    lines.append(
        f'| **{meta["officialRepos"]}** | **{meta["totalEntries"]}** | **{fmt_num(meta["totalZedFiles"])}** '
        f'| **{meta["leanProofFiles"]}** | **{meta["benchSuites"]}** | **`{meta["coreRelease"]}`** |'
    )
    lines.append("")
    lines.append("## Interactive Website")
    lines.append("")
    lines.append(f"Explore every repository, library, spec chapter, proof suite, and corpus program in the zero-dependency web app at **[{AWESOME_SITE_URL}]({AWESOME_SITE_URL})**:")
    lines.append("")
    lines.append("- **Instant Search & Scope Filtering** — fuzzy search (`/` shortcut), `Curated` / `Official Repos` / `All` toggle, and 9 category pills with live counts.")
    lines.append("- **Interactive Zed Code Preview** — switch between `01-word-count.zed` (4 lines) and `15-spreadsheet.zed` (26-line DBSP reactive sheet) directly in the hero.")
    lines.append("- **Live Ecosystem Visualizations** — codebase size breakdown across `zedc`/`libzed` subsystems and top pure-Zed standard library packages.")
    lines.append("- **Grid & Table Views + Share Card Kit** — sort by Stars, `.zed` Files, Size, or Name; open any entry for metrics, clone commands, and downloadable 1200×630 PNG share cards.")
    lines.append("- **Sky & Indigo Light/Dark Themes** — matches `zedpl.org` identity and respects system color scheme with a manual override.")
    lines.append("")
    lines.append("## Installation")
    lines.append("")
    lines.append("Install signed binaries for **`zedc`** (compiler/LSP/MCP), **`zedi`** (JIT interpreter/REPL), and **`zedsh`** (Zed-syntax shell):")
    lines.append("")
    lines.append("```sh")
    lines.append("# macOS & Linux (x86_64 & aarch64)")
    lines.append("curl -fsSL https://zedpl.org/install.sh | sh")
    lines.append("")
    lines.append("# Verify")
    lines.append("zedc --version && zedi --version && zedsh --version")
    lines.append("```")
    lines.append("")
    lines.append("## Featured Spotlight")
    lines.append("")
    lines.append("| Project / Module | Category | Kind | Size / Files | Description |")
    lines.append("|---|---|---|---:|---|")
    for x in featured[:20]:
        badge = " `official`" if x["official"] else ""
        size_txt = f"★ {fmt_num(x['stars'])}" if x["kind"] == "repo" else (f"{x['zedFiles']} `.zed`" if x["zedFiles"] > 0 else (f"{x['files']} {'file' if x['files'] == 1 else 'files'}" if x["files"] > 0 else "Guide"))
        lines.append(f'| **[{x["name"]}]({x["url"]})**{badge} | {x["category"]} | `{x["kind"]}` | {size_txt} | {x["description"]} |')
    lines.append("")
    lines.append("## Contents")
    lines.append("")
    toc_parts = []
    for cat in meta["categories"]:
        slug = re.sub(r"[^a-z0-9]+", "-", cat["name"].lower()).strip("-")
        toc_parts.append(f'[{cat["name"]}](#{slug}) ({cat["count"]})')
    lines.append(" · ".join(toc_parts))
    lines.append("")

    for cat in meta["categories"]:
        cname = cat["name"]
        cat_items = [x for x in items if x["category"] == cname]
        lines.append(f"## {cname}")
        lines.append("")
        for x in cat_items:
            off = " `official`" if x["official"] else ""
            meta_bits = []
            if x["kind"] == "repo" and x["stars"] > 0:
                meta_bits.append(f"★ {fmt_num(x['stars'])}")
            if x["zedFiles"] > 0:
                meta_bits.append(f"`{x['zedFiles']} .zed`")
            elif x["files"] > 0:
                meta_bits.append(f"`{x['files']} {'file' if x['files'] == 1 else 'files'}`")
            if x["codeLines"] > 0:
                meta_bits.append(f"`~{fmt_compact(x['codeLines'])} LOC`")
            suffix = (" · " + " · ".join(meta_bits)) if meta_bits else ""
            lines.append(f'- **[{x["name"]}]({x["url"]})**{off} — {x["description"]}{suffix}')
        lines.append("")

    lines.append("## How to Get Your Repo Added")
    lines.append("")
    lines.append(f"1. Add the **`zedpl`** topic to your public GitHub repository for automatic daily discovery (`06:00 UTC`).")
    lines.append(f"2. Or [open a submission issue]({AWESOME_REPO_URL}/issues/new?template=submit-project.yml) to be added and reviewed for Featured Spotlight.")
    lines.append("3. Please ensure your project targets the **ZedPL dataflow programming language** (`ZedPL/zedc`), not the Zed code editor (`zed-industries/zed`).")
    lines.append("")
    lines.append("## License")
    lines.append("")
    lines.append("[MIT](LICENSE) — Community curated index, independent of the ZedPL maintainers.")
    lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    main()
