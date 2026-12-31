# Birch and Swinnerton-Dyer

The current film runs continuously. Each animation uses normalized time within one paragraph. Changing the duration of that paragraph leaves the geometric construction intact. The editable recording script and the rendered video stay outside this repository.

## Render

Use Python 3.12 with Cairo, FFmpeg and Poppler. Run these commands from the repository root in a virtual environment.

~~~sh
python -m pip install -r bsd_film/requirements.txt
python bsd.py movies
python bsd.py frames --stills --width 1152
python bsd_film/edit.py recording.docx movies review
~~~

The default is 1920 × 1080 at 30 fps. For the faster review render, use **python bsd.py movies --width 1280 --step 2**. The timeline still uses 30 ticks per second. The caption and movie times are estimates for a recording. Edit timing.json after the voice track is recorded.

To use the paper in the opening, download the [896-page rank preprint](https://github.com/openai/math/blob/main/preprints/On-the-Birch-and-Swinnerton-Dyer-Conjecture-for-elliptic-curves-over-Q-December-19-2026/paper.pdf) as proposal.pdf and generate the page textures before rendering. With no textures the opening displays the rank formula.

~~~sh
python bsd_film/opening.py proposal.pdf bsd_film/paper
~~~

The illustrations are sampled according to figures.json. Replace them in the same recording tab when the associated construction changes. Export that tab as a DOCX file with the title, byline and date before the spoken paragraphs. The edit script ignores image paragraphs, checks the number of beats and writes the clean reel, a review with English captions, excerpts and a scene index. The captions follow the text of that export. For a packaged cut, run **python bsd_sync.py recording.docx review** to compare a new export to the release manifest.

## Mathematics and scene order

| Module | Construction |
| --- | --- |
| opening | The paper, three ways of seeing the question and a rational root |
| curves | Projection from a known point of a conic, then one more degree |
| chord | Third intersection, reflection, tangent, identity and two ways to add three points |
| grid | Torsion, a group isomorphism, dependence and independent generators |
| residues | A five-position clock, complete finite grids and cumulative point counts |
| analysis_plot | Individual factors, analytic continuation and the order of vanishing |
| proof | Compatible values at intersections and the return to a two-dimensional lattice |

The plots use the curves **32a2**, **92b1** and **916c1** in Cremona's notation. The torsion subgroup of 32a2 has four elements. A generator of 92b1 is (1, 1). Generators of 916c1 are (0, 1) and (2, 1). On the latter, 2P + Q = (3, −4).

Regenerate the data with PARI/GP 2.17 in this directory.

~~~sh
gp -fq residues_data.gp > residues_data.csv
gp -fq analytic_data.gp > analytic_data.csv
~~~

The experiment uses every good prime through one million. Points in the CSV sample the running product on a logarithmic scale. The rank 0, 1 and 2 guides illustrate the heuristic. The real L-function plots use analytic continuation with the bad factors included. The first nonzero coefficients are approximately 0.65551439, 0.70335749 and 1.59754815. The last includes division by 2 factorial.

Section 1.3 of the preprint motivates the closing illustration. The projected surfaces illustrate necessary compatibility conditions. The scene omits the arithmetic intersection estimates.
