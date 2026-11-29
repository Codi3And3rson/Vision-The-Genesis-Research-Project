# Vision — The Genesis Research Project

Genesis is a Python research project exploring a simple question: **what can complex structures do when they are built from a few small, fixed rules?**

Think of it as a mathematical sandbox. Small nodes connect through ports, and six local rules determine how connected pairs change. Experiments investigate whether these structures can process inputs, pass information, restore themselves, and keep working across repeated interactions.

The project includes the simulation engine, numbered experiments, tests, reports, and saved evidence. It runs from the command line. Artificial life, intelligence, and open-ended evolution remain ambitions rather than established results.

## How it works

- Three node types (`gamma`, `delta`, and `epsilon`) form a network.
- Pairs connected through their principal ports can trigger one of six rewrite rules.
- Fuel limits the number of steps; capacity limits the number of nodes.
- The core engine can save a world in SQLite and replay its history to verify each change.
- Numbered experiments test specific constructions and record successes and counterexamples.

The founding rules remain unchanged across the research series. See [the foundation document](FOUNDATION_0_1.md) for their specification.

## Get started

Install Git and Python 3. These instructions were checked with **Python 3.14.4**. The core demo and G-213/G-214 checks use only Python's standard library; no `pip install` step is needed for these commands.

```powershell
git clone https://github.com/Codi3And3rson/Vision-The-Genesis-Research-Project.git
cd Vision-The-Genesis-Research-Project
python --version
```

The private repository requires GitHub access. It includes historical research data, so the download is larger than a code-only project.

If you already have the project locally, open a terminal in its existing folder instead. Run all commands below from that folder. On Windows, substitute `py` for `python` if needed.

## Run a small demo

```powershell
python -S genesis_kernel.py demo --db my-demo.sqlite --world demo --count 20
```

This creates a small starting network, runs up to 20 changes, saves its history to `my-demo.sqlite`, and verifies the result. The simple seed finishes early: `NORMAL_FORM_REACHED` means there are no more active pairs to process. The final `VERIFY` output should contain `"verified":true`.

Inspect or independently verify the saved world:

```powershell
python -S genesis_kernel.py status --db my-demo.sqlite --world demo
python -S genesis_kernel.py verify --db my-demo.sqlite --world demo
```

Use a new database filename or world name for another demo. Keep demo databases separate from the supplied research archives. To see all engine options:

```powershell
python -S genesis_kernel.py --help
```

`-S` runs Python without loading site packages. Do not add `-O`: some research checks rely on assertions.

## Run the tests

For the branch, commit, and pull request workflow, see [CONTRIBUTING.md](CONTRIBUTING.md).
GitHub Actions runs the core, G-213, and G-214 checks on pushes and pull requests into `main`.

Start with the 11 core engine and archive tests:

```powershell
python -S -m unittest -v test_genesis
```

Run the same core and experiment checks as GitHub Actions:

```powershell
python -S -m unittest -v test_g214 test_g213 test_genesis
```

This runs 23 tests using the supplied G-213 and G-214 evidence. See [README_G214.md](README_G214.md) for the G-214 findings and reproduction commands. Older experiments have their own instructions in `README_G###.md`; consult those before running historical probes or release verifiers.

## Reproduce G-213

G-213 asks whether a branching gate can reliably finish restoring itself before the next input starts being processed, regardless of the order of valid changes.

Every complete execution restores the final module, but some execution orders let the next input start too early. This construction therefore fails the experiment's intermediate safety requirement. That does not prove every possible construction must fail.

```powershell
python -S g213_explore.py
python -S -m unittest -v test_g213 test_genesis
```

The exploration prints a summary and rewrites `g213_graph.json` and `g213_evidence.json`. It covers 2,362 states after treating fresh node names as equivalent, and 9,669 transitions. Read [README_G213.md](README_G213.md) and [the G-213 report](genesis_2_13_report.md) for definitions, evidence, and limitations.

## Find your way around

| Files | Purpose |
| --- | --- |
| `genesis_kernel.py` | Six-rule engine, SQLite archive, replay verification, and demo CLI |
| `test_genesis.py` | Core engine and archive tests |
| `FOUNDATION_0_1.md` | Founding principles, rules, and research boundaries |
| `README_G###.md` | Instructions and findings for individual experiments |
| `g###_*.py` | Experiment construction, exploration, and verification scripts |
| `test_g###*.py` | Tests for individual experiments |
| `genesis_*_report.md` | Detailed research reports |
| `*.json`, `*.sqlite` | Evidence, graphs, manifests, and world archives |

For an earlier comparison, see [G-212](README_G212.md), which examines whether gates can both prevent premature input processing and allow continued progress.
