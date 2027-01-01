# Birch and Swinnerton-Dyer

The current film runs continuously. Each animation uses normalized time within one paragraph. Changing the duration of that paragraph leaves the geometric construction intact. The editable recording script and the rendered video stay outside this repository.

## Render

Use Python 3.12, Cairo, FFmpeg, Poppler and TeX Live with pdfLaTeX, standalone, amsmath, amssymb, Latin Modern and graphicx. Prepare the paper images below before rendering the full opening. Run these commands from the repository root in a virtual environment.

~~~sh
python -m pip install -r bsd_film/requirements.txt
python bsd.py movies
python bsd.py frames --stills --width 1536
python bsd_film/edit.py recording.docx movies review
python bsd_film/highlights.py movies review
python bsd_film/tex_review.py review
~~~

The current review and source renders use 1920 × 1080 at 30 fps. On little-endian systems the renderer uses libyuv if available. PyAV handles the same conversion on other machines. For the faster review render, use **python bsd.py movies --width 1280 --step 2**. The timeline still uses 30 ticks per second. The caption and movie times are estimates for a recording. Edit timing.json after the voice track is recorded.

The camera follows a timeline past original illustrations of [Wang and Zahl’s Kakeya paper](https://arxiv.org/abs/2502.17655) and [AlphaEvolve](https://arxiv.org/abs/2506.13131). It then advances to December 2026 for the covers of the two BSD preprints. Download the [896-page rank preprint](https://github.com/openai/math/blob/main/preprints/On-the-Birch-and-Swinnerton-Dyer-Conjecture-for-elliptic-curves-over-Q-December-19-2026/paper.pdf) as proposal.pdf and the [strong BSD preprint](https://github.com/openai/math/blob/main/preprints/The-strong-Birch-and-Swinnerton-Dyer-conjecture-for-elliptic-curves-over-Q-December-25-2026/paper.pdf) as strong.pdf. With no page images the opening uses illustrated title cards and substitutes a page count for the mosaic.

~~~sh
python bsd_film/opening.py proposal.pdf bsd_film/paper --strong strong.pdf
~~~

The illustrations are sampled according to figures.json. Replace them in the same recording tab when the associated construction changes. Export that tab as a DOCX file with the title, byline and date before the spoken paragraphs. The edit script ignores image paragraphs, checks the number of beats and writes the clean reel, a review with English captions, excerpts and a scene index. The captions follow the text of that export. For a packaged cut, run **python bsd_sync.py recording.docx review** to compare a new export to the release manifest.

## Typesetting

All animation lettering passes through pdfLaTeX. The formulas use Computer Modern and the AMS blackboard bold symbols. Timeline dates, credits and instrument markings use the same renderer. The two paper covers retain their original typesetting. The camera, instruments and projected surfaces use Python and Cairo. The older ManimGL scenes are in bsd_manim.py.

On the first render, typeset.py stores cropped, high-resolution masks under ~/.cache/bsd-film/tex. Set BSD_TEX_CACHE to use a different directory. Each full expression is typeset before assigning colors to its terms. Use display fractions for large equations and inline fractions for small labels. After changing an expression in instruments.formula, inspect the term boundaries at HD resolution.

The recording copy uses inline symbols with native Google Docs superscripts and subscripts. bsd_sync.py preserves these as single characters when extracting the plain caption text from Word runs. edit.py keeps the two operands of a relation or binary operation together when breaking captions. The MP4 includes selectable player-rendered text. The last command builds BSD-Review.mkv with selectable bitmap captions typeset by pdfLaTeX. Use a player with PGS support, such as VLC, to view the exact type. Both review files carry the original video stream.

## From a circle to any nonsingular conic

At 04:08 the line stays fixed while the curve through the gold point changes. In the next shot the axes move to that point. After translation the constant vanishes, so substituting `y = mx` gives `x((A + Bm + Cm²)x + D + Em) = 0`. For a nonzero denominator the other intersection has `x = −(D + Em)/(A + Bm + Cm²)` and `y = mx`. The vertical direction is checked separately. In the example `x² + xy + y² = 2x + y`, it gives the second point (0, 1).

In conics.py the rotating line uses a direction vector instead of dividing by a slope that becomes infinite. In the example it passes through (1, 1) at angle π/4. The slides into and out of the construction share the same circle projection as curves.slopes.

## From gallery to graph

At 06:29 the camera crosses the gallery. Seven original paintings use the two real branches of cubics with three distinct real roots. The central canvas and live graph use the same map from mathematical coordinates to image pixels. The glowing pinpoints at (−2, 1), (0, 1) and (2, 1) can therefore stay put as the canvas disappears. Keep the roots and this map in sync in paintings.py, salon.py and curves.py.

The walls, paintings, frames and lighting are drawn locally. Set BSD_SALON_CACHE to a scratch directory to reuse the textures across test renders. Switch to an empty cache after editing the artwork. The standard render needs no cache. The optional highlights command cuts BSD-Gallery.mp4 and a one-minute BSD-Highlights.mp4 from the HD movies. Its shot list is in highlights.py.

## Reviewing a change

Run `python bsd_film/check_layout.py` to sample 61 poses in each of the 59 beats. For faster checks on a single construction, use `python bsd_film/check_layout.py chord --samples 121`. The report gives the zero-based paragraph index and the time within the paragraph, from 0 to 1. It covers labels drawn with the math typesetter. Inspect lettering on the physical props separately. It flags measured boxes less than four pixels apart or inside a 22-pixel margin on the HD canvas. Faint text and exact duplicates during a dissolve are excluded. Check the footage as well, especially where a curve passes close to a coordinate.

Run `python bsd_film/check_spacing.py` to check the gap between headings and plotted objects at 17 specific moments. It draws the scene with the lettering suppressed, then measures the nearest artwork under each formula. Underlines and other intentional marks need visual review.

For a visual continuity check, follow the point (3, −4) from its construction as 2P + Q to the grid address (2, 1). Modulo 5 it coincides with (−2, 1), and modulo 7 the two points separate. Both finite grids include one extra point at infinity in their counts. In the comparison of zeros the two graphs use equal units. The rulers compare each height with its own value at half the horizontal displacement.

## Mathematics and scene order

| Module | Construction |
| --- | --- |
| opening | Travelling timeline, both preprints, a wall of 896 pages and a rational root |
| curves | Drawing compass, rational parametrization of conics, then a gallery of cubics |
| chord | Third intersection, reflection, tangent limit, two ways to add three points and the point at infinity |
| grid | Torsion, a group isomorphism, dependence and independent generators |
| residues | A five-position clock, complete finite grids and cumulative point counts |
| analysis_plot | Individual factors, analytic continuation and the order of vanishing |
| proof | Two curves on a shared surface, recovery of a point and the return to a two-dimensional lattice |

The plots use the curves **32a2**, **92b1** and **916c1** in Cremona's notation. The torsion subgroup of 32a2 has four elements. A generator of 92b1 is (1, 1). Generators of 916c1 are (0, 1) and (2, 1). On the latter, 2P + Q = (3, −4).

Regenerate the data with PARI/GP 2.17 in this directory.

~~~sh
gp -fq residues_data.gp > residues_data.csv
gp -fq analytic_data.gp > analytic_data.csv
~~~

The experiment uses every good prime through one million. Points in the CSV sample the running product on a logarithmic scale. The rank 0, 1 and 2 guides illustrate the heuristic. The real L-function plots use analytic continuation with the bad factors included. The first nonzero coefficients are approximately 0.65551439, 0.70335749 and 1.59754815. The last includes division by 2 factorial.

Section 1.3 of the preprint motivates the closing illustration. The projected surfaces illustrate necessary compatibility conditions. The scene omits the arithmetic intersection estimates.
