# MusicXMLConverter

Tools to generate MusicXML scores from [SymbTr](https://github.com/MTG/SymbTr) `txt` and `mu2` files. Supports **Python 2.7** and **Python 3.8+**.

## Usage

```python
from musicxmlconverter.symbtr2musicxml import SymbTrScore

txtpath = 'path_to_symbtr_txt_file'
mu2path = 'path_to_symbtr_mu2_file'

# the symbtr-name without the extension, can be omitted if the original
# filename is kept
symbtrname = 'kurdi--turku--sofyan--dalda_cikmis--'

# the related musicbrainz mbid is supplied as a url
mbid_url = 'http://musicbrainz.org/work/50bc4b54-5e14-4a98-bd44-ee5493479c7d'

# output path
outpath = 'path_to_symbtr_musicxml_output_file'

# instantiate the score object
piece = SymbTrScore(txtpath, mu2path, symbtrname=symbtrname, mbid_url=mbid_url)

# xml conversion; outputs the xml score as string
xmlstr = piece.convertsymbtr2xml()

# you can also save the score to a file after conversion
piece.writexml(outpath)
```

You can refer to [demo.ipynb](https://github.com/burakuyar/MusicXMLConverter/blob/master/demo.ipynb) for an interactive demo.

## Installation

### Python 3 (3.8+)

Core conversion requires only `lxml` (when `symbtrdataextractor` is not installed, `SymbTrScore` automatically falls back to its built-in `.mu2` header reader and explicit section-label detector):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements
pip install -e .
```

### Python 2.7 (Full Legacy `symbtrdataextractor` Pipeline)

To include heuristic `VOCAL_SECTION` inference via `symbtrdataextractor` on Python 2.7:

```bash
virtualenv -p python2.7 .venv-py27
source .venv-py27/bin/activate
pip install -r requirements
pip install --no-deps \
  git+https://github.com/sertansenturk/fileoperations_python.git@v1.1.1 \
  git+https://github.com/sertansenturk/makammusicbrainz.git@v1.3.0 \
  git+https://github.com/sertansenturk/symbtrdataextractor.git@v2.1.0
pip install --no-deps -e .
```

## Testing (Local & Docker Matrix)

Run unit tests and `flake8` across both **Python 2.7** and **Python 3.12** via Docker:

```bash
docker compose run --rm test-py27
docker compose run --rm test-py312
```

Or directly inside an active virtual environment:

```bash
pytest -v musicxmlconverter/unittests
flake8 musicxmlconverter
```

## Authors
Burak Uyar	burakuyar@gmail.com  
Sertan Şentürk		contact@sertansenturk.com
