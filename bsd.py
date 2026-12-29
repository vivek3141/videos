"""The Birch and Swinnerton-Dyer conjecture. Render with ManimGL 1.6.1.

Run from this directory, e.g.:
    manimgl bsd.py Tangent -lw
    manimgl bsd.py -alw

Scenes are in script order. The plays are animation beats, with short
handles for the edit. Extend holds to fit the voice track.
"""

from manimlib import *
from scipy.special import gamma, gammaincc


# The palette used in complex_derivative.py and zagier.py.
A_AQUA = "#8dd3c7"
A_YELLOW = "#ffffb3"
A_LAVENDER = "#bebada"
A_RED = "#fb8072"
A_BLUE = "#80b1d3"
A_ORANGE = "#fdb462"
A_GREEN = "#b3de69"
A_PINK = "#fccde5"
A_GREY = "#d9d9d9"
A_VIOLET = "#bc80bd"


def pt(x, y):
    return np.array([x, y, 0.0])


def eq(tex, x=0, y=0, scale=1, color=WHITE):
    return Tex(tex, color=color).scale(scale).move_to(pt(x, y))


def words(text, x=0, y=0, scale=1, color=WHITE):
    return TexText(text, color=color).scale(scale).move_to(pt(x, y))


def triangle(x, y, a, b, color):
    """Legs go up and right from (x, y)."""
    o = pt(x, y)
    d = min(0.21, a / 2, b / 2)
    mark = (
        VMobject()
        .set_points_as_corners([o + d * UP, o + d * UR, o + d * RIGHT])
        .set_stroke(WHITE, 2)
    )
    return VGroup(
        Polygon(
            o,
            o + b * RIGHT,
            o + a * UP,
            stroke_color=color,
            fill_color=color,
            fill_opacity=0.22,
            stroke_width=4,
        ),
        mark,
    )


def lengths(tri, labels, scale=1):
    o, b, a = tri[0].get_vertices()[:3]
    return VGroup(
        *(
            eq(label, scale=scale).next_to(mid, direction, buff=0.18)
            for label, mid, direction in zip(
                labels, [(o + a) / 2, (o + b) / 2, (a + b) / 2], [LEFT, DOWN, UR]
            )
        )
    )


class RightArea(Scene):
    def construct(self):
        tri = triangle(-5.6, -1.6, 3, 4, A_AQUA)
        labels = lengths(tri, ("3", "4", "5"))
        six = eq(r"\frac{1}{2}\cdot 3\cdot 4=6", -3.6, -2.95, 1.12, A_AQUA)
        self.play(ShowCreation(tri), Write(labels))
        self.play(Write(six))
        self.wait()
        self.play(Write(words("Rational sides", 0, 3.1, 1.3)))
        double = triangle(2.1, -1.6, 2, 4, A_PINK)
        one = eq(r"\frac{1}{2}\cdot 1\cdot 2=1", 4.1, -2.95, 1.12, A_PINK)
        self.play(TransformFromCopy(tri, double), Write(one))
        sides = lengths(double, ("1", "2", r"\sqrt{5}"))
        self.play(Write(sides))
        cross = Cross(sides[2], stroke_color=A_RED)
        self.play(ShowCreation(cross))
        self.wait()
        # Make the product ab constant as the viewer tries other shapes.
        self.play(FadeOut(sides), FadeOut(cross), FadeOut(one))
        a = ValueTracker(1.0)
        double.add_updater(
            lambda t: t.become(
                triangle(2.1, -1.6, 2 * a.get_value(), 4 / a.get_value(), A_PINK)
            )
        )
        area = eq(r"\frac{1}{2}ab=1", 3.9, -2.95, 1.12, A_PINK)
        self.play(Write(area), a.animate.set_value(1.95), run_time=2.2)
        self.play(a.animate.set_value(1.23), run_time=1.8)
        double.clear_updaters()
        self.play(Write(lengths(double, ("a", "b", "?"))))
        self.wait(1.5)


class SixAgain(Scene):
    def construct(self):
        # Same geometric scale throughout, including the very thin triangle.
        small = triangle(-5.5, 0.45, 1.95, 2.6, A_AQUA)
        long = triangle(-5.5, -2.05, 0.65 * 0.7, 0.65 * 120 / 7, A_GREEN)
        self.play(ShowCreation(small), Write(lengths(small, ("3", "4", "5"))))
        self.play(Write(eq(r"\frac{3\cdot4}{2}=6", 2, 1.5, 1.25, A_AQUA)))
        self.wait()
        self.play(TransformFromCopy(small, long), run_time=1.8)
        labels = lengths(long, (r"\frac7{10}", r"\frac{120}7", r"\frac{1201}{70}"), 0.95)
        labels[2].shift(0.35 * UP + 1.2 * LEFT)
        self.play(Write(labels))
        self.play(
            Write(eq(r"\frac12\cdot\frac7{10}\cdot\frac{120}7=6", 3.6, -0.72, 1, A_GREEN))
        )
        self.wait(2)


class PartScene(Scene):
    CONFIG = {"n": 1, "title": "Rational triangles", "title_color": A_RED}

    def construct(self):
        self.play(Write(words(f"Part {self.n}", y=2, scale=1.5)))
        self.play(Write(words(self.title, scale=1.5, color=self.title_color)))
        self.wait()


class PartOne(PartScene):
    CONFIG = {"n": 1, "title": "Rational triangles", "title_color": A_RED}


class ChangeOfVariables(Scene):
    def construct(self):
        tri = triangle(-5.7, -1.2, 3, 4, A_AQUA)
        self.play(ShowCreation(tri), Write(lengths(tri, ("a", "b", "c"))))
        self.play(Write(eq(r"n=\frac{ab}2", -3.7, -2.6, 1.1, A_AQUA)))
        pythagoras = eq(r"c^2-a^2=b^2", 3.15, 2.75, 1.2)
        product = eq(r"(c+a)(c-a)=b^2", 3.15, 2.75, 1.2)
        self.play(Write(pythagoras))
        self.play(TransformMatchingTex(pythagoras, product))
        ratio = eq(r"t=\frac{c+a}{b},\quad \frac1t=\frac{c-a}{b}", 3.15, 1.15, 1.1, A_YELLOW)
        self.play(Write(ratio))
        self.wait()
        diff = eq(r"t-\frac1t=\frac{2a}{b}", 3.15, -0.62, 1.15)
        self.play(TransformFromCopy(ratio, diff))
        self.play(Write(eq(r"\frac{4n}{b^2}=t-\frac1t", 3.15, -2.42, 1.25, A_GREEN)))
        self.wait(2)


