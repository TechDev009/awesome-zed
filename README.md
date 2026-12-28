<div align="center">

<img src="site/favicon.svg" alt="Awesome Zed" width="88" height="88">

# Awesome Zed [![Awesome](https://awesome.re/badge.svg)](https://awesome.re)

**A curated index and live interactive website for the [Zed](https://github.com/ZedPL/zedc) programming language (`ZedPL`)**<br><sub>Deterministic, race-free, pause-free dataflow systems &amp; numerical programming — automatic parallelism, Perceus `RC == 1` reuse, and Lean 4 verified soundness models.</sub>

[![Live Website](https://img.shields.io/badge/Live%20Website-Explore%20Directory-0284c7?style=for-the-badge&logo=githubpages&logoColor=white)](https://techdev009.github.io/awesome-zed/) [![Submit a Repo](https://img.shields.io/badge/Submit%20a%20Repo-Get%20Listed-0f172a?style=for-the-badge&logo=github&logoColor=white)](https://github.com/TechDev009/awesome-zed/issues/new?template=submit-project.yml)

![Official Repos](https://img.shields.io/badge/official%20repos-9-0284c7?style=flat-square) ![Indexed Entries](https://img.shields.io/badge/entries-114-4f46e5?style=flat-square) ![Zed Files](https://img.shields.io/badge/.zed%20files-19.2k-0369a1?style=flat-square) ![Lean 4](https://img.shields.io/badge/Lean%204%20files-1268-1e293b?style=flat-square) ![Core](https://img.shields.io/badge/core-v0.9.0-334155?style=flat-square) ![License](https://img.shields.io/badge/license-MIT-475569?style=flat-square)

[**Browse Website**](https://techdev009.github.io/awesome-zed/) · [Featured](#featured-spotlight) · [Categories](#contents) · [Quick Install](#installation) · [Official Spec](https://github.com/ZedPL/zedc/blob/main/design/README.md) · [zedpl.org](https://zedpl.org/)

</div>

---

## Ecosystem Snapshot

> **Zed (`ZedPL`)** removes the ability to read the "current" value of a mutable place, turning every program into an explicit, acyclic value-dependency DAG. That single premise yields automatic multicore/GPU parallelism, zero data races, pause-free Perceus reference counting, bit-identical reductions, set-theoretic failure-as-data typing (`T | #atom`), and DBSP incremental reactivity.

| Official Repos | Indexed Modules | `.zed` Source Files | Lean 4 Files | `c_vs_zed` Suites | Core Release |
|:---:|:---:|:---:|:---:|:---:|:---:|
| **9** | **114** | **19,196** | **1268** | **739** | **`v0.9.0`** |

## Interactive Website

Explore every repository, library, spec chapter, proof suite, and corpus program in the zero-dependency web app at **[https://techdev009.github.io/awesome-zed/](https://techdev009.github.io/awesome-zed/)**:

- **Instant Search & Scope Filtering** — fuzzy search (`/` shortcut), `Curated` / `Official Repos` / `All` toggle, and 9 category pills with live counts.
- **Interactive Zed Code Preview** — switch between `01-word-count.zed` (4 lines) and `15-spreadsheet.zed` (26-line DBSP reactive sheet) directly in the hero.
- **Live Ecosystem Visualizations** — codebase size breakdown across `zedc`/`libzed` subsystems and top pure-Zed standard library packages.
- **Grid & Table Views + Share Card Kit** — sort by Stars, `.zed` Files, Size, or Name; open any entry for metrics, clone commands, and downloadable 1200×630 PNG share cards.
- **Sky & Indigo Light/Dark Themes** — matches `zedpl.org` identity and respects system color scheme with a manual override.

## Installation

Install signed binaries for **`zedc`** (compiler/LSP/MCP), **`zedi`** (JIT interpreter/REPL), and **`zedsh`** (Zed-syntax shell):

```sh
# macOS & Linux (x86_64 & aarch64)
curl -fsSL https://zedpl.org/install.sh | sh

# Verify
zedc --version && zedi --version && zedsh --version
```

## Featured Spotlight

| Project / Module | Category | Kind | Size / Files | Description |
|---|---|---|---:|---|
| **[zedc](https://zedpl.org/)** `official` | Official & Core | `repo` | ★ 364 | Self-hosted Zed dataflow compiler, verifier, formatter, LSP, 20-tool MCP server, native/WASM/GPU backends, and Perceus runtime. |
| **[make-no-mistakes](https://github.com/ZedPL/make-no-mistakes)** `official` | Tooling & Packaging | `repo` | ★ 116 | Hierarchical task-DAG methodology, LLM agent skill, and zero-Node native Rust live visualizer created to track Zed compiler engineering. |
| **[libzed](https://github.com/ZedPL/libzed)** `official` | Standard & Core Libraries | `repo` | ★ 3 | Pure-Zed standard library organized across 44 domain packages with zero ambient capabilities by default (core, math, algo, text, net, crypto, ml, vfs). |
| **[zed-benchmarks](https://github.com/ZedPL/zed-benchmarks)** `official` | Benchmarks | `repo` | ★ 2 | Reproducible cross-language compute (9x8 + bddicken) and multi-protocol HttpArena benchmarks with pure-Zed SVG charting via libzed.charting. |
| **[Genie](https://github.com/ZedPL/genie)** `official` | Apps & Engines | `repo` | ★ 1 | Pure-Zed captive parallel browser engine with HTML/CSS/layout, ES2024+ Futamura-PE JS VM, Pareto-95 Web APIs, Wasm target, and CDP-free @eN DOM compaction. |
| **[zedpl.org](https://zedpl.org/)** `official` | Learning & Visualizers | `repo` | ★ 0 | Interactive browser playground featuring 26 runnable lessons, live symbol hover inspector, Show values toggle, benchmarks gallery, and 3 visualizers. |
| **[zed/selfhost](https://github.com/ZedPL/zedc/tree/main/zed/selfhost)** | Official & Core | `module` | 11001 `.zed` | Pure-Zed self-hosting compiler front-end, type/domain checker, partial evaluator, and IR pipeline. |
| **[zed/backend](https://github.com/ZedPL/zedc/tree/main/zed/backend)** | Official & Core | `module` | 1417 `.zed` | Zero-SDK pure-Zed native backends and linkers targeting Linux/macOS/Windows x86_64 & aarch64, WASI Preview 1, and CUDA/SPIR-V GPUs. |
| **[c_vs_zed Suite](https://github.com/ZedPL/zedc/tree/main/benchmarks/c_vs_zed)** | Benchmarks | `module` | 822 `.zed` | Massive comparative benchmark suite pitting pure Zed against GCC -O3 C across algorithms, crypto, compression, chess, audio, ML, and networking. |
| **[zed.lib.math](https://github.com/ZedPL/zedc/tree/main/zed/lib/math)** | Standard & Core Libraries | `library` | 177 `.zed` | Exact number theory, linear algebra, floating-point utilities, and numerical analysis primitives in pure Zed. |
| **[zed.lib.net](https://github.com/ZedPL/zedc/tree/main/zed/lib/net)** | Standard & Core Libraries | `library` | 124 `.zed` | Multi-protocol pure-Zed networking stack: HTTP/1.1, HTTP/2 + HPACK, HTTP/3 + QPACK over QUIC, gRPC, TLS 1.3, and WebSockets. |
| **[zed.lib.crypto](https://github.com/ZedPL/zedc/tree/main/zed/lib/crypto)** | Standard & Core Libraries | `library` | 56 `.zed` | Constant-time cryptographic primitives including SHA, BLAKE3, ChaCha20-Poly1305, AES-GCM, and @cryptosafe modules. |
| **[zed.lib.ml](https://github.com/ZedPL/zedc/tree/main/zed/lib/ml)** | AI, ML & Verification | `library` | 52 `.zed` | Pure-Zed machine learning kernels, tensor ops, autograd helpers, and compiler-pushdown neural primitives. |
| **[zed.lib.gfx](https://github.com/ZedPL/zedc/tree/main/zed/lib/gfx)** | Standard & Core Libraries | `library` | 40 `.zed` | Pure-Zed graphics primitives, vector rendering, layout math, and GPU-friendly buffers. |
| **[lsp_core & handlers](https://github.com/ZedPL/zedc/tree/main/zed/tooling/lsp_core)** | Tooling & Packaging | `module` | 19 `.zed` | RP-DAG incremental Language Server core powering diagnostics, formatting, hover types, and typed AST search. |
| **[zed.lib.dataframe](https://github.com/ZedPL/zedc/tree/main/zed/lib/dataframe)** | Standard & Core Libraries | `library` | 14 `.zed` | Columnar dataframe operations, typed relational joins, and vectorized aggregations in pure Zed. |
| **[zed.lib.db](https://github.com/ZedPL/zedc/tree/main/zed/lib/db)** | Standard & Core Libraries | `library` | 9 `.zed` | Embedded storage engines, B-tree indexes, WAL recovery, and relational query primitives. |
| **[agent_api (MCP Server)](https://github.com/ZedPL/zedc/tree/main/zed/tooling/agent_api)** | AI, ML & Verification | `module` | 7 `.zed` | LSP-backed AI agent interface supporting zedc mcp (20 tools) for diagnostics, formatting, AST matching, and verified edits. |
| **[15 spreadsheet](https://github.com/ZedPL/zedc/blob/main/zed/corpus/15-spreadsheet.zed)** | Reference Corpus | `corpus` | 1 `.zed` | 26-line flagship L7 reactive spreadsheet engine with DBSP dirty-cone incremental recomputation. |
| **[01 word count](https://github.com/ZedPL/zedc/blob/main/zed/corpus/01-word-count.zed)** | Reference Corpus | `corpus` | 1 `.zed` | 4-line idiomatic case-folded word frequency counter using group/map/order. |

## Contents

[Official & Core](#official-core) (5) · [Specification & Guides](#specification-guides) (9) · [Standard & Core Libraries](#standard-core-libraries) (44) · [AI, ML & Verification](#ai-ml-verification) (11) · [Apps & Engines](#apps-engines) (5) · [Reference Corpus](#reference-corpus) (16) · [Tooling & Packaging](#tooling-packaging) (11) · [Benchmarks](#benchmarks) (2) · [Learning & Visualizers](#learning-visualizers) (11)

## Official & Core

- **[zedc](https://zedpl.org/)** `official` — Self-hosted Zed dataflow compiler, verifier, formatter, LSP, 20-tool MCP server, native/WASM/GPU backends, and Perceus runtime. · ★ 364 · `17850 .zed` · `~6.2M LOC`
- **[zed/selfhost](https://github.com/ZedPL/zedc/tree/main/zed/selfhost)** — Pure-Zed self-hosting compiler front-end, type/domain checker, partial evaluator, and IR pipeline. · `11001 .zed` · `~3.5M LOC`
- **[zed/backend](https://github.com/ZedPL/zedc/tree/main/zed/backend)** — Zero-SDK pure-Zed native backends and linkers targeting Linux/macOS/Windows x86_64 & aarch64, WASI Preview 1, and CUDA/SPIR-V GPUs. · `1417 .zed` · `~557.6k LOC`
- **[zed/prelude](https://github.com/ZedPL/zedc/tree/main/zed/prelude)** — Embedded standard prelude (core, math, text, algebras, linalg, codec, codec_text, codec_bin, coll_search). · `386 .zed` · `~144.0k LOC`
- **[zed/grammar](https://github.com/ZedPL/zedc/tree/main/zed/grammar)** — Normative PEG grammars (lexical.peg, syntax.peg, notation.peg) defining the exact Zed syntactic acceptance boundary. · `4 files` · `~1.3k LOC`

## Specification & Guides

- **[ZED_AUTHORING_PROMPT](https://github.com/ZedPL/zedc/blob/main/design/ZED_AUTHORING_PROMPT.md)** — Canonical DotAssign idiomatic Zed quick-reference and LLM system prompt (also served verbatim by `zedc skill --full`). · `1 file` · `~1.9k LOC`
- **[Zed Specification Index](https://github.com/ZedPL/zedc/blob/main/design/README.md)** — Authoritative 7-part, 36-chapter specification map covering philosophy, PEG grammar, 7-generator kernel, set-theoretic types, Perceus runtime, and tooling. · `1 file` · `~488 LOC`
- **[Part V — Compilation & Runtime](https://github.com/ZedPL/zedc/blob/main/design/05-compilation-and-runtime/README.md)** — ZIR, interleaved check+PE DAG, optimization certificates, native/WASM/GPU codegen, Perceus RC=1 reuse, Unified Memory Plan, and Futamura staging. · `13 files` · `~11.3k LOC`
- **[Part III — Core Calculus & DBSP](https://github.com/ZedPL/zedc/blob/main/design/03-core-calculus-and-semantics/README.md)** — 7-generator kernel (fam, reindex, discard, fold, fix, gen, port), values, keypaths, DotAssign blocks, DBSP streams, and capability ports. · `17 files` · `~10.1k LOC`
- **[Part IV — Types & Verification](https://github.com/ZedPL/zedc/blob/main/design/04-type-system-and-verification/README.md)** — Set-theoretic failure-as-data types, polynomial domain solvers, narrowing, units/taint/@cryptosafe facets, IEEE/approx numerics, and contracts. · `9 files` · `~8.1k LOC`
- **[Part VI — Tooling, zedi & zedsh](https://github.com/ZedPL/zedc/blob/main/design/06-tooling-and-architecture/README.md)** — 6-layer acyclic compiler architecture, self-hosting bootstrap, zedi/zedsh shell semantics, and typed ${...} AST pattern matching. · `7 files` · `~5.7k LOC`
- **[Part II — Lexical & Syntax](https://github.com/ZedPL/zedc/blob/main/design/02-lexical-and-syntax/README.md)** — UTF-8 NFC & Bidi ban, 36 keywords, PEG surface grammar, 15-tier expression ladder, kernel desugaring, and 110-col canonical formatting. · `4 files` · `~2.4k LOC`
- **[Part VII — Bibliography](https://github.com/ZedPL/zedc/blob/main/design/07-references/bibliography.md)** — Primary research citations across dataflow, set-theoretic types, abstract interpretation, Perceus RC, DBSP, e-graphs, and numerical error analysis. · `2 files` · `~1.4k LOC`
- **[Part I — Philosophy & Overview](https://github.com/ZedPL/zedc/blob/main/design/01-philosophy-and-overview/README.md)** — Fundamental acyclic DAG principle, design goals G1–G10, pillars P1–P13, Universal Partial Evaluation, and 20-program power gallery. · `4 files` · `~1.3k LOC`

## Standard & Core Libraries

- **[libzed](https://github.com/ZedPL/libzed)** `official` — Pure-Zed standard library organized across 44 domain packages with zero ambient capabilities by default (core, math, algo, text, net, crypto, ml, vfs). · ★ 3 · `882 .zed` · `~242.8k LOC`
- **[zed.lib.math](https://github.com/ZedPL/zedc/tree/main/zed/lib/math)** — Exact number theory, linear algebra, floating-point utilities, and numerical analysis primitives in pure Zed. · `177 .zed` · `~72.4k LOC`
- **[zed.lib.net](https://github.com/ZedPL/zedc/tree/main/zed/lib/net)** — Multi-protocol pure-Zed networking stack: HTTP/1.1, HTTP/2 + HPACK, HTTP/3 + QPACK over QUIC, gRPC, TLS 1.3, and WebSockets. · `124 .zed` · `~48.3k LOC`
- **[zed.lib.crypto](https://github.com/ZedPL/zedc/tree/main/zed/lib/crypto)** — Constant-time cryptographic primitives including SHA, BLAKE3, ChaCha20-Poly1305, AES-GCM, and @cryptosafe modules. · `56 .zed` · `~22.1k LOC`
- **[zed.lib.gfx](https://github.com/ZedPL/zedc/tree/main/zed/lib/gfx)** — Pure-Zed graphics primitives, vector rendering, layout math, and GPU-friendly buffers. · `40 .zed` · `~17.7k LOC`
- **[zed.lib.dataframe](https://github.com/ZedPL/zedc/tree/main/zed/lib/dataframe)** — Columnar dataframe operations, typed relational joins, and vectorized aggregations in pure Zed. · `14 .zed` · `~4.9k LOC`
- **[zed.lib.db](https://github.com/ZedPL/zedc/tree/main/zed/lib/db)** — Embedded storage engines, B-tree indexes, WAL recovery, and relational query primitives. · `9 .zed` · `~4.0k LOC`
- **[libzed.charting](https://github.com/ZedPL/libzed/tree/main/src/charting)** — Pure-Zed publication-grade SVG charting engine (Okabe-Ito palette, overlap auditor) powering zed-benchmarks. · `31 .zed` · `~9.4k LOC`
- **[zed.lib.vrooom](https://github.com/ZedPL/zedc/tree/main/zed/lib/vrooom)** — High-throughput systems acceleration and low-latency runtime dataflow utilities. · `158 .zed` · `~61.1k LOC`
- **[zed.lib.codec](https://github.com/ZedPL/zedc/tree/main/zed/lib/codec)** — Wire encoding/decoding, binary framing, and bijective serialization codecs in pure Zed. · `100 .zed` · `~40.8k LOC`
- **[zed.lib.collections](https://github.com/ZedPL/zedc/tree/main/zed/lib/collections)** — High-performance immutable and RC=1 reusable containers, maps, sets, heaps, and indexed arenas. · `69 .zed` · `~28.4k LOC`
- **[zed.lib.text](https://github.com/ZedPL/zedc/tree/main/zed/lib/text)** — RFC 3629 UTF-8 validation, string formatting, Unicode boundary helpers, and source-span utilities. · `60 .zed` · `~22.2k LOC`
- **[zed.lib.algo](https://github.com/ZedPL/zedc/tree/main/zed/lib/algo)** — Core algorithmic building blocks: sorting, searching, and dynamic programming utilities. · `56 .zed` · `~20.9k LOC`
- **[zed.lib.parse](https://github.com/ZedPL/zedc/tree/main/zed/lib/parse)** — Pure-Zed combinator and recursive-descent parsers for structured languages and data streams. · `49 .zed` · `~21.7k LOC`
- **[zed.lib.graph](https://github.com/ZedPL/zedc/tree/main/zed/lib/graph)** — Flat CSR graph analytics: shortest paths, SCC, dominators, flows, spectral methods, and community detection. · `45 .zed` · `~19.1k LOC`
- **[zed.lib.formats](https://github.com/ZedPL/zedc/tree/main/zed/lib/formats)** — Structured file and interchange format parsers/emitters built in pure Zed. · `31 .zed` · `~13.4k LOC`
- **[zed.lib.format](https://github.com/ZedPL/zedc/tree/main/zed/lib/format)** — Pretty-printing, tabular layout, and structured formatting utilities. · `14 .zed` · `~4.8k LOC`
- **[zed.lib.time](https://github.com/ZedPL/zedc/tree/main/zed/lib/time)** — Monotonic durations, calendar arithmetic, and deterministic clock abstractions. · `11 .zed` · `~5.5k LOC`
- **[zed.lib.compress](https://github.com/ZedPL/zedc/tree/main/zed/lib/compress)** — Pure-Zed compression codecs including DEFLATE/gzip, LZ4, Huffman, and FSE/ANS routines. · `10 .zed` · `~4.6k LOC`
- **[zed.lib.sim](https://github.com/ZedPL/zedc/tree/main/zed/lib/sim)** — Deterministic simulation harnesses (VOPR-style) for reproducible testing of distributed systems. · `7 .zed` · `~2.0k LOC`
- **[zed.lib.arch](https://github.com/ZedPL/zedc/tree/main/zed/lib/arch)** — Architecture helpers for target specs, instruction encoding, and low-level ABI layouts. · `7 .zed` · `~1.6k LOC`
- **[zed.lib.cluster](https://github.com/ZedPL/zedc/tree/main/zed/lib/cluster)** — Consensus, replication, and cluster coordination primitives modeled over pure message streams. · `6 .zed` · `~2.0k LOC`
- **[zed.lib.random](https://github.com/ZedPL/zedc/tree/main/zed/lib/random)** — Seeded pure value-threaded PRNGs and reproducible sampling utilities. · `5 .zed` · `~1.2k LOC`
- **[zed.lib.routing](https://github.com/ZedPL/zedc/tree/main/zed/lib/routing)** — Path, URL, and prefix/radix routing tables for servers and simulations. · `4 .zed` · `~2.0k LOC`
- **[zed.lib.image](https://github.com/ZedPL/zedc/tree/main/zed/lib/image)** — Image buffer representations, color transforms, and raster encoding/decoding helpers. · `4 .zed` · `~1.7k LOC`
- **[zed.lib.lattices](https://github.com/ZedPL/zedc/tree/main/zed/lib/lattices)** — Order-theoretic lattice combinators, joins, meets, and monotone fixpoint building blocks. · `4 .zed` · `~1.7k LOC`
- **[zed.lib.path](https://github.com/ZedPL/zedc/tree/main/zed/lib/path)** — Cross-platform path normalization, joining, and safe resolution utilities. · `4 .zed` · `~1.4k LOC`
- **[zed.lib.preimage](https://github.com/ZedPL/zedc/tree/main/zed/lib/preimage)** — Preimage and inverse-computation utilities for verification and bidirectional programming. · `4 .zed` · `~1.4k LOC`
- **[zed.lib.cli](https://github.com/ZedPL/zedc/tree/main/zed/lib/cli)** — Typed command-line argument parsing and structured CLI option helpers. · `4 .zed` · `~1.1k LOC`
- **[zed.lib.data](https://github.com/ZedPL/zedc/tree/main/zed/lib/data)** — Core data modeling, validation, and transformation helpers. · `3 .zed` · `~1.4k LOC`
- **[zed.lib.spatial](https://github.com/ZedPL/zedc/tree/main/zed/lib/spatial)** — Spatial indexing structures and geometric query helpers. · `2 .zed` · `~890 LOC`
- **[zed.lib.prob](https://github.com/ZedPL/zedc/tree/main/zed/lib/prob)** — Probability distributions, statistical estimators, and sampling helpers. · `2 .zed` · `~880 LOC`
- **[zed.lib.archive](https://github.com/ZedPL/zedc/tree/main/zed/lib/archive)** — Archive container reading/writing utilities (tar/zip-style packaging). · `2 .zed` · `~875 LOC`
- **[zed.lib.ops](https://github.com/ZedPL/zedc/tree/main/zed/lib/ops)** — Low-level arithmetic, bitwise, and functional operator combinators. · `2 .zed` · `~796 LOC`
- **[zed.lib.sync](https://github.com/ZedPL/zedc/tree/main/zed/lib/sync)** — Deterministic synchronization and CRDT/delta-state coordination helpers. · `2 .zed` · `~792 LOC`
- **[zed.lib.encoding](https://github.com/ZedPL/zedc/tree/main/zed/lib/encoding)** — Base64, hex, percent-encoding, and text-safe wire representation utilities. · `2 .zed` · `~750 LOC`
- **[zed.lib.clock](https://github.com/ZedPL/zedc/tree/main/zed/lib/clock)** — Logical clocks (Lamport/vector) and causal ordering primitives. · `2 .zed` · `~644 LOC`
- **[libzed.vfs](https://github.com/ZedPL/libzed/tree/main/src/vfs)** — Capability-scoped virtual filesystem abstractions with explicit PortCaps grants. · `23 .zed` · `~7.7k LOC`
- **[libzed.copper](https://github.com/ZedPL/libzed/tree/main/src/copper)** — Low-level systems and hardware-oriented runtime utilities in libzed. · `23 .zed` · `~5.9k LOC`
- **[libzed.arduino](https://github.com/ZedPL/libzed/tree/main/src/arduino)** — Embedded Arduino / microcontroller synthesis helpers targeting constrained zero-OS devices. · `17 .zed` · `~4.8k LOC`
- **[libzed.mcu_emit](https://github.com/ZedPL/libzed/tree/main/src/mcu_emit)** — MCU code-emission helpers for compiling Zed dataflow graphs to bare-metal targets. · `13 .zed` · `~3.5k LOC`
- **[libzed.audio](https://github.com/ZedPL/libzed/tree/main/src/audio)** — Pure-Zed audio synthesis, MDCT, and biquad filtering building blocks. · `6 .zed` · `~2.0k LOC`
- **[libzed.geom](https://github.com/ZedPL/libzed/tree/main/src/geom)** — BVH/R-Tree spatial indices and GJK/convex-hull computational geometry. · `5 .zed` · `~1.7k LOC`
- **[libzed.dsp](https://github.com/ZedPL/libzed/tree/main/src/dsp)** — Digital signal processing filters, FFTs, and streaming audio math kernels. · `4 .zed` · `~1.2k LOC`

## AI, ML & Verification

- **[zed.lib.ml](https://github.com/ZedPL/zedc/tree/main/zed/lib/ml)** — Pure-Zed machine learning kernels, tensor ops, autograd helpers, and compiler-pushdown neural primitives. · `52 .zed` · `~13.2k LOC`
- **[agent_api (MCP Server)](https://github.com/ZedPL/zedc/tree/main/zed/tooling/agent_api)** — LSP-backed AI agent interface supporting zedc mcp (20 tools) for diagnostics, formatting, AST matching, and verified edits. · `7 .zed` · `~2.4k LOC`
- **[verify/lean (Lean 4 Proofs)](https://github.com/ZedPL/zedc/tree/main/verify/lean)** — Machine-checked Lean 4 (--trust=0) modules formally verifying mathematical models and soundness theorems of Zed compiler passes and runtime invariants. · `1272 files` · `~1.9M LOC`
- **[libzed.smt](https://github.com/ZedPL/libzed/tree/main/src/smt)** — Pure-Zed SMT solver components and constraint decision helpers for verification and concolic testing. · `32 .zed` · `~10.1k LOC`
- **[zed_cert_verify](https://github.com/ZedPL/zedc/tree/main/zed/tooling/zed_cert_verify)** — Standalone certificate verifier validating optimization witnesses emitted by zedc. · `32 .zed` · `~7.8k LOC`
- **[zed_fuzz](https://github.com/ZedPL/zedc/tree/main/zed/tooling/zed_fuzz)** — Structure-aware compiler and binary-format fuzzing harness written in pure Zed.
- **[libzed.tensor](https://github.com/ZedPL/libzed/tree/main/src/tensor)** — Multi-dimensional tensor shapes, strides, XOR swizzling, and kernel descriptors. · `29 .zed` · `~8.7k LOC`
- **[libzed.fuzz_smt](https://github.com/ZedPL/libzed/tree/main/src/fuzz_smt)** — Concolic SMT-guided fuzzing harness written in pure Zed. · `22 .zed` · `~7.1k LOC`
- **[libzed.gpu_sym](https://github.com/ZedPL/libzed/tree/main/src/gpu_sym)** — Symbolic GPU kernel lowering and layout analysis helpers. · `9 .zed` · `~2.3k LOC`
- **[libzed.tla_model](https://github.com/ZedPL/libzed/tree/main/src/tla_model)** — TLA+-style state-machine modeling and invariant checking utilities in pure Zed. · `7 .zed` · `~2.2k LOC`
- **[libzed.cert_oracle](https://github.com/ZedPL/libzed/tree/main/src/cert_oracle)** — Proof-certificate oracle checking compiler optimization witnesses in pure Zed. · `7 .zed` · `~2.0k LOC`

## Apps & Engines

- **[Genie](https://github.com/ZedPL/genie)** `official` — Pure-Zed captive parallel browser engine with HTML/CSS/layout, ES2024+ Futamura-PE JS VM, Pareto-95 Web APIs, Wasm target, and CDP-free @eN DOM compaction. · ★ 1 · `159 .zed` · `~46.5k LOC`
- **[libzed.http_arena_server](https://github.com/ZedPL/libzed/tree/main/src/http_arena_server)** — Pure-Zed multi-protocol HttpArena server benchmark harness (HTTP/1.1, H2, H3/QUIC, gRPC, WebSocket). · `12 .zed` · `~2.8k LOC`
- **[flagship apps](https://github.com/ZedPL/zedc/tree/main/zed/apps/flagship)** — End-to-end flagship applications demonstrating real-world Zed systems, protocols, and incremental dataflow. · `25 .zed` · `~6.5k LOC`
- **[layout_engine](https://github.com/ZedPL/zedc/tree/main/zed/apps/layout_engine)** — Pure-Zed incremental layout engine showcasing dirty-cone recomputation and flat arena ownership. · `1 .zed` · `~285 LOC`
- **[awesome-zed](https://github.com/TechDev009/awesome-zed)** — A curated index and interactive website for the Zed (ZedPL) reactive dataflow programming language

## Reference Corpus

- **[15 spreadsheet](https://github.com/ZedPL/zedc/blob/main/zed/corpus/15-spreadsheet.zed)** — 26-line flagship L7 reactive spreadsheet engine with DBSP dirty-cone incremental recomputation. · `1 .zed` · `~50 LOC`
- **[01 word count](https://github.com/ZedPL/zedc/blob/main/zed/corpus/01-word-count.zed)** — 4-line idiomatic case-folded word frequency counter using group/map/order. · `1 .zed` · `~15 LOC`
- **[31 typechecker](https://github.com/ZedPL/zedc/tree/main/zed/corpus/31-typechecker)** — Self-contained expression typechecker written in pure Zed. · `3 .zed` · `~215 LOC`
- **[30 client server](https://github.com/ZedPL/zedc/tree/main/zed/corpus/30-client-server)** — Multi-module client/server protocol example with typed capability boundaries. · `3 .zed` · `~74 LOC`
- **[10 regex matcher](https://github.com/ZedPL/zedc/tree/main/zed/corpus/10-regex-matcher)** — Pure-Zed regular expression engine compiled cleanly through the acyclic dataflow kernel. · `2 .zed` · `~73 LOC`
- **[13 union find](https://github.com/ZedPL/zedc/tree/main/zed/corpus/13-union-find)** — Disjoint-set union-find expressed without mutable places via flat arena state. · `2 .zed` · `~72 LOC`
- **[07 json parser](https://github.com/ZedPL/zedc/tree/main/zed/corpus/07-json-parser)** — Full recursive JSON parser demonstrating set-theoretic union types and failure-as-data recovery. · `2 .zed` · `~56 LOC`
- **[19 bank ledger](https://github.com/ZedPL/zedc/blob/main/zed/corpus/19-bank-ledger.zed)** — Transactional ledger enforcing exact invariants and disjoint failure-atom handling. · `1 .zed` · `~91 LOC`
- **[23 join zoo](https://github.com/ZedPL/zedc/blob/main/zed/corpus/23-join-zoo.zed)** — Relational join combinators and key-aligned remapping across typed collections. · `1 .zed` · `~85 LOC`
- **[16 game tick](https://github.com/ZedPL/zedc/blob/main/zed/corpus/16-game-tick.zed)** — Deterministic frame-stepped game simulation tick loop with explicit initial/next state. · `1 .zed` · `~66 LOC`
- **[12 cyk table](https://github.com/ZedPL/zedc/blob/main/zed/corpus/12-cyk-table.zed)** — CYK context-free parsing dynamic programming table over indexed families. · `1 .zed` · `~63 LOC`
- **[26 heat stencil](https://github.com/ZedPL/zedc/blob/main/zed/corpus/26-heat-stencil.zed)** — Iterative 2D heat-equation stencil computation demonstrating double-buffered dataflow. · `1 .zed` · `~56 LOC`
- **[17 sensor pipeline](https://github.com/ZedPL/zedc/blob/main/zed/corpus/17-sensor-pipeline.zed)** — Streaming sensor filtering and aggregation pipeline showcasing temporal waves. · `1 .zed` · `~51 LOC`
- **[18 socket wordfreq](https://github.com/ZedPL/zedc/blob/main/zed/corpus/18-socket-wordfreq.zed)** — Capability-gated streaming network word-frequency server over explicit PortCaps. · `1 .zed` · `~47 LOC`
- **[06 matrix multiply](https://github.com/ZedPL/zedc/blob/main/zed/corpus/06-matrix-multiply.zed)** — Pure dataflow dense matrix multiplication automatically eligible for multicore/GPU parallelization. · `1 .zed` · `~45 LOC`
- **[20 taint tracking](https://github.com/ZedPL/zedc/blob/main/zed/corpus/20-taint.zed)** — Static information-flow taint facet demo rejecting unsafe sinks at compile time. · `1 .zed` · `~40 LOC`

## Tooling & Packaging

- **[make-no-mistakes](https://github.com/ZedPL/make-no-mistakes)** `official` — Hierarchical task-DAG methodology, LLM agent skill, and zero-Node native Rust live visualizer created to track Zed compiler engineering. · ★ 116
- **[homebrew-tap](https://github.com/ZedPL/homebrew-tap)** `official` — Official Homebrew tap distributing signed zedc, zedi, and zedsh binaries for macOS and Linux.
- **[scoop-bucket](https://github.com/ZedPL/scoop-bucket)** `official` — Official Scoop bucket for installing the ZedPL toolchain on Windows.
- **[setup-zed](https://github.com/ZedPL/setup-zed)** `official` — Official GitHub Action to install the ZedPL toolchain (zedc, zedi, zedsh) in CI workflows.
- **[lsp_core & handlers](https://github.com/ZedPL/zedc/tree/main/zed/tooling/lsp_core)** — RP-DAG incremental Language Server core powering diagnostics, formatting, hover types, and typed AST search. · `19 .zed` · `~6.7k LOC`
- **[zedi REPL](https://github.com/ZedPL/zedc/tree/main/zed/tooling/repl)** — Interactive multi-line REPL module powering zedi ('Jedi') JIT script execution and exploration. · `18 .zed` · `~6.8k LOC`
- **[doc_cover](https://github.com/ZedPL/zedc/tree/main/zed/tooling/doc_cover)** — Checked ZedDoc documentation coverage and verification tool. · `16 .zed` · `~5.8k LOC`
- **[live_evolve](https://github.com/ZedPL/zedc/tree/main/zed/tooling/live_evolve)** — Live code evolution and inverse-Futamura hot-reload tooling in pure Zed. · `9 .zed` · `~2.4k LOC`
- **[VS Code Extension](https://github.com/ZedPL/zedc/tree/main/zed/tooling/vscode_ext)** — First-party VS Code extension wiring syntax highlighting and zedc lsp integration. · `25 files` · `~8.0k LOC`
- **[TextMate Grammar](https://github.com/ZedPL/zedc/tree/main/editors/textmate)** — Official TextMate syntax grammar for Zed source files across compatible editors. · `7 files` · `~2.1k LOC`
- **[Nix Flake](https://github.com/ZedPL/zedc/blob/main/flake.nix)** — Reproducible Nix flake definition for building and developing the ZedPL toolchain. · `1 file` · `~202 LOC`

## Benchmarks

- **[zed-benchmarks](https://github.com/ZedPL/zed-benchmarks)** `official` — Reproducible cross-language compute (9x8 + bddicken) and multi-protocol HttpArena benchmarks with pure-Zed SVG charting via libzed.charting. · ★ 2 · `305 .zed` · `~62.2k LOC`
- **[c_vs_zed Suite](https://github.com/ZedPL/zedc/tree/main/benchmarks/c_vs_zed)** — Massive comparative benchmark suite pitting pure Zed against GCC -O3 C across algorithms, crypto, compression, chess, audio, ML, and networking. · `822 .zed` · `~502.7k LOC`

## Learning & Visualizers

- **[zedpl.org](https://zedpl.org/)** `official` — Interactive browser playground featuring 26 runnable lessons, live symbol hover inspector, Show values toggle, benchmarks gallery, and 3 visualizers.
- **[Zed Wiki (12 Guides)](https://github.com/ZedPL/zedc/wiki)** — Comprehensive wiki ordered simplest-to-deepest: Multicore Dilemma, Features, CLI Reference, Partial Evaluation, Unified Memory Plan, Tooling/MCP, Verification, and Bootstrapping.
- **[reactive_playground](https://github.com/ZedPL/zedc/tree/main/zed/tooling/reactive_playground)** — Pure-Zed reactive playground engine backing live execution and incremental inspection. · `4 .zed` · `~955 LOC`
- **[DAG Visualizer](https://zedpl.org/)** — Interactive value-dependency DAG visualizer on zedpl.org showing how Zed eliminates mutable places and derives parallelism.
- **[Data & Stream Visualizer](https://zedpl.org/)** — Interactive visualizer illustrating collection transformations, streaming deltas, and incremental recomputation.
- **[Installation & Packages](https://github.com/ZedPL/zedc/blob/main/INSTALL.md)** — Signed binary installation across macOS, Linux, Windows, Homebrew, COPR, .deb, Arch/Omarchy, Nix Flakes, Scoop, WinGet, Chocolatey, PyPI, and Docker.
- **[Map Table Visualizer](https://zedpl.org/)** — Interactive key-value table explorer for Zed remapping, joins, and ordered collection operations.
- **[Partial Evaluation Guide](https://github.com/ZedPL/zedc/wiki/Partial-Evaluation)** — Before/after walkthrough unifying static/dynamic checking, mix staging, Futamura projections, and TargetSpec binary collapse (536 B ELF).
- **[Solving the Multicore Dilemma](https://github.com/ZedPL/zedc/wiki/Solving-the-Multicore-Dilemma)** — First-principles introduction to static value-dependency DAGs, automatic parallelization, and GC-free Perceus memory management.
- **[Unified Memory Plan](https://github.com/ZedPL/zedc/wiki/Unified-Memory-Plan)** — Deep dive into compile-time Perceus elision, certified RC specialization, inter-procedural SROA, RegionArena, and zero-RAM fusion.
- **[zedi & zedsh Scripting Guide](https://github.com/ZedPL/zedc/wiki/Zedi-and-Zedsh)** — 12 Bash-to-Zed examples covering backtick commands, single-stream pipes, structured options, and failure-as-data error handling.

## How to Get Your Repo Added

1. Add the **`zedpl`** topic to your public GitHub repository for automatic daily discovery (`06:00 UTC`).
2. Or [open a submission issue](https://github.com/TechDev009/awesome-zed/issues/new?template=submit-project.yml) to be added and reviewed for Featured Spotlight.
3. Please ensure your project targets the **ZedPL dataflow programming language** (`ZedPL/zedc`), not the Zed code editor (`zed-industries/zed`).

## License

[MIT](LICENSE) — Community curated index, independent of the ZedPL maintainers.
