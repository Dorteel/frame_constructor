# Frame Constructor

Starter workspace for exploring frame semantics resources such as Berkeley FrameNet, Framester, Global FrameNet, VerbNet, PropBank, and multilingual FrameNet projects.

## Quick Start

```bash
python scripts/explore_frame_semantics.py
python scripts/explore_frame_semantics.py --query multilingual
```

For notebook exploration:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
jupyter lab notebooks/frame_semantics_exploration.ipynb
```

## What Is Included

- `scripts/explore_frame_semantics.py`: a dependency-light catalog browser with an optional Framester SPARQL example.
- `notebooks/frame_semantics_exploration.ipynb`: a guided notebook for resource mapping, NLTK FrameNet exploration, and linked data queries.
- `requirements.txt`: optional dependencies for the notebook and SPARQL examples.

## Useful Starting Points

- Berkeley FrameNet: <https://framenet.icsi.berkeley.edu/>
- Global FrameNet: <https://www.globalframenet.org/>
- Framester: <https://framester.github.io/>
- FrameBase: <https://www.framebase.org/>
- Open Multilingual FrameNet: <https://github.com/icsi-berkeley/OMF>
- VerbNet: <https://verbs.colorado.edu/verbnet/>
- Princeton WordNet: <https://wordnet.princeton.edu/>
- PropBank: <https://propbank.github.io/>