class MakeACubic(Scene):
    def construct(self):
        first = eq(r"\frac{4n}{b^2}=t-\frac1t", 0, 2.8, 1.12)
        self.play(Write(first))
        self.play(Write(eq(r"x=nt", -4.8, 1.1, 1.25, A_YELLOW)))
        subst = eq(r"\frac{4n}{b^2}=\frac{x}{n}-\frac{n}{x}", 0, 1.1, 1.15)
        self.play(TransformFromCopy(first, subst))
        self.play(Write(eq(r"\times\,nx^2", 4.55, 1.12, 1.06, A_ORANGE)))
        square = eq(r"\left(\frac{2nx}{b}\right)^2=x^3-n^2x", y=-0.9, scale=1.25)
        self.play(TransformFromCopy(subst, square))
        brace = Brace(square[0][:7], DOWN, buff=0.1, color=A_PINK)
        label = eq("y", scale=1.2, color=A_PINK).next_to(brace, DOWN)
        self.play(GrowFromCenter(brace), Write(label))
        self.wait()
        result = eq(r"E_n:\quad y^2=x^3-n^2x", y=-2.85, scale=1.35, color=A_AQUA)
        self.play(FadeOut(brace), FadeOut(label))
        self.play(Write(result))
        self.wait(2)


def cubic():
    """E_6, with separate display units on x and y."""

    def loc(x, y):
        return pt(0.45 * x - 1.75, 0.055 * y)

    axes = VGroup(
        Line(loc(-9, 0), loc(17.5, 0)),
        Line(loc(0, -55), loc(0, 55)),
    ).set_stroke(A_GREY, 1.6)
    for x in [-6, 6, 12]:
        label = eq(str(x), *loc(x, -7.2)[:2], 0.68)
        if x in [-6, 6]:
            label.shift(0.3 * LEFT)
        axes.add(label)
    curves = VGroup()
    # Cosine / square parameterizations resolve vertical tangents at the roots.
    for branch in [lambda t: -3 + 3 * np.cos(t), lambda t: 6 + 9 * t * t]:
        for sign in (-1, 1):
            xs = branch(np.linspace(0, PI if branch(0) == 0 else 1, 181))
            ys = sign * np.sqrt(np.maximum(0, xs**3 - 36 * xs))
            curves.add(
                VMobject()
                .set_points_as_corners([loc(x, y) for x, y in zip(xs, ys)])
                .set_stroke(A_AQUA, 4)
            )
    return axes, curves, loc


class TriangleToPoint(Scene):
    def construct(self):
        axes, curves, loc = cubic()
        tri = triangle(-5.8, -1.35, 2.7, 3.6, A_AQUA)
        labels = lengths(tri, ("3", "4", "5"))
        t = eq(r"t=\frac{5+3}{4}=2", 2.95, 2.15, 1.1)
        x = eq(r"x=6\cdot2=12", 2.95, 0.55, 1.1, A_YELLOW)
        y = eq(r"y=\frac{2\cdot6\cdot12}{4}=36", 2.95, -1.1, 1.1, A_PINK)
        self.play(ShowCreation(tri), Write(labels))
        for step in (t, x, y):
            self.play(Write(step))
        P = Dot(loc(12, 36), radius=0.105, color=A_YELLOW)
        self.play(
            FadeOut(t),
            FadeOut(tri),
            FadeOut(labels),
            FadeOut(x),
            FadeOut(y),
            ShowCreation(axes),
            run_time=1.4,
        )
        self.play(
            ShowCreation(curves),
            Write(eq(r"E_6:\ y^2=x^3-36x", -4.2, 3.05, 1.05, A_AQUA)),
            run_time=2.2,
        )
        self.play(GrowFromCenter(P), Write(eq("P=(12,36)", 1.7, 2.4, 1, A_YELLOW)))
        self.play(Write(eq(r"36^2=12^3-36\cdot12", -4.45, -2.66, 0.93)))
        self.wait(2)


class Tangent(Scene):
    def construct(self):
        axes, curves, loc = cubic()
        P = Dot(loc(12, 36), color=A_YELLOW, radius=0.095)
        self.add(axes, curves, P, eq("P", 3.3, 2.45, 1, A_YELLOW))
        self.play(Write(eq(r"E_6:\ y^2=x^3-36x", -4.25, 3.05, 1.05, A_AQUA)))
        x = ValueTracker(7.0)

        def height(u):
            return np.sqrt(u**3 - 36 * u)

        def line():
            u = x.get_value()
            slope = (height(u) - 36) / (u - 12) if u != 12 else 5.5
            return Line(
                loc(0, 36 - 12 * slope),
                loc(15, 36 + 3 * slope),
                color=A_YELLOW,
                stroke_width=2.6,
            )

        secant = line()
        moving = Dot(loc(7, height(7)), color=A_PINK, radius=0.095)
        self.play(FadeIn(moving), ShowCreation(secant))
        secant.add_updater(lambda l: l.become(line()))
        moving.add_updater(lambda d: d.move_to(loc(x.get_value(), height(x.get_value()))))
        self.play(x.animate.set_value(12.0), run_time=3)
        secant.clear_updaters()
        self.remove(moving)
        self.play(Write(eq(r"y=\frac{11}{2}x-30", -4.25, 1.85, 1, A_YELLOW)))
        self.play(Write(eq(r"(x-12)^2\left(x-\frac{25}4\right)=0", -4.28, -2.65, 0.94)))
        hit = Dot(loc(6.25, 4.375), color=A_GREEN, radius=0.105)
        self.play(
            GrowFromCenter(hit),
            ShowCreation(Circle(radius=0.3, color=A_GREEN).move_to(hit).set_stroke(width=2)),
        )
        self.wait()
        dest = loc(6.25, -4.375)
        self.play(
            ShowCreation(DashedLine(hit.get_center(), dest, dash_length=0.06)),
            hit.animate.move_to(dest),
        )
        self.play(
            ShowCreation(
                DashedLine(dest + 0.18 * DOWN, pt(0.96, -1.94), color=A_GREEN, stroke_width=2)
            )
        )
        self.play(
            Write(eq(r"2P=\left(\frac{25}4,-\frac{35}8\right)", 0.96, -2.65, 1, A_GREEN))
        )
        self.wait(2)


class BackToSix(Scene):
    def construct(self):
        point = eq(r"2P=\left(\frac{25}4,-\frac{35}8\right)", 0, 2.9, 1.25, A_GREEN)
        self.play(Write(point))
        rules = VGroup(
            *(
                eq(formula, x, 1.05, 0.98, color)
                for x, formula, color in [
                    (-4.4, r"a=\left|\frac{x^2-n^2}{y}\right|", A_YELLOW),
                    (0, r"b=\left|\frac{2nx}{y}\right|", A_PINK),
                    (4.4, r"c=\left|\frac{x^2+n^2}{y}\right|", A_AQUA),
                ]
            )
        )
        self.play(Write(rules), run_time=2)
        tri = triangle(-5.45, -1.9, 0.65 * 0.7, 0.65 * 120 / 7, A_GREEN)
        self.play(ShowCreation(tri))
        nums = lengths(tri, (r"\frac7{10}", r"\frac{120}7", r"\frac{1201}{70}"))
        for rule, num in zip(rules, nums):
            num.set_color(rule.get_color())
            self.play(TransformFromCopy(rule, num))
        self.play(Write(eq(r"\frac{ab}{2}=6", 4.35, -2.82, 1, A_GREEN)))
        self.wait(1.5)


