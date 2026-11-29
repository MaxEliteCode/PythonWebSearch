# search.py

A simple command-line internet search tool powered by
[ddgs](https://pypi.org/project/ddgs/) (DuckDuckGo Search). No API key
required.

## Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install ddgs
```

## Usage

```bash
python search.py "query here"          # general web search
python search.py "query here" --news   # news search
python search.py "query here" -n 10    # return 10 results
python search.py "query here" --region us-en
python search.py "query here" --save results.json
python search.py                       # interactive mode
python search.py --history             # show past searches
```

### Flags

| Flag | Description |
|------|-------------|
| `-n`, `--nombre` | Number of results (int, default: 5) |
| `--news` | Search news instead of general web results |
| `--region` | Region/locale, e.g. `fr-fr` (default), `us-en` |
| `--save FILE` | Export current results to a JSON file |
| `--history` | Display past searches from `history.log` |

### Interactive mode

Run `python search.py` with no query and you'll be prompted for searches in
a loop. Type `exit` or `quit` to stop. Each query is logged to
`history.log` with a timestamp.

### Output

Results are printed with ANSI colors: titles in **cyan/bold**, URLs in
*gray*, and a wrapped text snippet underneath. News results additionally
show the source and date.
