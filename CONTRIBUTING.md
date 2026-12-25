# Contributing to Awesome Zed

Thanks for helping curate the best repositories, libraries, proofs, specs, tools, and learning resources for the [Zed programming language](https://github.com/ZedPL/zedc) (`ZedPL`)!

## What belongs here?

- Open-source applications, libraries, CLIs, engines, benchmarks, editor integrations, formal proofs, tutorials, and tooling built with or specifically for the **ZedPL dataflow programming language** (`ZedPL/zedc`).
- Please note: this index is **specifically for the ZedPL programming language**, not extensions for the Zed code editor (`zed-industries/zed`).
- Active or notable repos and modules with a clear factual description and verifiable source link.

## How to add a repository or module

1. **Open an issue** using the [Submit a Zed Project](.github/ISSUE_TEMPLATE/submit-project.yml) template, or open a pull request.
2. Add the `zedpl` topic to your GitHub repository for automatic daily discovery.
3. To rebuild `data/repos.json`, `data/featured.json`, `site/data.json`, and `README.md` locally:

```sh
python3 scripts/build_data.py
```

(Or use `python3 scripts/build_data.py --from-cache` if refreshing from cached JSON snapshots in `/tmp`.)

## Categories

- **Official & Core** — Compiler (`zedc`), executor (`zedi`), shell (`zedsh`), prelude, self-hosted compiler, backends, PEG grammars
- **Specification & Guides** — 7-part language specification (`design/`), authoring prompt, and Wiki guides
- **Standard & Core Libraries** — Pure-Zed packages from `ZedPL/zedc` (`zed/lib/`) and `ZedPL/libzed`
- **AI, ML & Verification** — ML libraries, Lean 4 formal soundness models, MCP server, fuzzing, and certificate verifiers
- **Apps & Engines** — Pure-Zed browser engine (`Genie`), layout engine, flagship apps, and conformance suites
- **Reference Corpus** — End-to-end reference programs from the 31-program `zed/corpus/`
- **Tooling & Packaging** — LSP, REPL, reactive playground, VS Code & TextMate extensions, Homebrew/Scoop/Nix/CI
- **Benchmarks** — Cross-language compute and multi-protocol network benchmarks (`ZedPL/zed-benchmarks` & `c_vs_zed`)
- **Learning & Visualizers** — `zedpl.org` playground, DAG/data visualizers, and foundational explainers

## Local Website Preview

```sh
python3 -m http.server 8080 --directory site
# open http://localhost:8080
```