class Directions(Scene):
    """Schematic free parts of three Mordell-Weil groups, modulo torsion."""

    def construct(self):
        self.play(
            Write(
                eq(
                    r"E(\mathbb{Q})\simeq E(\mathbb{Q})_{\rm tors}\oplus\mathbb{Z}^{m}",
                    y=3,
                    scale=1.3,
                )
            )
        )
        centers = [pt(x, -0.15) for x in [-4.85, -0.6, 4.15]]
        for i, (center, color) in enumerate(zip(centers, [A_PINK, A_AQUA, A_YELLOW])):
            self.play(Write(eq("m=" + str(i), center[0], 1.98, 1, color)), run_time=0.65)
            dots = VGroup(
                *(
                    Dot(center + 0.57 * pt(u, v), color=color, radius=0.08)
                    for v in (range(-3, 4) if i == 2 else [0])
                    for u in (range(-3, 4) if i > 0 else [0])
                )
            )
            if i:
                self.play(
                    ShowCreation(
                        Line(center + 1.97 * LEFT, center + 1.97 * RIGHT, stroke_width=2)
                    )
                )
            if i == 2:
                self.play(
                    ShowCreation(
                        Line(center + 1.97 * DOWN, center + 1.97 * UP, stroke_width=2)
                    )
                )
            self.play(LaggedStartMap(GrowFromCenter, dots, lag_ratio=0.085), run_time=1.4)
            if i == 1:
                self.play(
                    Write(
                        VGroup(
                            *(
                                eq(t, center[0] + k * 0.57, -0.67, 0.66)
                                for t, k in [("-P", -1), ("P", 1), ("3P", 3)]
                            )
                        )
                    )
                )
            if i == 2:
                self.play(
                    ShowCreation(Arrow(center, center + 0.57 * RIGHT, buff=0, color=A_RED)),
                    ShowCreation(Arrow(center, center + 0.57 * UP, buff=0, color=A_AQUA)),
                )
            self.play(
                Write(eq([r"\{0\}", r"kP", r"kP+\ell Q"][i], center[0], -2.83, 1.12, color))
            )
        self.wait(2)


class FiniteOrInfinite(Scene):
    def construct(self):
        # Scale both x and y so the two real loci look identical.
        for n, x, color in [(1, -3.5, A_PINK), (6, 3.5, A_AQUA)]:

            def pos(u, v):
                return pt(x - 0.82 + 1.54 * u, 0.76 * v)

            graph = VGroup(
                Line(pos(-1.36, 0), pos(2.53, 0)), Line(pos(0, -2.7), pos(0, 2.7))
            ).set_stroke(A_GREY, 1.4)
            for xs in [
                np.cos(np.linspace(0, PI, 126)) / 2 - 0.5,
                1 + 1.23 * np.linspace(0, 1, 121) ** 2,
            ]:
                for sign in [1, -1]:
                    graph.add(
                        VMobject()
                        .set_points_as_corners(
                            [pos(u, sign * np.sqrt(max(0, u**3 - u))) for u in xs]
                        )
                        .set_stroke(color, 3)
                    )
            self.play(
                ShowCreation(graph),
                Write(
                    eq(
                        r"E_1:\ y^2=x^3-x" if n == 1 else r"E_6:\ y^2=x^3-36x",
                        x,
                        3,
                        1.04,
                        color,
                    )
                ),
                run_time=1.6,
            )
            self.play(
                FadeIn(VGroup(*(Dot(pos(u, 0), color=A_YELLOW) for u in [-1, 0, 1]))),
                Write(eq(r"\mathcal O", x - 2.3, 1.46, 1, A_YELLOW)),
            )
            if n == 6:
                self.play(
                    FadeIn(
                        VGroup(
                            *(
                                Dot(
                                    pos(u, sign * np.sqrt(u**3 - u)),
                                    color=A_GREEN,
                                    radius=0.075,
                                )
                                for sign in [-1, 1]
                                for u in [2, 25 / 24, -0.5]
                            )
                        )
                    )
                )
            self.play(Write(eq(r"m=0\ ?" if n == 1 else r"m\geq 1", x, -2.85, 1.22, color)))
        self.wait(2)


class PartTwo(PartScene):
    CONFIG = {"n": 2, "title": "Counting points", "title_color": A_YELLOW}


def count(n, p):
    """Count solutions to E_n over F_p, including the point at infinity."""
    residues = [0] * p
    for y in range(p):
        residues[y * y % p] += 1
    return 1 + sum(residues[(x**3 - n * n * x) % p] for x in range(p))


# Part two. Counting the points over finite fields.
def residue_grid(p, center, side):
    """One dot per pair of residues. The first row is y = 0."""
    step = side / (p - 1)

    def place(x, y):
        return center + pt(x * step - side / 2, y * step - side / 2)

    lines, dots = VGroup(), VGroup()
    for i in range(p):
        for start, end in [((i, 0), (i, p - 1)), ((0, i), (p - 1, i))]:
            lines.add(Line(place(*start), place(*end), color="#38434c", stroke_width=1.1))
        for j in range(p):
            dots.add(Dot(place(i, j), radius=min(0.043, step / 11), color="#76838b"))
    return VGroup(lines, dots), place


def finite_points(n, p, place, color, radius):
    return VGroup(
        *[
            Dot(place(x, y), color=color, radius=radius)
            for x in range(p)
            for y in range(p)
            if (y**2 - x**3 + n**2 * x) % p == 0
        ]
    )


class FiveByFive(Scene):
    def construct(self):
        title = eq(r"E_6\qquad y^2 \equiv x^3 - 36x \pmod 5", 0, 3.28, 1.25, A_AQUA)
        base, place = residue_grid(5, pt(-3.55, -0.12), 4.42)
        labels = VGroup()
        for i in range(5):
            labels.add(eq(str(i), scale=0.84).next_to(place(i, 0), DOWN, 0.28))
            labels.add(eq(str(i), scale=0.84).next_to(place(0, i), LEFT, 0.32))
        labels.add(eq("x").next_to(place(4, 0), RIGHT, 0.38))
        labels.add(eq("y").next_to(place(0, 4), UP, 0.27))
        self.play(Write(title))
        self.play(ShowCreation(base[0]), FadeIn(base[1]), Write(labels), run_time=1.6)
        self.wait(0.4)

        column = Line(place(2, 0), place(2, 4), color=A_YELLOW, stroke_width=3)
        choice = eq("x=2", 3.25, 2.03, 1.14, A_YELLOW)
        self.play(ShowCreation(column), Write(choice), labels[4].set_color, A_YELLOW)
        rhs = eq(r"2^3-36\cdot 2 = -64", 3.25, 1.13, 1.02)
        test = eq(r"y^2 \equiv 1 \pmod 5", 3.25, 0.18, 1.06)
        self.play(Write(rhs))
        self.play(Write(test))
        points = finite_points(6, 5, place, A_AQUA, 0.136)
        for i, y in enumerate([1, 4]):
            ring = Circle(radius=0.23, color=A_YELLOW, stroke_width=2).move_to(place(2, y))
            answer = eq(str(y) + r"^2 \equiv 1", 1.96 + 2.58 * i, -0.78, 1.08, A_YELLOW)
            self.play(Write(answer), ShowCreation(ring), GrowFromCenter(points[i + 2]))
            self.wait(0.35)

        others = VGroup(*[points[k] for k in [0, 1, 4, 5, 6]])
        self.play(
            FadeOut(column),
            LaggedStartMap(GrowFromCenter, others, lag_ratio=0.3),
            run_time=1.7,
        )
        seven = eq("7", 1.66, -2.26, 1.43, A_AQUA)
        extra = eq("+1", 2.69, -2.26, 1.43, A_YELLOW)
        total = eq("=8", 4.1, -2.26, 1.43)
        infinity = words("point at infinity", 2.69, -3.31, 0.75, A_YELLOW)
        self.play(TransformFromCopy(points, seven))
        self.play(Write(extra), FadeIn(infinity, UP * 0.2))
        self.play(Write(total))
        self.wait(1.5)


