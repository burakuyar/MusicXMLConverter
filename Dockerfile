# =============================================================================
# Multi-target Dockerfile for dual Python 2.7 and Python 3.12 testing
#   docker build --target py27  -t musicxmlconverter:py27  .
#   docker build --target py312 -t musicxmlconverter:py312 .
# =============================================================================

FROM python:2.7.18 AS py27
WORKDIR /app

# Install PyPI packages compatible with Python 2.7 (using eyeD3 0.7.11 since
# 0.7.9 pinned transitively by makammusicbrainz was removed from PyPI).
RUN pip install --no-cache-dir \
    "lxml>=4.9.0,<5.1" \
    "numpy==1.16.6" \
    "six>=1.10.0" \
    "networkx<2.3" \
    "python-Levenshtein==0.12.2" \
    "eyeD3==0.7.11" \
    "musicbrainzngs==0.7.1" \
    "nose==1.3.7" \
    "pytest==4.6.11" \
    "coverage==5.5" \
    "flake8==3.8.4"

# Install legacy CompMusic GitHub dependencies for full Python 2.7 pipeline
RUN pip install --no-cache-dir --no-deps \
    "git+https://github.com/sertansenturk/fileoperations_python.git@v1.1.1" \
    "git+https://github.com/sertansenturk/makammusicbrainz.git@v1.3.0" \
    "git+https://github.com/sertansenturk/symbtrdataextractor.git@v2.1.0"

COPY . /app
RUN pip install --no-cache-dir --no-deps -e .

CMD ["pytest", "musicxmlconverter/unittests"]


FROM python:3.12-slim AS py312
WORKDIR /app

RUN pip install --no-cache-dir \
    "lxml>=5.2.0" \
    "six>=1.16.0" \
    "pytest>=8.0.0" \
    "pytest-cov>=5.0.0" \
    "flake8>=7.0.0" \
    "nbformat>=5.10.0"

COPY . /app
RUN pip install --no-cache-dir --no-deps -e .

CMD ["pytest", "musicxmlconverter/unittests"]
