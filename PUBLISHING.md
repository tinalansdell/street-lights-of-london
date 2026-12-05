# Street Lights of London companion guide

`guide.md` contains all 33 entries and their source and archive links. Run `python3 build.py` after editing and commit the regenerated `docs/index.html`. The public build uses only Python’s standard library and works without any external scripts or fonts.

## Publish through GitHub Pages

1. Copy these source files and the generated `docs` directory to the repository root, including `docs/.nojekyll`.
2. In GitHub, go to **Settings → Pages**. Choose **Deploy from a branch**, the default branch, and **/docs**.
3. Open the published HTTPS address on a phone. Borough links add an anchor to the URL, for example `#richmond-upon-thames`. Use the tested site address for the QR code.

The public build links to additional archive photographs. It omits embedded images from the personal poster archive. The illustrated review file and PDF are separate files for private use.

## Rebuild the private illustrated guide

Use Python 3.10 or later and Pillow. Point `--photo-dir` to the original photo directory from the final poster production pack, then choose an output path outside the publishing directory.

```sh
python3 build.py --photo-dir /path/to/proof26/assets --output /path/to/private-guide.html
```

The image manifest lists original filenames, display captions, and verified photo credits where available. Reported licence details remain attached to the applicable frame. Each entry has up to two selected poster photographs. Other archive views are linked at the relevant entries.

Illustrated galleries stay side by side on larger screens. On mobile, all pairs stack.

## GitHub source link

The footer’s **View source on GitHub** link finds the repository from the standard `owner.github.io/repository/` address. For a custom domain, a local preview, or a source link that works without JavaScript, supply the repository address when building.

```sh
python3 build.py --repo-url https://github.com/owner/street-lights-of-london
```