class SameCounts(Scene):
    def construct(self):
        centers = [-4.36, 4.36]
        colors = [A_PINK, A_AQUA]
        titles = VGroup(
            eq(r"E_1\quad y^2=x^3-x", centers[0], 3.13, 1.04, A_PINK),
            eq(r"E_6\quad y^2=x^3-36x", centers[1], 3.13, 1.04, A_AQUA),
        )
        header = VGroup(
            *[
                eq(t, x, 2, 0.94, c)
                for t, x, c in [
                    ("p", -1.21, A_YELLOW),
                    ("E_1", 0, A_PINK),
                    ("E_6", 1.21, A_AQUA),
                ]
            ]
        )
        rule = Line(pt(-1.66, 1.54), pt(1.66, 1.54), color=A_GREY, stroke_width=1.2)
        self.play(Write(titles), Write(header), ShowCreation(rule), run_time=1.6)
        old = VGroup()
        for i, p in enumerate([5, 7, 11, 13]):
            row = 0.94 - i * 0.96
            grids, dots, sums, counts = VGroup(), VGroup(), VGroup(), VGroup()
            for j, n in enumerate([1, 6]):
                grid, place = residue_grid(p, pt(centers[j], 0), 4.2)
                sol = finite_points(n, p, place, colors[j], 0.141 - i * 0.012)
                grids.add(grid)
                dots.add(sol)
                sums.add(
                    eq(f"{len(sol)}+1={len(sol) + 1}", centers[j], -3.03, 1.08, colors[j])
                )
                counts.add(eq(str(len(sol) + 1), 1.21 * j, row, 1.08, colors[j]))
            p_label = eq(str(p), -1.21, row, 1.03, A_YELLOW)
            animations = [Write(p_label), FadeIn(grids)]
            if len(old):
                animations.append(FadeOut(old))
            self.play(*animations, run_time=0.77)
            self.play(
                *[LaggedStartMap(GrowFromCenter, s, lag_ratio=0.14) for s in dots],
                run_time=1.18,
            )
            self.play(FadeIn(sums, 0.16 * UP), run_time=0.57)
            self.play(
                *[TransformFromCopy(sums[j], counts[j]) for j in range(2)], run_time=0.7
            )
            old = VGroup(grids, dots, sums)
            self.wait(0.45)
        mark = SurroundingRectangle(VGroup(p_label, counts), color=A_YELLOW, buff=0.19)
        self.play(ShowCreation(mark))
        self.wait(1.5)


class PrimeRace(Scene):
    def construct(self):
        # Hold each product constant until the next prime. Start at 5
        # to omit the primes of bad reduction of either curve.
        limit = 5000
        primes = [
            p
            for p in range(5, limit + 1, 2)
            if all(p % d for d in range(3, int(np.sqrt(p)) + 1, 2))
        ]
        title = eq(r"\prod_{5\leq p\leq X}\frac{\#E(\mathbb F_p)}{p}", 0, 3.01, 1.05)
        self.play(Write(title))

        def pos(x, y):
            return pt(-5.92 + 10.08 * np.log10(x / 5) / 3, -2.85 + 0.368 * y)

        axes = VGroup(
            Line(pos(5, 0), pos(limit, 0), stroke_width=2.0),
            Line(pos(5, 0), pos(5, 13), stroke_width=2.0),
            eq("X", 5.43, -3.24, 0.93),
        )
        for y in (0, 3, 6, 9, 12):
            axes.add(eq(str(y), scale=0.76).next_to(pos(5, y), LEFT, 0.23))
            if y:
                axes.add(Line(pos(5, y), pos(limit, y), color="#3b4249", stroke_width=1.1))
        for x in (5, 10, 50, 100, 500, 1000, 5000):
            axes.add(Line(pos(x, 0), pos(x, -0.3), stroke_width=1.7))
            axes.add(eq(str(x), scale=0.72).next_to(pos(x, 0), DOWN, 0.25))
        self.play(FadeIn(axes), run_time=1.3)
        paths, labels = VGroup(), VGroup()
        for n, color in [(6, A_AQUA), (1, A_PINK)]:
            product = 1.0
            points = []
            for p in primes:
                points.append(pos(p, product))
                product *= count(n, p) / p
                points.append(pos(p, product))
            end = pos(limit, product)
            points.append(end)
            path = VMobject(color=color, stroke_width=2.8)
            path.set_points_as_corners(points)
            paths.add(path)
            labels.add(
                VGroup(
                    eq(f"E_{n}", 5.43, end[1] + 0.29, 0.99, color),
                    eq(f"{product:.3f}", 5.43, end[1] - 0.29, 0.83, color),
                    Dot(end, radius=0.075, color=color),
                )
            )

        # Give the two paths the same horizontal cutoff even when their
        # vertical jumps differ. Each prime contributes two line segments.
        stops = np.log([*primes, limit])

        def reveal(t):
            u = interpolate(stops[0], stops[-1], t)
            k = np.searchsorted(stops, u, side="right") - 1
            if k == len(primes):
                return 1
            fraction = (u - stops[k]) / (stops[k + 1] - stops[k])
            return (2 * k + 1 + fraction) / (2 * len(primes))

        cursor = Line(pos(5, 0), pos(5, 13), color=A_YELLOW, stroke_width=1.5)
        self.play(
            *[ShowCreation(path, rate_func=reveal) for path in paths],
            ApplyMethod(cursor.shift, pos(limit, 0) - pos(5, 0), rate_func=linear),
            run_time=10,
        )
        self.play(FadeOut(cursor), FadeIn(labels))
        self.wait(1.6)


class OneEulerFactor(Scene):
    def construct(self):
        # Work with one GOOD factor at a time at s=1.
        self.play(Write(eq(r"N_p=\#E(\mathbb F_p)", -3.5, 2.95, 1.13, A_AQUA)))
        self.play(Write(eq(r"a_p=p+1-N_p", 3.5, 2.95, 1.13, A_YELLOW)))
        product = eq(
            r"L(E,s)=\prod_{p\ \mathrm{good}}"
            r"\frac{1}{1-a_p p^{-s}+p^{1-2s}}\cdot"
            r"\prod_{p\ \mathrm{bad}} L_p(E,s)",
            y=1.14,
            scale=1.09,
        )
        self.play(Write(product), run_time=2.25)
        self.play(Write(eq(r"\Re(s)>\frac32", 5.5, 2.1, 0.65, A_GREY)))
        self.wait()
        single = eq(r"\frac{1}{L_p(E,s)}=1-a_p p^{-s}+p^{1-2s}", y=-0.92, scale=1.1)
        self.play(TransformFromCopy(product, single))
        self.play(Write(eq(r"s=1", -5.5, -1, 0.98, A_PINK)))
        chain = eq(
            r"1-\frac{a_p}{p}+\frac{1}{p}"
            r"=\frac{p+1-a_p}{p}",
            -1.48,
            -2.58,
            1.14,
        )
        self.play(Write(chain))
        answer = eq(r"=\frac{N_p}{p}", 3.05, -2.58, 1.14, A_AQUA)
        self.play(Write(answer), run_time=1.3)
        self.play(ShowCreation(SurroundingRectangle(answer, color=A_AQUA, buff=0.14)))
        self.wait(2)


