# Modular OBD website

GitHub Pages builds this site on pushes to `main`. The build stages current module Markdown, CAD renders, CSV BOMs, and the newest committed KiCad report package from that checkout. Large CAD and manufacturing artifacts link to the matching Git commit. The software page links the latest Windows capture release found at build time and the current release index.

To preview locally, install the build requirements in an isolated Python 3.12 environment, then build to a new folder.

~~~powershell
python -m pip install -r website/requirements.txt
python website/build.py --output modular-obd-pages-preview
~~~

The build defaults to the verified Windows v0.2.0 asset offline. Add `--refresh-software` to look up the current public release as the deployment does.

Edit hardware status, drawings, and verification evidence at their source paths. Update the site navigation and landing content under `website/`. The generated output is published through the Pages workflow.
