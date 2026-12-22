# The ODRA page

The page at `https://gcornella.github.io/ODRA-Harmonization/`. It shows what ODRA is, six
moving examples with the signal of a watch, a wheel to go through all 26 datasets, the main numbers,
three real recordings, and the twelve tasks of RehabSimUCI, the dataset recorded for ODRA.

Five of the twenty-six datasets cannot be redistributed, so their files are not in the download. They can
still be compared here, because the page uses **statistics only** from `summary.json`. Each
dataset says how it can be obtained. The only recorded signals on the page are three recordings and
four repetitions of each RehabSimUCI task. They are from datasets with a CC BY 4.0 license.

## Files

| File | What it is | How to change it |
|---|---|---|
| `index.html` | The page and its style | By hand |
| `page.js` | The numbers, the small charts, the light/dark button | By hand |
| `wheel.js` | The wheel that selects a dataset | By hand |
| `links.js` | The Paper, Code and Dataset buttons | `processing/set_links.py` |
| `summary.json`, `summary.js` | Statistics of every dataset | `processing/datasetCharacteristics.py` |
| `figures-data.js` | The body, six movements, their simulated signals, three real recordings, the twelve tasks of RehabSimUCI with a real signal each | `visualization/page_figures/make_data.py` |
| `figures.js` | The 3D figures, the ring of the title, the signal plots and the RehabSimUCI section | `visualization/page_figures`, `npm run build` |
| `preview.png` | The picture shown when the link is shared | A screenshot |

All numbers on the page are read from `summary.js`, so they follow the data.

## Links

The buttons show "under review" until their link exists. The data link is added when the data are
public:

```bash
python processing/set_links.py --doi <DOI of the data>
python processing/set_links.py --paper https://doi.org/...
```

## Look at it on your computer

Open `index.html` in a browser. No server is needed.

## Publish it

In **Settings → Pages**, set the source to **GitHub Actions** once. After that, every push to `main`
that changes `site/` publishes the page.

## Credits

The body is [MHR](https://github.com/facebookresearch/MHR) (Meta, Apache 2.0). The 3D drawing uses
[three.js](https://threejs.org) (MIT).