class OrderOfZero(Scene):
    def construct(self):
        series = eq(r"L(E,s)=c_0+c_1(s-1)+c_2(s-1)^2+\cdots", y=3, scale=1.16)
        self.play(Write(series), run_time=2)
        for k, color in enumerate([A_PINK, A_AQUA, A_YELLOW]):
            x = 4.48 * (k - 1)
            center = pt(x, -0.2)
            axes = VGroup(
                Line(center + 1.85 * LEFT, center + 1.85 * RIGHT),
                Line(center + 1.42 * UP, center + 1.4 * DOWN),
            ).set_stroke(A_GREY, 1.7)
            axes.add(eq("1", x - 0.18, -0.47, 0.66), eq("s", x + 1.9, -0.49, 0.76))
            f = [lambda t: 0.83 + 0.11 * t, lambda t: 0.73 * t, lambda t: 0.53 * t * t][k]
            graph = ParametricCurve(
                lambda t: center + pt(t, f(t)),
                (-1.54, 1.54, 0.025),
                color=color,
                stroke_width=4,
            )
            dot = Dot(center + f(0) * UP, color=color, radius=0.09)
            self.play(FadeIn(axes), ShowCreation(graph), run_time=1.28)
            self.play(FadeIn(dot), Write(eq("r=" + str(k), x, 1.83, 1.03, color)))
            self.play(
                Write(
                    eq(
                        [r"c_0\ne0", r"c_0=0,\ c_1\ne0", r"c_0=c_1=0,\ c_2\ne0"][k],
                        x,
                        -2.32,
                        0.76,
                        color,
                    )
                )
            )
        self.play(Write(words("Local models", y=-3.35, scale=0.7, color=A_GREY)))
        self.wait(1.7)


