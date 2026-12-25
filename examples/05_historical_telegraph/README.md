# A message without a messenger

Historical editorial motion design: a dimensional telegraph key, timed electric contact visualization, a schematic map, and animated paper tape.

On 24 May 1844, Samuel Morse sent the famous message "What hath God wrought?" from the U.S. Capitol in Washington to Alfred Vail at the Mount Clare railroad depot in Baltimore. The experimental line was approximately 40 miles long.

Sources: [Library of Congress, original telegraph message](https://www.loc.gov/item/mcc.019/) and [Invention of the Telegraph](https://www.loc.gov/collections/samuel-morse-papers/articles-and-essays/invention-of-the-telegraph/).

All visuals are newly drawn procedural vector artwork. The key, map, and signal marks are illustrations, not precise reconstructions or literal American Morse transcription. Audio is original procedural harmonics and synchronized mechanical effects.

## Render

After the repository's standard setup, run from its root:

```powershell
.\.venv\Scripts\python.exe examples\05_historical_telegraph\render_demo.py
```

The default render uses standard Windows Georgia, Segoe UI, and Consolas fonts. Other platforms (or alternate art directions) may set `ASQ_FONT_SERIF`, `ASQ_FONT_BOLD`, `ASQ_FONT_REG`, and `ASQ_FONT_MONO` to installed TTF paths. The preview was rendered with Playfair Display, Inter, and DM Mono. Fonts are not bundled.

The script creates `output/A-Message-Without-A-Messenger.mp4` (1280 × 720, 30fps, 10.8s; stereo AAC audio). Pass `--stills` to render eight keyframes instead.

## Polished cut

`render_polished.py` is the refined editorial version: a more dimensional key assembly, timed copper/brass reflections, live page-fold transitions, longer signal traversal and a textured receipt. It preserves the facts, sound workflow and original 10.8-second duration.

```powershell
.\.venv\Scripts\python.exe examples\05_historical_telegraph\render_polished.py
```

It writes `output/A-Message-Without-A-Messenger-Polished.mp4` and its own audio files without replacing the original.
