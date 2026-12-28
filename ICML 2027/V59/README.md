# V59 · Vertebral identity inference

![Method overview](method-preview.png)

[Editable SVG](method-editable.svg) · [PDF](method.pdf) · [1200 DPI PNG](method-1200dpi.png) · [LaTeX caption](overview.tex)

## Edit the figure

Open `method-editable.svg` in a vector editor for the complete layout, or [decode-editable.svg](decode-editable.svg) for the decoding panel. Text, lines and diagrams are editable. CT illustrations and rendered surfaces are embedded raster layers. The supplied PDF uses outlined text.

## Rebuild

Use Python 3.10 on Linux with Arial regular and bold installed for matching typography. Set `FIGURE_FONT_DIR` to a directory containing arial.ttf and arialbd.ttf if necessary. Other fonts may change spacing.

```sh
python -m pip install -r requirements.txt
python draw.py
python to_pdf.py
```

The last step uses system libraries librsvg-2 and cairo (Ubuntu packages librsvg2-2 and libcairo2). Generated files go into `build/`. Edit the layout in [draw.py](draw.py). The assets directory contains the illustrated inputs, displayed values, and pre-rendered 2D surface layers. No training environment is required.

## Reading the example

![Relative and absolute assignments](decode.png)

White and colored surfaces show the same geometry. The gap at rank 2 illustrates a skipped position, here T12. These assignments are schematic. The example does not report predictions for the depicted surfaces.

[Decoding detail PDF](decode.pdf)
