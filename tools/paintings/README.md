# Paintings

The 72 watercolor-style paintings are drawn in code. `paint.py` builds each one
from simple shapes (washes, leaves, petals, birds, rain…) and roughens them with
SVG filters so they read like gansai watercolor. `render.py` renders them in
Chromium to transparent WebP files for the app.

To change a painting, edit its `elif k == N:` block in `scene()` and regenerate:

```
pip install playwright pillow
playwright install chromium
python3 paint.py out/svg
python3 render.py out/svg ../../app/src/main/res/drawable-nodpi out/sheet.png
```

`out/sheet.png` is a contact sheet of all 72 for a quick review. Rendering takes
a few minutes.
