# Document tooling for the DSGF compliance pack (compliance/build.sh): Markdown -> Word (pandoc, with
# templates/reference.docx) -> PDF (LibreOffice), and Graphviz diagrams. Debian 13 (trixie): pandoc 3.x.
FROM debian:trixie-slim
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      pandoc libreoffice-writer-nogui graphviz python3 python3-yaml python3-docx \
      fonts-liberation fonts-dejavu-core fonts-noto-core ca-certificates \
 && rm -rf /var/lib/apt/lists/*
# poppler-utils: pdftoppm/pdftotext, to render built pages for review
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends poppler-utils \
 && rm -rf /var/lib/apt/lists/*
ENV HOME=/tmp
WORKDIR /work