def real_L(n, s):
    """L(E_n,s) for 0<s<2. Split the Mellin integral of the modular form
    at 1/sqrt(N) and reflect the lower half using the functional equation.
    At n=6, even the slowest tail decays like exp(-2*pi*k/24).
    """
    conductor, sign = {1: (32, 1), 6: (576, -1)}[n]
    t = 2 * np.pi / np.sqrt(conductor)
    coeff = np.zeros(161)
    coeff[1] = 1
    for k in range(2, len(coeff)):
        p = next(d for d in range(2, k + 1) if k % d == 0)
        j = k // p
        if (2 * n) % p:  # All bad primes here have additive reduction.
            ap = p + 1 - count(n, p) if j == 1 else coeff[p]
            coeff[k] = ap * coeff[j] - (p * coeff[j // p] if j % p == 0 else 0)

    def side(v):
        return sum(coeff[k] * gammaincc(v, k * t) / k**v for k in np.flatnonzero(coeff))

    return side(s) + sign * t ** (2 * s - 2) * gamma(2 - s) / gamma(s) * side(2 - s)


class AtTheCenter(Scene):
    def construct(self):
        def pos(s, value):
            return pt(10 * (s - 1), 2.33 * value + 0.15)

        axes = VGroup(Line(pos(0.42, 0), pos(1.58, 0)), Line(pos(1, -1.28), pos(1, 1.02)))
        axes.set_stroke(A_GREY, 1.6)
        for s in (0.5, 1, 1.5):
            axes.add(Line(pos(s, -0.055), pos(s, 0.055), stroke_width=2))
            axes.add(eq(str(s), scale=0.78).next_to(pos(s, 0), DR, buff=0.12))
        self.play(ShowCreation(axes), Write(eq("s", 6.15, 0.13, 0.9)))
        grid = np.linspace(0.5, 1.5, 201)
        self.play(Write(words("What happens at $s=1$?", y=3.23, scale=1.2)))
        for n, c in [(1, A_PINK), (6, A_AQUA)]:
            vals = real_L(n, grid)
            path = (
                VMobject()
                .set_points_as_corners([pos(u, v) for u, v in zip(grid, vals)])
                .set_stroke(c, 4)
            )
            name = eq("L(E_" + str(n) + ",s)", -4.18, 1.85 if n == 1 else -0.82, 0.91, c)
            self.play(Write(name), ShowCreation(path), run_time=2.1)
            dot = Dot(pos(0.5, vals[0]), color=c, radius=0.1)
            # Half of the arclength need not occur at the middle abscissa.
            to_center = VMobject().set_points_as_corners(
                [pos(u, v) for u, v in zip(grid, vals) if u <= 1]
            )
            self.play(MoveAlongPath(dot, to_center), run_time=1.8)
            if n == 1:
                self.play(Write(eq(r"L(E_1,1)\approx 0.656", 3.19, 2.58, 0.85, c)))
            else:
                tangent = Line(
                    pos(0.7, -0.3 * 1.90246),
                    pos(1.3, 0.3 * 1.90246),
                    color=A_YELLOW,
                    stroke_width=2.4,
                )
                self.play(ShowCreation(tangent), Write(eq(r"L(E_6,1)=0", 3.58, -1.25, 1, c)))
                self.play(Write(eq(r"L'(E_6,1)\approx1.902", 3.58, -2.05, 0.95, A_YELLOW)))
        self.wait(2)


class RankEquality(Scene):
    def construct(self):
        title = words("The Birch and Swinnerton-Dyer conjecture", y=3.05, scale=1.12)
        self.play(Write(title), run_time=2)
        lattice = VGroup(
            *(
                Dot(pt(-3.52 + 0.55 * i, 0.83 + 0.55 * j), radius=0.062, color=A_AQUA)
                for i in range(-4, 5)
                for j in range(-2, 3)
            )
        )
        arrows = VGroup(
            *(
                Arrow(pt(-3.52, 0.83), pt(-3.52, 0.83) + 1.1 * d, buff=0, color=A_YELLOW)
                for d in [UP, RIGHT]
            )
        )
        self.play(LaggedStartMap(GrowFromCenter, lattice, lag_ratio=0.04), run_time=1.75)
        self.play(ShowCreation(arrows))
        center = pt(3.52, -0.13)
        self.play(
            ShowCreation(
                VGroup(
                    Line(center + 2.4 * LEFT, center + 2.4 * RIGHT),
                    Line(center + 0.25 * DOWN, center + 2.51 * UP),
                ).set_stroke(A_GREY, 1.7)
            )
        )
        self.play(
            ShowCreation(
                ParametricCurve(
                    lambda u: center + pt(u, 0.49 * u * u),
                    (-2.1, 2.1, 0.03),
                    color=A_PINK,
                    stroke_width=4,
                )
            ),
            Write(eq("1", 3.5, -0.55, 0.74)),
        )
        self.play(
            Write(eq(r"\operatorname{rank} E(\mathbb Q)", -3.52, -1.47, 1.42, A_AQUA)),
            Write(eq(r"\operatorname{ord}_{s=1}L(E,s)", 3.52, -1.47, 1.35, A_PINK)),
        )
        self.play(Write(eq("=", 0, -1.47, 1.6, A_YELLOW)))
        self.play(
            Write(words("Independent directions", -3.52, -2.69, 0.87)),
            Write(words("Order of the zero", 3.52, -2.69, 0.87)),
        )
        self.wait(2)


class PartThree(PartScene):
    CONFIG = {"n": 3, "title": "Counting intersections", "title_color": A_ORANGE}


class SharedValues(Scene):
    """Rank paper, Fig. 1 and Example 1.5. The graphs are schematic."""

    def construct(self):
        def graph(f, color):
            return ParametricCurve(
                lambda x: pt(-3.45 + x, f(x)),
                (-2.8, 2.8, 0.08),
                color=color,
                stroke_width=5,
            )

        title = words("One condition per crossing", y=3.15, scale=1.4)
        c1 = graph(lambda x: 0.12 * x, A_AQUA)
        c2 = graph(lambda x: 0.12 * x + 0.36 * (x**2 - 2.56), A_PINK)
        self.play(Write(title))
        self.play(ShowCreation(c1), ShowCreation(c2), run_time=1.5)
        marks = VGroup()
        rows = VGroup()
        for i, (x, tag, a, b) in enumerate([(-1.6, "z", "3", "8"), (1.6, "z'", "5", "4")]):
            dot = Dot(pt(-3.45 + x, 0.12 * x), color=A_YELLOW, radius=0.1)
            name = eq(tag, color=A_YELLOW).next_to(dot, UP, buff=0.26)
            marks.add(dot, name)
            y = 0.85 - 1.7 * i
            row = VGroup(
                eq(r"f(" + tag + ")=" + a, 2, y, 1.25, A_AQUA),
                eq(r"g(" + tag + ")=" + b, 5.15, y, 1.25, A_PINK),
            )
            self.play(FadeIn(dot), Write(name), Write(row))
            self.wait(0.4)
            self.play(
                Transform(row[1], eq("g(" + tag + ")=" + a, 5.15, y, 1.25, A_PINK)),
                Flash(dot, color=A_YELLOW, flash_radius=0.3),
            )
            rows.add(row)
        same = words("Both values must agree.", 3.5, -2.35, 0.98, A_YELLOW)
        self.play(Write(same))
        self.wait()

        diag = graph(lambda x: 0.62 * x, A_AQUA)
        frob = graph(lambda x: 0.62 * x - 0.23 * x * (x**2 - 3.24), A_PINK)
        self.play(
            FadeOut(marks),
            FadeOut(rows),
            FadeOut(same),
            ReplacementTransform(title, words("Counting fixed points", y=3.15, scale=1.4)),
        )
        legend = VGroup(
            eq(r"\Delta=\{(P,P)\}", 3.5, 1.58, 1.16, A_AQUA),
            eq(r"\Gamma_j=\{(P,F^j(P))\}", 3.5, 0.55, 1.16, A_PINK),
        )
        self.play(Transform(c1, diag), Transform(c2, frob), Write(legend), run_time=1.8)
        self.play(Write(words("Schematic", -3.45, -2.22, 0.78, A_GREY)))
        dots = VGroup(
            *(
                Dot(pt(-3.45 + x, 0.62 * x), color=A_YELLOW, radius=0.1)
                for x in (-1.8, 0, 1.8)
            )
        )
        self.play(LaggedStartMap(GrowFromCenter, dots, lag_ratio=0.4))
        self.play(Write(eq(r"F^j(P)=P", 3.5, -1.07, 1.46, A_YELLOW)))
        self.play(Write(eq(r"\#(\Delta\cap\Gamma_j)=\#E(\mathbb F_{p^j})", 0, -3.04, 1.27)))
        self.wait(1.5)


class OneCondition(Scene):
    """A toy version of the congruences in the intersection argument."""

    def construct(self):
        self.play(
            Write(eq(r"u=0", -3.41, 2.95, 1.3, A_AQUA)),
            Write(eq(r"u+5v=0", 3.41, 2.95, 1.3, A_PINK)),
        )

        # Two lines in coefficient space. Right panel will instead show F_5.
        def pos(u, v):
            return pt(-3.41 + 0.46 * u, 0.46 * v)

        axes = VGroup(
            Line(pos(-5, 0), pos(5, 0)), Line(pos(0, -4.5), pos(0, 4.5))
        ).set_stroke(A_GREY, 1.6)
        vertical = Line(pos(0, -4.5), pos(0, 4.5), color=A_AQUA, stroke_width=5)
        slant = Line(pos(-5, 1), pos(5, -1), color=A_PINK, stroke_width=5)
        self.play(FadeIn(axes), ShowCreation(vertical), ShowCreation(slant))
        self.play(
            FadeIn(Dot(pos(0, 0), color=A_YELLOW, radius=0.11)),
            Write(eq(r"\mathbb Q:\quad (0,0)", -3.41, -2.93, 1.08, A_YELLOW)),
        )
        self.play(Write(eq(r"\xrightarrow{\bmod\ 5}", 0, 0, 0.94)))

        def cell(u, v):
            return pt(1.7 + 0.9 * u, -1.8 + 0.9 * v)

        grid = VGroup(
            *(Dot(cell(u, v), radius=0.06, color=A_GREY) for u in range(5) for v in range(5))
        )
        self.play(
            FadeIn(grid), Write(eq(r"\mathbb F_5:\quad (0,v)", 3.5, -2.93, 1.08, A_YELLOW))
        )
        for i in range(5):
            self.play(
                GrowFromCenter(Dot(cell(0, i), color=A_AQUA, radius=0.105)),
                ShowCreation(
                    Circle(radius=0.18, color=A_PINK, stroke_width=3).move_to(cell(0, i))
                ),
                run_time=0.46,
            )
        self.wait(2)


class SlidingIntervals(Scene):
    """The factor T - j log p is the overlap of two copies of an interval."""

    def construct(self):
        top, bottom = 1.80, 0.65
        start, width = -6.35, 2.93
        self.play(Write(words("How much do they overlap?", y=3.19, scale=1.36)))

        def bar(x, y, color):
            return VGroup(
                Line(pt(x, y), pt(x + width, y), color=color, stroke_width=7),
                *(
                    Line(pt(z, y - 0.13), pt(z, y + 0.13), color=color)
                    for z in (x, x + width)
                ),
            )

        first = bar(start, top, A_AQUA)
        second = bar(start, bottom, A_PINK)
        self.play(ShowCreation(first), Write(eq("T", start + width / 2, 2.26, 0.92, A_AQUA)))
        self.play(TransformFromCopy(first, second))
        self.remove(second)

        # Horizontal distance on the graph is measured in units of T.
        def track(t):
            left = start + width * t
            area = Rectangle(
                width=max(0.001, (1 - t) * width),
                height=top - bottom,
                fill_color=A_YELLOW,
                fill_opacity=0.26,
                stroke_width=0,
            ).move_to(pt(0.5 * (left + start + width), (top + bottom) / 2))
            x = 3.5 + 2.36 * t
            y = 0.16 + 1.9 * (1 - t)
            return VGroup(
                area,
                bar(left, bottom, A_PINK),
                Line(pt(x, 0.16), pt(x, y + 0.001), color=A_YELLOW, stroke_width=3),
                Dot(pt(x, y), color=A_YELLOW, radius=0.095),
            )

        moving = track(0)
        self.add(moving)
        self.wait(0.5)
        self.play(
            UpdateFromAlphaFunc(moving, lambda m, a: m.become(track(a))),
            ShowCreation(Line(pt(3.5, 2.06), pt(5.86, 0.16), color=A_YELLOW)),
            run_time=2.8,
            rate_func=linear,
        )
        self.play(
            ShowCreation(Line(pt(1.14, 0.16), pt(3.5, 2.06), color=A_YELLOW)),
            ShowCreation(Line(pt(0.7, 0.16), pt(6.32, 0.16), color=A_GREY, stroke_width=2)),
            Write(eq("-T", 1.14, -0.22, 0.82)),
            Write(eq("T", 5.86, -0.22, 0.82)),
            Write(eq("0", 3.5, -0.22, 0.82)),
        )
        self.play(
            UpdateFromAlphaFunc(moving, lambda m, a: m.become(track(1 - 0.56 * a))),
            run_time=2.3,
        )
        shift = DoubleArrow(
            pt(start, 0.2),
            pt(start + 0.44 * width, 0.2),
            buff=0,
            color=A_PINK,
            thickness=0.025,
        )
        self.play(
            ShowCreation(shift),
            Write(eq(r"u=j\log p", -5.65, -0.33, 0.88, A_PINK)),
            Write(eq("u", 3.5 + 2.36 * 0.44, -0.22, 0.9, A_PINK)),
        )
        self.play(
            Write(eq(r"T-j\log p", -2.51, -0.33, 1.02, A_YELLOW)),
            Write(eq(r"(T-|u|)_+", 5.32, 2.0, 0.95, A_YELLOW)),
        )
        weighted = (
            VGroup(
                eq(
                    r"\lim_{T\to\infty}\frac{2}{T^2}\sum_{\substack{p\ {\rm good},\ j\ge 1\\p^j<e^T}}"
                ),
                eq(r"(T-j\log p)", color=A_YELLOW),
                eq(r"\frac{\big(\#E(\mathbb F_{p^j})-1-p^j\big)\log p}{p^j}"),
                eq("=r", color=A_PINK),
            )
            .arrange(RIGHT, buff=0.15)
            .move_to(pt(0, -2.1))
        )
        self.play(Write(weighted), run_time=2.5)
        self.wait(1.5)


class TwoBounds(Scene):
    """Leading-order height estimates, then the reverse direction in §1.3."""

    def construct(self):
        def block(label, x, y, width, color):
            return VGroup(
                Rectangle(
                    width=width,
                    height=0.8,
                    stroke_width=2,
                    color=color,
                    fill_color=color,
                    fill_opacity=0.23,
                ).move_to(pt(x, y)),
                eq(label, x, y, 1.1, color),
            )

        title = words("From points to vanishing", 0, 3.17, 1.36, A_AQUA)
        sub = words("Change in height, to leading order", y=2.13, scale=0.96)
        self.play(Write(title), Write(sub))
        bars = VGroup(
            words("Lower bound", -4.44, 0.96, 0.99),
            block("m", -1, 0.96, 2.82, A_AQUA),
            block("m", 1.82, 0.96, 2.82, A_AQUA),
            words("Upper bound", -4.44, -0.22, 0.99),
            block("m", -1, -0.22, 2.82, A_AQUA),
            block("Q", 2.62, -0.22, 4.42, A_YELLOW),
        )
        self.play(LaggedStartMap(FadeIn, bars, lag_ratio=0.3), run_time=2.35)
        estimate = eq(r"2m\le m+Q", y=-1.55, scale=1.28)
        correction = eq(r"m\le Q", y=-1.55, scale=1.28)
        avg = eq(r"\lim_{T\to\infty}\mathbb E[Q]=r", y=-2.81, scale=1.05, color=A_YELLOW)
        self.play(Write(estimate))
        self.play(ReplacementTransform(estimate, correction))
        self.play(Write(avg))
        self.wait(0.7)
        bound = eq(r"m\le r", y=-1.55, scale=1.42, color=A_AQUA)
        self.play(ReplacementTransform(correction, bound))
        self.wait(0.7)
        rev = words("From vanishing to points", y=3.17, scale=1.36, color=A_PINK)
        self.play(FadeOut(VGroup(bars, sub, avg, bound)), ReplacementTransform(title, rev))
        loss = words("Loss of dimension", -2.05, 1.12, 1.1)
        term = eq(r"\longrightarrow\quad rt^2", 2.08, 1.12, 1.35, A_YELLOW)
        self.play(Write(loss), Write(term))
        test = eq(
            r"\Vert u+v\Vert ^2-\Vert u\Vert ^2-\Vert v\Vert ^2=2\langle u,v\rangle",
            y=-0.7,
            scale=1.13,
        )
        self.play(Write(test))
        self.play(FadeOut(loss), FadeOut(term), test.animate.shift(2.52 * UP))

        base = pt(-4.36, -1.63)
        tip = base + 2.5 * RIGHT
        u = Arrow(base, tip, color=A_AQUA, buff=0)
        v = Arrow(base, base + pt(2, 1.5), color=A_PINK, buff=0)
        vl = eq("v", -2.2, 0.16, 1.17, A_PINK)
        self.play(
            GrowArrow(u), Write(eq("u", -1.56, -1.63, 1.17, A_AQUA)), GrowArrow(v), Write(vl)
        )
        self.play(
            Rotate(v, angle=np.arctan2(2, 1.5), about_point=base),
            vl.animate.move_to(base + pt(-0.34, 2.35)),
            run_time=1.7,
        )
        right_angle = VMobject(color=A_YELLOW, stroke_width=3)
        right_angle.set_points_as_corners(
            [base + 0.35 * RIGHT, base + pt(0.35, 0.35), base + 0.35 * UP]
        )
        gram = eq(
            r"\begin{pmatrix}\langle u,u\rangle&\langle u,v\rangle\\"
            r"\langle v,u\rangle&\langle v,v\rangle\end{pmatrix}",
            2.68,
            -0.35,
            1.09,
        )
        eye = eq(r"\begin{pmatrix}1&0\\0&1\end{pmatrix}", 2.68, -0.35, 1.32, A_YELLOW)
        self.play(ShowCreation(right_angle), Write(gram))
        self.play(ReplacementTransform(gram, eye))
        self.play(Write(words("Two independent directions", 2.68, -1.98, 0.95, A_YELLOW)))
        self.play(Write(eq(r"\langle u,v\rangle=0", -3.2, -2.77, 1.11)))
        self.wait(1.5)


class TheAverage(Scene):
    """Why estimating the mean alone would miss a direction (rank paper, p. 9)."""

    def construct(self):
        self.play(Write(words("How many directions?", y=3.18, scale=1.32)))

        def pair(x, orientation):
            return VGroup(
                Arrow(pt(x - 1, 1.96), pt(x + 1, 1.96), buff=0, color=A_AQUA),
                Arrow(
                    pt(x - orientation, 1.4), pt(x + orientation, 1.4), buff=0, color=A_PINK
                ),
            )

        plus = eq(r"\begin{pmatrix}1&1\\1&1\end{pmatrix}", -4.26, 0.02, 1.12)
        minus = eq(r"\begin{pmatrix}1&-1\\-1&1\end{pmatrix}", 4.26, 0.02, 1.12)
        for x, d, gram in [(-4.26, 1, plus), (4.26, -1, minus)]:
            self.play(ShowCreation(pair(x, d)))
            self.play(Write(gram))
            self.play(Write(eq(r"\mathrm{rank}=1", x, -1.48, 0.98, A_YELLOW)))
        self.play(Write(words("Average", 0, 1.72, 1.02)))
        eye = eq(r"\begin{pmatrix}1&0\\0&1\end{pmatrix}", 0, 0.02, 1.12, A_GREEN)
        self.play(
            TransformFromCopy(plus, eye), TransformFromCopy(minus, eye.copy()), run_time=1.6
        )
        self.play(Write(eq(r"\mathrm{rank}=2", 0, -1.48, 0.98, A_GREEN)))
        self.play(
            Write(
                eq(
                    r"\lambda=0\quad\Longrightarrow\quad"
                    r"\left(\lambda-\tfrac14\right)^2=\tfrac1{16}",
                    y=-2.94,
                    scale=1.12,
                )
            )
        )
        self.wait(2)


class HiddenPoint(Scene):
    """The plane cubic analogy in §1.3.3. The pencil singles out (12, 36)."""

    def construct(self):
        def coords(x, y):
            return pt(-4.71 + 0.24 * x, -0.23 + 0.043 * y)

        def branch(t):
            # x = 6 + t² removes the square-root singularity at (6,0).
            x = 6 + t**2
            return coords(x, t * np.sqrt(x * (x + 6)))

        loop = ParametricCurve(
            lambda t: coords(-3 - 3 * np.cos(t), 3 * np.sin(t) * np.sqrt(9 + 3 * np.cos(t))),
            (0, TAU, 0.05),
            color=A_AQUA,
            stroke_width=5,
        )
        arc = ParametricCurve(branch, (-2.94, 2.94, 0.03), color=A_AQUA, stroke_width=5)
        title = words("Can you recover the point?", y=3.19, scale=1.4)
        self.play(Write(title))
        curve = eq("y^2=x^3-36x", -4.56, -1.49, 0.96, A_AQUA)
        self.play(ShowCreation(arc), ShowCreation(loop), Write(curve))
        p = coords(12, 36)
        lines = VGroup()
        for slope in (-0.19, -0.03, 0.14, 0.33, 0.57, 0.91, 1.45, 2.62, 6.1):
            left = min(4.72, 3.72 / abs(slope))
            right = min(1.64, 1.18 / abs(slope))
            lines.add(
                Line(
                    p - left * pt(1, slope),
                    p + right * pt(1, slope),
                    stroke_width=2.4,
                    color=A_YELLOW,
                    stroke_opacity=0.74,
                )
            )

        label = words("Lines through a point", 3.57, 1.84, 1.05, A_YELLOW)
        form = eq(r"ax+by+c=0", 3.57, 0.84, 1.18)
        self.play(Write(label), Write(form), FadeOut(curve), ShowCreation(lines[0]))
        self.play(LaggedStartMap(ShowCreation, lines[1:], lag_ratio=0.35), run_time=3.2)
        dot = Dot(p, radius=0.11, color=A_RED)
        self.play(GrowFromCenter(dot), Flash(p, color=A_RED, flash_radius=0.42))
        data = eq(r"12a+36b+c=0", 3.57, -0.17, 1.18, A_YELLOW)
        answer = eq("P=(12,36)", 3.57, -1.3, 1.26, A_RED)
        self.play(Write(data))
        self.play(Write(answer))
        self.wait()
        self.play(
            FadeOut(VGroup(label, form, data, answer)),
            ReplacementTransform(
                title, words("Recovering rational points", y=3.19, scale=1.4)
            ),
        )
        self.play(Write(words(r"$r$ orthogonal directions", 3.57, 1.57, 1.08, A_PINK)))
        self.play(ShowCreation(Arrow(pt(3.57, 1.04), pt(3.57, 0.35), buff=0, color=WHITE)))
        self.play(Write(words(r"$r$ independent points", 3.57, -0.2, 1.08, A_AQUA)))
        self.play(Write(eq(r"r\le m", 3.57, -1.44, 1.45, A_YELLOW)))
        result = eq(
            r"\operatorname{rank} E(\mathbb Q)=\operatorname{ord}_{s=1} L(E,s)",
            y=-3.15,
            scale=1.22,
            color=A_YELLOW,
        )
        self.play(Write(result), run_time=1.7)
        self.wait(1.5)


class AreasRevisited(Scene):
    def construct(self):
        self.play(
            Write(eq(r"L(E_1,1)\ne 0", -3.55, 3, 1.17, A_PINK)),
            Write(eq(r"L(E_6,1)=0", 3.55, 3, 1.17, A_AQUA)),
        )
        for x, label, color in [(-3.55, "0", A_PINK), (3.55, "1", A_AQUA)]:
            self.play(
                ShowCreation(Arrow(pt(x, 2.55), pt(x, 1.8), buff=0, color=color)),
                Write(eq("m=" + label, x, 1.32, 1.04, color)),
            )
        rejected = triangle(-5.15, -1.52, 1.6, 3.2, A_PINK)
        good = triangle(1.95, -1.59, 2.4, 3.2, A_AQUA)
        self.play(FadeIn(rejected), FadeIn(lengths(rejected, ("1", "2", r"\sqrt{5}"), 0.78)))
        self.play(ShowCreation(Cross(rejected, stroke_color=A_RED)))
        self.play(ShowCreation(good), Write(lengths(good, ("3", "4", "5"), 0.78)))
        self.play(
            Write(words("Area 1", -3.55, -2.68, 0.85, A_PINK)),
            Write(words("Area 6", 3.55, -2.68, 0.85, A_AQUA)),
        )
        self.play(
            Write(words("No rational triangles", -3.55, -3.28, 0.88)),
            Write(words("Infinitely many", 3.55, -3.28, 0.88)),
        )
        self.wait(2)


SCENES_IN_ORDER = [
    RightArea,
    SixAgain,
    PartOne,
    ChangeOfVariables,
    MakeACubic,
    TriangleToPoint,
    Tangent,
    BackToSix,
    Directions,
    FiniteOrInfinite,
    PartTwo,
    FiveByFive,
    SameCounts,
    PrimeRace,
    OneEulerFactor,
    OrderOfZero,
    AtTheCenter,
    RankEquality,
    PartThree,
    SharedValues,
    OneCondition,
    SlidingIntervals,
    TwoBounds,
    TheAverage,
    HiddenPoint,
    AreasRevisited,
]
