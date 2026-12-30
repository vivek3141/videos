"""The Birch and Swinnerton-Dyer conjecture. Render with ManimGL 1.6.1.

Run from this directory, e.g.:
    manimgl bsd.py ThisIsAnEllipticCurve -w --hd
    manimgl bsd.py -aw -r 1920x1080 --frame_rate 30
    manimgl bsd.py -asw -r 3840x2160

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


def real_example(b, loc):
    """A smooth parametrization right up to the vertical tangents."""
    left, middle, right = sorted(np.roots([1, 0, -3, b]).real)
    mid = (left + middle) / 2
    radius = (middle - left) / 2

    def oval(t):
        x = mid - radius * np.cos(t)
        return x, radius * np.sin(t) * np.sqrt(right - x)

    def tail(t):
        x = right + t**2
        return x, t * np.sqrt((x - left) * (x - middle))

    return VGroup(
        *[
            VMobject().set_points_as_corners([loc(*f(t)) for t in ts])
            for f, ts in [
                (oval, np.linspace(0, TAU, 321)),
                (tail, np.linspace(-np.sqrt(2.42 - right), np.sqrt(2.42 - right), 161)),
            ]
        ]
    ).set_stroke(A_AQUA, 4.4), oval


class ThisIsAnEllipticCurve(Scene):
    """A fixed addend acts on the whole oval. One trip around gives one trip around."""

    def construct(self):
        def loc(x, y):
            return pt(-2.23 + 1.78 * x, 1.1 * y)

        axes = VGroup(
            Line(loc(-2.53, 0), loc(2.68, 0)), Line(loc(0, -3.16), loc(0, 3.16))
        ).set_stroke("#666D79", 1.5)
        curve, oval = real_example(1, loc)
        self.add(axes)
        self.play(*[ShowCreation(part) for part in curve], run_time=1.85)
        equation = eq(r"y^2=x^3+ax+b", 4.6, 2.37, 1.02)
        self.play(Write(equation))
        example = eq(r"a=-3,\quad b=1", 4.6, 1.37, 0.91, A_AQUA)
        self.play(Write(example))
        self.wait(0.55)
        x0 = 1.7
        y0 = np.sqrt(x0**3 - 3 * x0 + 1)
        t0 = 0.52
        t = ValueTracker(t0)

        def current():
            u, v = oval(t.get_value())
            m = (y0 - v) / (x0 - u)
            x = m * m - x0 - u
            return loc(u, v), loc(x, y0 + m * (x - x0)), loc(x, -y0 - m * (x - x0)), m

        def chord():
            m = current()[-1]
            lo, hi = -2.45, 2.63
            if m > 0:
                lo = max(lo, x0 + (-3.06 - y0) / m)
            if m < 0:
                lo = max(lo, x0 + (3.06 - y0) / m)
            return Line(
                *(loc(x, y0 + m * (x - x0)) for x in (lo, hi)),
                stroke_width=2.5,
                color=A_YELLOW,
            )

        p = Dot(loc(x0, y0), radius=0.097, color=A_YELLOW)
        q = Dot(current()[0], radius=0.099, color=A_PINK)
        hit = Dot(current()[1], radius=0.073, color=WHITE)
        s = Dot(current()[2], radius=0.11, color=A_GREEN)
        names = VGroup(
            eq("P", scale=0.96, color=A_YELLOW).next_to(p, UL, buff=0.13),
            eq("Q", scale=0.96, color=A_PINK).next_to(q, UL, buff=0.09),
        )
        self.play(GrowFromCenter(p), Write(names[0]), GrowFromCenter(q), Write(names[1]))
        line = chord()
        self.play(ShowCreation(line), run_time=1.26)
        self.add(p, q)
        self.play(GrowFromCenter(hit), Flash(hit, color=WHITE, flash_radius=0.29))
        reflection = DashedLine(
            hit.get_center(), s.get_center(), dash_length=0.083, stroke_width=2.3
        )
        self.play(ShowCreation(reflection), TransformFromCopy(hit, s), run_time=1.27)
        label = eq("P+Q", scale=0.93, color=A_GREEN).next_to(s, DR, buff=0.08)
        self.play(Write(label))
        self.wait(0.62)
        # The three colors in the equation are a key once the dots start moving.
        add = VGroup(
            eq("P", color=A_YELLOW),
            eq("+"),
            eq("Q", color=A_PINK),
            eq("="),
            eq("R", color=A_GREEN),
        )
        add.arrange(RIGHT, buff=0.15).scale(1.12).move_to(pt(4.6, -0.27))
        self.play(
            ReplacementTransform(names[0], add[0]),
            ReplacementTransform(names[1], add[2]),
            ReplacementTransform(label, add[4]),
            Write(add[1]),
            Write(add[3]),
        )

        def mirror():
            _, h, f, _ = current()
            if np.linalg.norm(h - f) < 0.005:
                f = f + 0.005 * UP
            return Line(h, f, color=WHITE, stroke_width=1.85).set_opacity(0.82)

        bar = mirror()
        self.play(ReplacementTransform(reflection, bar), run_time=0.38)
        bar.add_updater(lambda b: b.become(mirror()))
        line.add_updater(lambda l: l.become(chord()))
        for i, d in enumerate([q, hit, s]):
            d.add_updater(lambda dot, i=i: dot.move_to(current()[i]))
        self.add(p, q, hit, s)
        self.play(t.animate.set_value(t0 + TAU), run_time=7.3, rate_func=smooth)
        for d in [q, hit, s, line, bar]:
            d.clear_updaters()
        self.wait(1.5)


class WhichCurve(Scene):
    """Compare the two curves on the same scales used in FiniteOrInfinite."""

    def construct(self):
        axes, curves, titles, marks, labels = (VGroup() for _ in range(5))
        for n, x, color in [(1, -3.5, A_PINK), (6, 3.5, A_AQUA)]:

            def pos(u, v):
                return pt(x - 0.82 + 1.54 * u, 0.76 * v)

            axes.add(
                VGroup(
                    Line(pos(-1.36, 0), pos(2.53, 0)), Line(pos(0, -2.7), pos(0, 2.7))
                ).set_stroke(A_GREY, 1.4)
            )
            equation = r"E_1:\ y^2=x^3-x" if n == 1 else r"E_6:\ y^2=x^3-36x"
            titles.add(eq(equation, x, 3, 1.04, color))
            for xs in [
                np.cos(np.linspace(0, PI, 126)) / 2 - 0.5,
                1 + 1.23 * np.linspace(0, 1, 121) ** 2,
            ]:
                for sign in [-1, 1]:
                    curves.add(
                        VMobject()
                        .set_points_as_corners(
                            [pos(u, sign * np.sqrt(max(0, u**3 - u))) for u in xs]
                        )
                        .set_stroke(color, 3.5)
                    )
            for t, offset in [(-1, 0.32 * LEFT), (0, 0.22 * RIGHT), (1, 0.22 * LEFT)]:
                marks.add(Dot(pos(t, 0), radius=0.085, color=A_YELLOW))
                labels.add(
                    eq(str(t * n), scale=0.68, color=A_YELLOW)
                    .next_to(pos(t, 0), DOWN, buff=0.21)
                    .shift(offset)
                )
        self.play(FadeIn(axes), Write(titles), run_time=1.4)
        self.play(*[ShowCreation(c) for c in curves], run_time=1.6)
        self.play(*[GrowFromCenter(d) for d in marks], run_time=0.6)
        self.play(FadeIn(labels, 0.1 * UP), run_time=0.5)
        self.wait(0.5)
        question = words("Which curve has infinitely many rational points?", y=-3.12, scale=1.12)
        self.play(FadeOut(labels), Write(question), run_time=1.4)
        self.wait(1.6)


class AComputerAtBothEnds(Scene):
    """The eight dots in this preview return in FiveByFive and FixedPoints."""

    def construct(self):
        year = words(r"1960s", y=3.12, scale=1.33, color=A_YELLOW)
        grid, loc = residue_grid(5, pt(-3.62, -0.06), 4.22)
        dots = finite_points(6, 5, loc, A_AQUA, 0.133)
        infinity = Dot(pt(-0.86, 2.05), radius=0.112, color=A_YELLOW)
        extra = eq(r"\mathcal O", -0.86, 2.48, 0.82, A_YELLOW)
        self.play(Write(year), FadeIn(grid))
        self.play(LaggedStartMap(GrowFromCenter, dots, lag_ratio=0.19), run_time=1.15)
        self.play(GrowFromCenter(infinity), Write(extra), run_time=0.57)
        row = VGroup()
        for i, p in enumerate([5, 7, 11, 13]):
            x = 1.25 + 1.46 * i
            row.add(
                VGroup(
                    eq(str(p), x, 0.88, 0.99), eq(str(count(6, p)), x, -0.59, 1.11, A_AQUA)
                )
            )
        border = Line(pt(0.55, 0.13), pt(6.27, 0.13), stroke_width=2, color=A_GREY)
        self.play(
            Write(row[0][0]),
            ShowCreation(border),
            TransformFromCopy(VGroup(dots, infinity), row[0][1]),
        )
        self.play(LaggedStartMap(FadeIn, row[1:], lag_ratio=0.45), run_time=1.25)
        self.wait(0.48)
        title = words("Birch and Swinnerton-Dyer conjecture", y=-3.04, scale=1.2)
        self.play(Write(title), run_time=1.46)
        self.wait(0.72)
        rest = Group(*[m for m in self.mobjects if m is not year and m is not title])
        self.play(
            FadeOut(rest),
            title.animate.shift(4.22 * UP),
            Transform(year, words("2000", y=3.12, scale=1.33, color=A_YELLOW)),
        )
        prize = eq(r"\$1{,}000{,}000", y=-0.22, scale=2.24, color=A_GREEN)
        clay = words("Clay Mathematics Institute", y=-1.79, scale=1.03)
        self.play(Write(prize), Write(clay), run_time=1.25)
        self.wait(1)
        # Match the paper's actual title. Reveal the byline last.
        heading = VGroup(
            words("On the Birch and Swinnerton-Dyer Conjecture", scale=1.08),
            words(r"for elliptic curves over $\mathbb Q$", scale=1.08),
        )
        heading.arrange(DOWN, buff=0.21).move_to(pt(0, 1.19))
        self.play(
            FadeOut(title),
            FadeIn(heading),
            FadeOut(prize),
            FadeOut(clay),
            Transform(year, words("19 December 2026", y=3.12, scale=1.23, color=A_YELLOW)),
        )
        self.wait(0.72)
        line = eq(
            r"\operatorname{rank} E(\mathbb Q)=\operatorname{ord}_{s=1} L(E,s)",
            y=-2.12,
            scale=1.17,
        )
        self.play(Write(line))
        self.wait(0.5)
        author = words("OpenAI", y=-0.42, scale=1.4, color=A_AQUA)
        self.play(Write(author))
        self.play(ShowCreation(Underline(author, color=A_AQUA)))
        self.wait(2.15)


class NoDoubleRoots(Scene):
    """The discriminant test, followed by the point at infinity and inverses."""

    def construct(self):
        def loc(x, y):
            return pt(-2.23 + 1.78 * x, 1.1 * y)

        axes = VGroup(
            Line(loc(-2.53, 0), loc(2.68, 0)), Line(loc(0, -3.16), loc(0, 3.16))
        ).set_stroke("#666D79", 1.5)
        curve, _ = real_example(1, loc)
        self.add(axes, curve)
        formula = eq("y^2=x^3-3x+b", 4.6, 2.37, 1.03)
        self.play(Write(formula))
        b = ValueTracker(1.0)
        number = (
            DecimalNumber(1.0, num_decimal_places=2, color=A_YELLOW)
            .scale(0.95)
            .move_to(pt(4.97, 1.32))
        )
        btag = eq("b=", 3.94, 1.32, 1, A_YELLOW)

        def roots():
            xs = sorted(np.roots([1, 0, -3, b.get_value()]).real)
            return VGroup(*(Dot(loc(x, 0), color=A_YELLOW, radius=0.09) for x in xs))

        dots = roots()
        self.play(Write(btag), FadeIn(number), FadeIn(dots))
        number.add_updater(lambda m: m.set_value(b.get_value()))
        curve.add_updater(lambda m: m.become(real_example(b.get_value(), loc)[0]))
        dots.add_updater(lambda m: m.become(roots()))
        self.play(b.animate.set_value(2.0), run_time=2.6)
        ring = Circle(radius=0.29, color=A_RED).move_to(loc(1, 0))
        bad = eq(r"(x-1)^2(x+2)", 4.6, 0.08, 1.02, A_RED)
        self.play(ShowCreation(ring), Write(bad))
        self.wait(0.8)
        disc = eq(r"4a^3+27b^2\ne 0", 4.6, -1.33, 0.98, A_GREEN)
        self.play(FadeOut(ring), FadeOut(bad), b.animate.set_value(1.0), run_time=1.9)
        for m in [curve, number, dots]:
            m.clear_updaters()
        self.play(Write(disc))
        self.wait(0.55)
        self.play(
            FadeOut(btag),
            FadeOut(number),
            FadeOut(disc),
            FadeOut(dots),
            ReplacementTransform(formula, eq("y^2=x^3-3x+1", 4.6, 2.37, 1.03)),
        )
        x = 1.91
        y = np.sqrt(x**3 - 3 * x + 1)
        p = Dot(loc(x, y), radius=0.1, color=A_PINK)
        q = Dot(loc(x, -y), radius=0.1, color=A_PINK)
        self.play(
            FadeIn(p), Write(eq("P", scale=0.94, color=A_PINK).next_to(p, UL, buff=0.11))
        )
        self.play(
            TransformFromCopy(p, q),
            Write(eq("-P", scale=0.94, color=A_PINK).next_to(q, DL, buff=0.1)),
        )
        through = Line(loc(x, -3.22), loc(x, 3.22), color=A_YELLOW, stroke_width=2.6)
        self.play(ShowCreation(through))
        self.add(p, q)
        self.play(Write(eq(r"P+(-P)=\mathcal O", 4.6, 0.62, 1.02, A_YELLOW)))
        self.play(Write(eq(r"P+\mathcal O=P", 4.6, -0.47, 1.02, A_YELLOW)))
        self.play(Write(eq(r"E(\mathbb Q)", 4.6, -2.02, 1.4, A_AQUA)))
        self.wait(1.65)


class PartScene(Scene):
    CONFIG = {"n": 1, "title": "Rational triangles", "title_color": A_RED}

    def construct(self):
        self.play(Write(words(f"Part {self.n}", y=2, scale=1.5)))
        self.play(Write(words(self.title, scale=1.5, color=self.title_color)))
        self.wait()


class PartOne(PartScene):
    CONFIG = {"n": 1, "title": "Rational triangles", "title_color": A_RED}


def hero():
    """3, 4, 5. Keep the orientation used in the semicircle construction."""
    return triangle(-1.5, -2.12, 4, 3, A_AQUA)


class AnotherTriangle(Scene):
    def construct(self):
        goal = words(r"Area $6$", y=3.08, scale=1.45, color=A_YELLOW)
        self.add(goal)
        first = hero()
        diagram = VGroup(first, lengths(first, ("4", "3", "5"), 1.1))
        self.play(ShowCreation(first), run_time=0.9)
        self.play(Write(diagram[1]), run_time=1.05)
        self.wait(1.3)
        # Keep this 'obvious' answer on screen for the rest of the challenge.
        self.play(diagram.animate.scale(0.82).move_to(pt(-3.56, 0.1)), run_time=0.9)
        strike = Cross(diagram, stroke_color=A_RED)
        self.play(ShowCreation(strike), run_time=0.58)
        self.wait(1)
        alt = triangle(1.23, -0.64, 1.75, 4.2, A_PINK)
        alt_sides = lengths(alt, ("5", "12", "13"), 0.93)
        self.play(ShowCreation(alt), Write(alt_sides), run_time=1.4)
        big = eq(r"30", 3.32, -2.16, 1.25, A_PINK)
        self.play(Write(big))
        self.wait(0.9)
        arrow = eq(r"\div 5", 3.35, -3.02, 0.85, A_YELLOW)
        self.play(Write(arrow))
        small = alt.copy().scale(1 / np.sqrt(5))
        new_labels = lengths(
            small, (r"\frac5{\sqrt5}", r"\frac{12}{\sqrt5}", r"\frac{13}{\sqrt5}"), 0.88
        )
        ghost = alt.copy().set_stroke(A_PINK, 2, opacity=0.32).set_fill(opacity=0)
        self.add(ghost)
        self.play(
            Transform(alt, small),
            Transform(alt_sides, new_labels),
            Transform(big, eq("6", 3.32, -2.16, 1.25, A_YELLOW)),
            run_time=1.7,
        )
        self.play(
            FadeOut(arrow),
            FadeOut(ghost),
            Write(words("Irrational sides", 3.32, -3.06, 0.87, A_RED)),
        )
        self.wait(1.6)


def thin_triangle():
    # The short side is 49 units to the long leg's 1200.
    return triangle(-5.44, -1.75, 0.49, 12, A_GREEN)


class SixAgain(Scene):
    def construct(self):
        # No declaration of equality until the viewer has tried the product.
        small = triangle(-5.44, 0.19, 2.8, 2.1, A_AQUA)
        given = lengths(small, ("4", "3", "5"), 0.92)
        self.add(small, given)
        self.play(Write(eq(r"\frac12\cdot3\cdot4=6", 2, 1.82, 1.23, A_AQUA)))
        self.wait(0.6)
        # The product of the two legs is constant even during the stretch.
        tri = small.copy()
        self.add(tri)
        self.play(tri.animate.shift(3.14 * DOWN), run_time=1.2)

        def stretch(m, t):
            h = 2.8 * (0.49 / 2.8) ** t
            m.become(triangle(-5.44, -2.95 + 1.2 * t, h, 5.88 / h, A_GREEN))

        self.play(UpdateFromAlphaFunc(tri, stretch), run_time=2.4)
        sides = lengths(tri, (r"\frac7{10}", r"\frac{120}7", r"\frac{1201}{70}"), 0.94)
        sides[2].shift(1.46 * LEFT + 0.25 * UP)
        self.play(Write(sides[:2]))
        self.wait()
        self.play(Write(sides[2]))
        self.wait(0.8)
        answer = eq(r"\frac12\cdot\frac7{10}\cdot\frac{120}7=6", 3.83, -0.38, 0.93, A_GREEN)
        self.play(Write(answer))
        self.play(ShowCreation(SurroundingRectangle(answer, color=A_YELLOW, buff=0.16)))
        self.wait(1.6)


class WhySix(Scene):
    """An identical shape at area 1 has lost its rational lengths."""

    def construct(self):
        first = triangle(-5.08, -1.88, 4, 3, A_AQUA)
        sides = lengths(first, ("4", "3", "5"))
        self.add(first, sides, words(r"Area $6$", -3.58, 3.07, 1.26, A_AQUA))
        second = triangle(1.94, -1.88, 4, 3, A_PINK)
        self.play(TransformFromCopy(first, second), run_time=1.5)
        self.play(Write(words(r"Area $1$", 3.44, 3.07, 1.26, A_PINK)))
        self.play(second.animate.scale(1 / np.sqrt(6)), run_time=1.55)
        labels = lengths(
            second, (r"\frac4{\sqrt6}", r"\frac3{\sqrt6}", r"\frac5{\sqrt6}"), 0.87
        )
        self.play(Write(labels))
        self.wait()
        other = triangle(1.44, -0.98, 2, 4, A_PINK)
        self.play(
            Transform(second, other), Transform(labels, lengths(other, ("1", "2", r"\sqrt5")))
        )
        self.play(ShowCreation(Cross(labels[-1], stroke_color=A_RED)))
        self.wait()
        self.play(Write(words("Infinitely many", -3.58, -3, 0.99, A_AQUA)))
        self.play(Write(words("None", 3.44, -3, 0.99, A_PINK)))
        self.wait(1.6)


def diameter_points(unit=0.46, origin=None):
    """Center, endpoints of the diameter, foot and top of the altitude.

    The 3-4-5 example enlarged by 3/2, with diameter 15.
    """
    o = pt(-2.79, -0.92) if origin is None else origin
    return (
        o,
        o - 7.5 * unit * RIGHT,
        o + 7.5 * unit * RIGHT,
        o + 4.5 * unit * RIGHT,
        o + unit * pt(4.5, 6),
    )


def diameter_parts(unit=0.46, origin=None):
    o, l, r, f, h = diameter_points(unit, origin)
    boundary = VGroup(
        Arc(start_angle=0, angle=PI, radius=7.5 * unit, arc_center=o), Line(l, r)
    ).set_stroke("#A1A6AF", 2.6)
    tri = VGroup(
        Polygon(o, f, h, color=A_AQUA, fill_opacity=0.2),
        VMobject()
        .set_points_as_corners([f + 0.19 * LEFT, f + 0.19 * UL, f + 0.19 * UP])
        .set_stroke(WHITE, 2),
        Dot(o, color=WHITE, radius=0.068),
    )
    labels = VGroup(
        eq(r"\frac{a^2}2", scale=0.85, color=A_AQUA).next_to((o + f) / 2, UP, buff=0.15),
        eq("n", scale=0.97, color=A_YELLOW).next_to((h + f) / 2, RIGHT, buff=0.17),
    )

    def span(start, end, letter, color):
        line = Line(start, end, color=color, stroke_width=5)
        return VGroup(
            line,
            *(
                Line(q + 0.10 * DOWN, q + 0.10 * UP, color=color, stroke_width=3)
                for q in (start, end)
            ),
            eq(letter, scale=1.08, color=color).next_to(line, DOWN, buff=0.18),
        )

    x = span(l + 0.65 * DOWN, f + 0.65 * DOWN, "x", A_GREEN)
    z = span(f + 0.65 * DOWN, r + 0.65 * DOWN, "z", A_PINK)
    return boundary, tri, labels, x, z


class MakeTheHeight(Scene):
    """Scaling turns area into a length and the base into half a square."""

    def construct(self):
        o, l, r, f, h = diameter_points()
        arc, tri, labels, x, z = diameter_parts()
        original = tri.copy().scale(2 / 3, about_point=o)
        a = eq("a", scale=1.06, color=A_AQUA).next_to(o + 0.69 * RIGHT, DOWN)
        b = eq("b", scale=1.06, color=A_YELLOW).next_to(o + pt(1.38, 0.92), RIGHT)
        c = eq("c", scale=1.06).next_to(o + pt(0.69, 0.92), UL, buff=0.10)
        self.add(original)
        self.play(Write(VGroup(a, b, c)))
        area = eq(r"n=\frac{ab}{2}", 3.65, 2.32, 1.3)
        self.play(Write(area))
        self.wait(1)
        factor = eq(r"\times\,\frac{a}2", -3.65, 1.47, 1.22, A_YELLOW)
        self.play(Write(factor))
        self.play(
            FadeOut(c),
            TransformFromCopy(original, tri),
            FadeOut(original),
            Transform(
                a, eq(r"\frac{a^2}2", scale=0.87, color=A_AQUA).next_to((o + f) / 2, DOWN)
            ),
            Transform(b, labels[1]),
            run_time=2,
        )
        self.play(Write(eq(r"b\cdot\frac a2=n", 3.65, 0.66, 1.17, A_YELLOW)))
        self.play(Write(eq(r"a\cdot\frac a2=\frac{a^2}{2}", 3.65, -0.95, 1.17, A_AQUA)))
        self.wait()
        self.play(FadeOut(factor), Transform(a, labels[0]))
        radius = Line(o, h, color=A_YELLOW)
        self.play(ShowCreation(radius))
        self.play(Rotate(radius, -np.arctan2(4, 3), about_point=o), run_time=1)
        self.play(
            Rotate(radius, PI, about_point=o, rate_func=linear),
            ShowCreation(arc[0], rate_func=linear),
            run_time=2.3,
        )
        self.play(FadeOut(radius), ShowCreation(arc[1]))
        self.play(FadeIn(x), FadeIn(z))
        self.wait(1.8)


class TwoLengths(Scene):
    def construct(self):
        o, l, r, f, h = diameter_points()
        arc, tri, labels, x, z = diameter_parts()
        self.add(arc, tri, labels, x, z)
        # Remove a length z from x, then split the remainder about the center.
        cut = 2 * o - f
        copy = Line(f, r, color=A_PINK, stroke_width=7).shift(0.65 * DOWN)
        self.play(copy.animate.shift(12 * 0.46 * LEFT), run_time=1.75)
        self.play(
            ShowCreation(DashedLine(o, o + 0.94 * DOWN, dash_length=0.07)),
            ShowCreation(DashedLine(cut, cut + 0.94 * DOWN, dash_length=0.07)),
        )
        self.play(FadeOut(arc[0]), run_time=0.65)
        half = Line(o, f, color=A_AQUA, stroke_width=6)
        mirror = Line(cut, o, color=A_AQUA, stroke_width=6)
        self.play(
            ShowCreation(half),
            TransformFromCopy(half, mirror, path_arc=PI),
            TransformFromCopy(labels[0], labels[0].copy().shift(2.07 * LEFT)),
            run_time=1.45,
        )
        diff = eq(r"x-z=a^2", 3.63, 1.69, 1.25, A_AQUA)
        self.play(Write(diff))
        self.wait()
        # Strike out the same length on both sides to expose the square.
        self.play(Write(eq("12-3=9", 3.63, 0.46, 1.03)))
        self.wait(1.3)
        self.play(*[FadeOut(m) for m in list(self.mobjects) if m is not diff], run_time=0.85)
        self.add(diff)
        arc, tri, labels, x, z = diameter_parts()
        self.play(FadeIn(arc), FadeIn(x), FadeIn(z), ShowCreation(Line(f, h, color=A_YELLOW)))
        left = Polygon(l, f, h, color=A_GREEN, fill_opacity=0.23, stroke_width=3)
        right = Polygon(h, f, r, color=A_PINK, fill_opacity=0.32, stroke_width=3)
        self.play(ShowCreation(left), ShowCreation(right), Write(labels[1]))
        u = (l - h) / np.linalg.norm(l - h) * 0.25
        v = (r - h) / np.linalg.norm(r - h) * 0.25
        corner = (
            VMobject().set_points_as_corners([h + u, h + u + v, h + v]).set_stroke(WHITE, 2)
        )
        self.play(ShowCreation(corner))
        # Rotate pink around the common right-angle vertex, then scale to fit.
        mini = right.copy().set_stroke(A_PINK, 5)
        self.play(Rotate(mini, PI / 2, about_point=f), run_time=1.45)
        self.wait(0.55)
        self.play(mini.animate.scale(2, about_point=f), run_time=1.4)
        self.play(FadeOut(mini))
        ratio = eq(r"\frac{x}{n}=\frac{n}{z}", 3.63, 0.04, 1.23, A_YELLOW)
        self.play(Write(ratio))
        self.play(Write(eq(r"xz=n^2", 3.63, -1.54, 1.25, A_YELLOW)))
        self.wait(1.8)


class MakeACubic(Scene):
    def construct(self):
        arc, tri, labels, x, z = diameter_parts()
        self.add(arc, tri, labels, x, z)
        diff = eq("x-z=a^2", 3.63, 1.69, 1.25, A_AQUA)
        product = eq("xz=n^2", 3.63, -1.54, 1.25, A_YELLOW)
        self.add(diff, product)
        solved = eq(r"z=\frac{n^2}x", 3.63, -0.22, 1.18, A_YELLOW)
        self.play(ReplacementTransform(product, solved))
        sub = eq(r"x-\frac{n^2}x=a^2", 3.63, 1.43, 1.18)
        self.play(FadeOut(solved), ReplacementTransform(diff, sub))
        times = eq(r"\times\,x^2", 3.63, -0.01, 0.96, A_PINK)
        self.play(Write(times))
        factor = eq(r"x^3-n^2x=(ax)^2", 3.63, -1.52, 1.06, A_AQUA)
        self.play(TransformFromCopy(sub, factor))
        self.play(Write(eq(r"y=ax", 3.63, -2.74, 1.08, A_YELLOW)))
        self.wait(1.2)
        contents = list(self.mobjects)
        self.play(*[FadeOut(m) for m in contents])
        formula = eq(r"y^2=x^3-n^2x", 0, 2.87, 1.39, A_AQUA)
        self.play(Write(formula))
        # Read numbers back off the drawing; coordinates come from lengths.
        o = pt(-2.9, -0.77)
        _, l, r, f, h = diameter_points(0.42, o)
        arc, tri, labels, x, z = diameter_parts(0.42, o)
        for tag, val in zip((labels[0], labels[1], x[-1], z[-1]), ("4.5", "6", "12", "3")):
            tag.become(eq(val, scale=0.9, color=tag.get_color()).move_to(tag))
        self.play(ShowCreation(arc), FadeIn(tri), Write(labels))
        self.play(FadeIn(x), FadeIn(z))
        self.play(Write(eq(r"x=7.5+4.5=12", 3.2, 1.1, 1.05, A_GREEN)))
        self.play(Write(eq(r"y=3\cdot12=36", 3.2, -0.17, 1.05, A_YELLOW)))
        self.play(Write(eq(r"36^2=12^3-36\cdot12", 3.2, -1.61, 1.05)))
        self.wait(1.8)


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


class Tangent(Scene):
    """The green dot tracks the third root, even as two roots coincide."""

    def construct(self):
        axes, curves, loc = cubic()
        P = Dot(loc(12, 36), color=A_YELLOW, radius=0.095)
        self.play(Write(eq(r"E_6:\ y^2=x^3-36x", -4.25, 3.05, 1.05, A_AQUA)))
        self.play(ShowCreation(axes), ShowCreation(curves), run_time=1.9)
        coord = eq(r"P=(12,36)", 2.75, 3.03, 1, A_YELLOW)
        self.play(GrowFromCenter(P), Write(coord))
        self.wait()
        u = ValueTracker(9.0)

        def height(x):
            return np.sqrt(x**3 - 36 * x)

        def slope():
            # Rationalize to avoid cancellation as u approaches 12.
            x = u.get_value()
            return (x**2 + 12 * x + 108) / (height(x) + 36)

        def join():
            m = slope()
            return Line(
                loc(1.5, 36 - 10.5 * m),
                loc(14.6, 36 + 2.6 * m),
                color=A_YELLOW,
                stroke_width=2.5,
            )

        def third():
            m = slope()
            x = m * m - 12 - u.get_value()
            return loc(x, 36 + m * (x - 12))

        secant = join()
        moving = Dot(loc(9, height(9)), color=A_PINK, radius=0.106)
        hit = Dot(third(), color=A_GREEN, radius=0.108)
        self.play(FadeIn(moving), ShowCreation(secant))
        self.add(P, moving)
        self.play(GrowFromCenter(hit), Flash(hit, color=A_GREEN, flash_radius=0.29))
        self.wait(1)

        # A second view on the left separates the three x coordinates.
        def marker(value):
            return pt(-6.3 + 0.50 * (value - 5), -1.63)

        baseline = Line(marker(5), marker(12.8), color=A_GREY, stroke_width=2)
        pinned = Dot(marker(12), color=A_YELLOW, radius=0.092)
        moving_x = Dot(marker(9), color=A_PINK, radius=0.095)

        def reading():
            return marker(slope() ** 2 - 12 - u.get_value())

        last_x = Dot(reading(), color=A_GREEN, radius=0.097)
        num = eq("12", *marker(12)[:2], 0.77, A_YELLOW).shift(0.38 * DOWN)
        caption = eq(r"x", *marker(5)[:2], 0.82).shift(0.29 * LEFT)
        self.play(
            ShowCreation(baseline),
            Write(num),
            Write(caption),
            TransformFromCopy(P, pinned),
            TransformFromCopy(moving, moving_x),
            TransformFromCopy(hit, last_x),
            run_time=1.6,
        )
        moving_x.add_updater(lambda d: d.move_to(marker(u.get_value())))
        last_x.add_updater(lambda d: d.move_to(reading()))
        secant.add_updater(lambda l: l.become(join()))
        moving.add_updater(lambda d: d.move_to(loc(u.get_value(), height(u.get_value()))))
        hit.add_updater(lambda d: d.move_to(third()))
        self.play(u.animate.set_value(12.0), run_time=4.3)
        for m in [secant, moving, hit, moving_x, last_x]:
            m.clear_updaters()
        self.remove(moving)
        self.add(P, pinned)
        ring = Circle(radius=0.18, color=A_PINK).move_to(pinned).set_stroke(width=3)
        self.play(ShowCreation(ring))
        self.wait(0.55)
        self.play(Write(eq(r"y=\frac{11}{2}x-30", -4.25, 1.85, 1, A_YELLOW)))
        factor = eq(r"(x-12)^2\left(x-\frac{25}4\right)=0", -4.28, -3.13, 0.90)
        self.play(
            Write(factor),
            Write(
                eq(r"\frac{25}4", scale=0.75, color=A_GREEN).next_to(last_x, DOWN, buff=0.10)
            ),
        )
        self.play(
            ShowCreation(Circle(radius=0.3, color=A_GREEN).move_to(hit).set_stroke(width=2))
        )
        self.wait(1.15)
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


class SameCircle(Scene):
    """Move along xz = 36 and read the new short leg from the leftover gap."""

    def construct(self):
        o = pt(-2.65, -0.42)
        unit = 0.46
        x = ValueTracker(12.0)

        def lengths_xz():
            a = x.get_value()
            return a, 36 / a

        def geometry():
            a, b = lengths_xz()
            r = (a + b) * unit / 2
            f = o + (a - b) * unit / 2 * RIGHT
            h = f + 6 * unit * UP
            return VGroup(
                Arc(start_angle=0, angle=PI, radius=r, arc_center=o).set_stroke(A_GREY, 2.4),
                Line(o - r * RIGHT, o + r * RIGHT, stroke_width=2),
                Polygon(o, f, h, color=A_AQUA, stroke_width=3, fill_opacity=0.28),
                Line(f, h, color=A_YELLOW, stroke_width=4),
                eq("6", scale=0.95, color=A_YELLOW).next_to((f + h) / 2, RIGHT, buff=0.14),
                Dot(o, radius=0.055, color=WHITE),
                Line(
                    pt(-6.10, -1.22),
                    pt(-6.10 + a * unit, -1.22),
                    color=A_GREEN,
                    stroke_width=7,
                ),
                Line(
                    pt(-6.10, -1.81),
                    pt(-6.10 + b * unit, -1.81),
                    color=A_PINK,
                    stroke_width=7,
                ),
                Line(
                    pt(-6.10 + b * unit, -1.81),
                    pt(-6.10 + a * unit, -1.81),
                    color=A_AQUA,
                    stroke_width=7,
                ),
            )

        diagram = geometry()

        def caption(t, y, col):
            return eq(t, 3.68, y, 1.12, col)

        original = VGroup(
            caption("x=12", 1.63, A_GREEN),
            caption("z=3", 0.42, A_PINK),
            caption(r"x-z=9=3^2", -1.02, A_AQUA),
        )
        self.play(ShowCreation(diagram[:6]), Write(eq(r"xz=36", 3.68, 2.96, 1.17)))
        self.play(
            ShowCreation(diagram[6]),
            Write(original[0]),
            ShowCreation(diagram[7]),
            Write(original[1]),
        )
        self.play(ShowCreation(diagram[8]), Write(original[2]))
        self.wait(0.9)
        updated = VGroup(
            caption(r"x=\frac{25}4", 1.63, A_GREEN),
            caption(r"z=\frac{144}{25}", 0.42, A_PINK),
        )
        self.play(
            FadeOut(original[2]),
            ReplacementTransform(original[0], updated[0]),
            FadeOut(original[1]),
        )
        self.remove(*diagram)
        self.add(diagram)
        diagram.add_updater(lambda g: g.become(geometry()))
        self.play(x.animate.set_value(6.25), run_time=3.75)
        diagram.clear_updaters()
        self.play(Write(updated[1]))
        self.wait(0.7)
        diff = diagram[-1].copy()
        self.play(Flash(diff.get_center(), flash_radius=0.34, color=A_AQUA))
        enlarged = Line(pt(-4.16, -2.67), pt(-2.13, -2.67), color=A_AQUA, stroke_width=7)
        self.play(
            TransformFromCopy(diff, enlarged),
            *[
                ShowCreation(
                    DashedLine(p, q, color=A_GREY, stroke_width=1.5, dash_length=0.07)
                )
                for p, q in zip(diff.get_start_and_end(), enlarged.get_start_and_end())
            ],
        )
        self.play(Write(eq("0.49", -3.15, -3.12, 1, A_AQUA)))
        self.play(Write(caption("a^2=x-z=0.49", -1.05, A_AQUA)))
        self.play(Write(caption(r"a=\frac{7}{10}", -2.52, A_YELLOW)))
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
    """A generator makes a row. A second, independent generator copies the row."""

    def construct(self):
        def where(i, j=0):
            return pt((i - 1) * 1.08, (j - 0.5) * 1.08)

        def ring(i, j):
            return Circle(radius=0.175, stroke_width=3, color=A_YELLOW).move_to(where(i, j))

        dots = {i: Dot(where(i), radius=0.075, color=A_AQUA) for i in range(-4, 7)}
        dots[0].set_color(WHITE)
        whole = VGroup(*dots.values())
        axis = Line(where(-4.57), where(6.57), stroke_width=1.8, color=A_GREY)
        origin = eq(r"\mathcal O", scale=0.82).next_to(dots[0], DOWN)
        plus_p = eq("+P", scale=0.95, color=A_AQUA)
        marker = ring(0, 0)
        self.play(ShowCreation(axis), FadeIn(dots[0]), Write(origin))
        self.play(GrowFromCenter(marker), run_time=0.5)
        names = VGroup()
        for i, name in enumerate(["P", "2P", "3P"], 1):
            tag = eq(name, scale=0.85, color=A_AQUA).next_to(dots[i], DOWN)
            hop = ArcBetweenPoints(where(i - 1), where(i), angle=-PI / 2, color=A_AQUA)
            plus_p.next_to(hop, UP, buff=0.13)
            self.play(
                ShowCreation(hop), FadeIn(plus_p), MoveAlongPath(marker, hop), run_time=0.8
            )
            self.play(
                FadeOut(hop), FadeOut(plus_p), FadeIn(tag), FadeIn(dots[i]), run_time=0.43
            )
            names.add(tag)
        negative = eq("-P", scale=0.85, color=A_AQUA).next_to(dots[-1], DOWN)
        names.add(negative)
        self.play(
            FadeIn(negative),
            FadeOut(marker),
            LaggedStartMap(
                GrowFromCenter,
                VGroup(*(dots[i] for i in [-1, 4, -2, 5, -3, 6, -4])),
                lag_ratio=0.13,
            ),
            run_time=1.5,
        )
        one = eq("kP", y=2.93, scale=1.37, color=A_AQUA)
        self.play(Write(one))
        self.wait(0.65)

        # On a curve with independent P,Q, no translated row meets an earlier one.
        q = eq("Q", scale=0.9, color=A_PINK).move_to(where(0, 1) + 0.34 * LEFT + 0.34 * UP)
        step = Arrow(where(0), where(0, 1), buff=0.11, color=A_PINK, stroke_width=4)
        self.play(FadeOut(names), FadeOut(axis), FadeOut(origin), GrowArrow(step), Write(q))
        rows = {j: whole.copy().shift(j * 1.08 * UP).set_color(A_PINK) for j in [1, 2, -1]}
        self.play(TransformFromCopy(whole, rows[1]), run_time=1.28)
        self.play(
            TransformFromCopy(rows[1], rows[2]),
            TransformFromCopy(whole, rows[-1]),
            FadeOut(q),
            FadeOut(step),
            run_time=1.28,
        )
        expression = VGroup(eq(r"kP", color=A_AQUA), eq("+"), eq(r"\ell Q", color=A_PINK))
        expression.arrange(RIGHT, buff=0.14).scale(1.3).move_to(one)
        self.play(
            ReplacementTransform(one, expression),
            whole.animate.set_color("#61737b"),
            *[row.animate.set_color("#61737b") for row in rows.values()],
        )
        self.play(FadeIn(origin), FadeIn(dots[0].set_color(WHITE)), run_time=0.5)

        def walk(moves):
            i, j = 0, 0
            cursor = Dot(where(i, j), radius=0.107, color=A_YELLOW)
            self.add(cursor)
            for u, v in moves:
                start, finish = where(i, j), where(i + u, j + v)
                arrow = Arrow(
                    start, finish, buff=0.11, stroke_width=4.2, color=A_AQUA if u else A_PINK
                )
                self.play(GrowArrow(arrow), cursor.animate.move_to(finish), run_time=0.49)
                i, j = i + u, j + v
            self.remove(cursor)

        p_steps = [(1, 0)] * 3
        q_steps = [(0, 1)] * 2
        walk(p_steps + q_steps)
        goal = Dot(where(3, 2), radius=0.105, color=A_YELLOW)
        left = VGroup(eq("3P", color=A_AQUA), eq("+"), eq("2Q", color=A_PINK))
        left.arrange(RIGHT, buff=0.13).scale(1.1).move_to(pt(-1.87, -2.95))
        self.play(Write(left), GrowFromCenter(goal), run_time=0.84)
        self.wait(0.45)
        walk(q_steps + p_steps)
        right = VGroup(eq("2Q", color=A_PINK), eq("+"), eq("3P", color=A_AQUA))
        right.arrange(RIGHT, buff=0.13).scale(1.1).move_to(pt(1.87, -2.95))
        self.play(
            ShowCreation(ring(3, 2)), Write(right), Write(eq("=", y=-2.95, color=A_YELLOW))
        )
        self.wait(2)


class MordellWeil(Scene):
    """A schematic rank-one example with four torsion points per column."""

    def construct(self):
        title = words("The Mordell-Weil theorem", y=3.13, scale=1.29)
        self.play(Write(title))

        def slot(i, j):
            return pt(i * 1.08, 0.04 - 0.57 * j)

        cols = [A_YELLOW, A_PINK, A_AQUA, A_GREEN]
        slots = {
            i: VGroup(
                *(Dot(slot(i, j), color=col, radius=0.086) for j, col in enumerate(cols))
            )
            for i in range(-4, 5)
        }
        legend = VGroup(
            *(
                eq(tag, scale=0.78, color=cols[j]).next_to(slot(0, j), RIGHT, buff=0.22)
                for j, tag in enumerate([r"\mathcal O", "T_1", "T_2", "T_3"])
            )
        )
        self.play(FadeIn(slots[0]), Write(legend))
        torsion = eq(r"2T_i=\mathcal O", 3.4, -0.88, 1.12, A_YELLOW)
        self.play(Write(torsion))
        self.wait(0.72)
        formula = VGroup(
            eq(r"E(\mathbb Q)"),
            eq(r"\simeq"),
            eq(r"E(\mathbb Q)_{\rm tors}", color=A_PINK),
            eq(r"\oplus"),
            eq(r"\mathbb Z^m", color=A_AQUA),
        )
        formula.arrange(RIGHT, buff=0.26).scale(1.2).move_to(pt(0, 1.75))
        self.play(FadeOut(torsion), FadeOut(legend), Write(formula[:3]))
        heads = VGroup(
            *(
                eq(l, scale=0.75, color=A_GREY).next_to(slot(i, 0), UP, buff=0.18)
                for i, l in enumerate(
                    ["-4P", "-3P", "-2P", "-P", r"\mathcal O", "P", "2P", "3P", "4P"], -4
                )
            )
        )
        self.play(TransformFromCopy(slots[0], slots[1]), Write(heads[4:6]))
        self.play(
            LaggedStart(
                *[TransformFromCopy(slots[0], slots[i]) for i in [-1, 2, -2, 3, -3, 4, -4]],
                lag_ratio=0.15,
            ),
            FadeIn(heads[:4]),
            FadeIn(heads[6:]),
            run_time=2.2,
        )
        dimension = eq("m=1", 5.75, -0.89, 1.04, A_AQUA)
        self.play(Write(formula[3:]), Write(dimension))
        cursor = Circle(radius=0.17, color=A_YELLOW, stroke_width=3).move_to(slot(0, 0))
        self.play(ShowCreation(cursor))
        self.play(cursor.animate.move_to(slot(3, 0)), run_time=1.25)
        example = eq("3P+T_2", 0, -2.86, 1.13, A_AQUA)
        self.play(cursor.animate.move_to(slot(3, 2)), Write(example))
        self.wait()
        self.play(FadeOut(cursor), FadeOut(example), FadeOut(dimension), run_time=0.7)
        self.play(
            *[d.animate.move_to(slot(i, 0)) for i, group in slots.items() for d in group],
            run_time=1.85,
        )
        self.play(
            Write(
                eq(r"E(\mathbb Q)/E(\mathbb Q)_{\rm tors}\simeq\mathbb Z^m", 0, -1.74, 1.17)
            )
        )
        self.wait(1.45)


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


class FoldingPoints(Scene):
    """Reduction modulo 5 wraps the multiples of P onto four of E_6's eight points."""

    def construct(self):
        def line_pos(k):
            return pt(0.97 * (k - 2), 2.08)

        def clock_pos(k):
            return pt(0, -1.05) + 1.55 * pt(np.sin(k * PI / 2), np.cos(k * PI / 2))

        labels = [
            r"-4P",
            r"-3P",
            r"-2P",
            r"-P",
            r"\mathcal O",
            "P",
            "2P",
            "3P",
            "4P",
            "5P",
            "6P",
            "7P",
            "8P",
        ]
        line = Line(line_pos(-4.67), line_pos(8.67), stroke_width=1.75, color=A_GREY)
        source = VGroup(*(Dot(line_pos(k), radius=0.08, color=A_AQUA) for k in range(-4, 9)))
        names = VGroup(
            *(eq(s, scale=0.69).next_to(dot, UP, buff=0.19) for s, dot in zip(labels, source))
        )
        head = eq(r"P=(12,36)\quad\longrightarrow\quad(2,1)\pmod{5}", y=3.34, color=A_AQUA)
        self.play(Write(head), ShowCreation(line))
        self.play(
            LaggedStartMap(FadeIn, source, lag_ratio=0.06), FadeIn(names), run_time=1.35
        )
        colors = [A_YELLOW, A_AQUA, A_ORANGE, A_PINK]
        nodes = VGroup(
            *(Dot(clock_pos(i), radius=0.11, color=c) for i, c in enumerate(colors))
        )
        tags = VGroup(
            *(
                eq(s, scale=0.92, color=c).next_to(nodes[i], d, buff=0.19)
                for i, (s, c, d) in enumerate(
                    zip(
                        [r"\mathcal O", "(2,1)", "(0,0)", "(2,4)"],
                        colors,
                        [UP, RIGHT, DOWN, LEFT],
                    )
                )
            )
        )
        marker = Circle(radius=0.18, stroke_width=3, color=A_YELLOW).move_to(line_pos(0))
        walker = marker.copy().move_to(clock_pos(0))
        self.play(
            ShowCreation(marker), TransformFromCopy(source[4], nodes[0]), Write(tags[0])
        )
        self.play(GrowFromCenter(walker), run_time=0.5)

        # One step upstairs translates to a quarter turn downstairs.
        for i in range(1, 5):
            arc = ArcBetweenPoints(
                clock_pos(i - 1), clock_pos(i), angle=-PI / 2, stroke_width=2.4
            )
            self.play(
                marker.animate.move_to(line_pos(i)),
                ShowCreation(arc),
                MoveAlongPath(walker, arc),
                run_time=1.15,
            )
            if i < 4:
                self.play(
                    FadeIn(nodes[i]),
                    Write(tags[i]),
                    source[4 + i].animate.set_color(colors[i]),
                    run_time=0.75,
                )
            else:
                self.play(
                    Flash(clock_pos(0), color=A_YELLOW, flash_radius=0.32),
                    source[4].animate.set_color(A_YELLOW),
                    source[8].animate.set_color(A_YELLOW),
                )
        self.wait(0.53)
        self.play(FadeOut(marker), FadeOut(walker))
        self.play(
            *[s.animate.set_color(colors[i % 4]) for i, s in enumerate(source)], run_time=1.0
        )
        self.wait(0.53)

        # Keep the number line intact while copies of different rational points coincide.
        def collide(ks):
            r = ks[0] % 4
            rings = VGroup(
                *(
                    Circle(radius=0.17, color=colors[r], stroke_width=3).move_to(line_pos(k))
                    for k in ks
                )
            )
            self.play(ShowCreation(rings), run_time=0.7)
            ghosts = [Dot(line_pos(k), radius=0.105, color=colors[r]) for k in ks]
            self.play(
                *[ghost.animate.move_to(clock_pos(r)) for ghost in ghosts], run_time=1.72
            )
            self.remove(*ghosts)
            self.play(Flash(clock_pos(r), color=colors[r], flash_radius=0.3), run_time=0.76)
            return rings

        pink = collide([-1, 3, 7])
        self.wait(0.5)
        self.play(FadeOut(pink), run_time=0.45)
        collide([-4, 0, 4, 8])
        self.play(Write(eq(r"4kP\longrightarrow\mathcal O", 4.48, -1.97, 1.04, A_YELLOW)))
        self.wait(1.8)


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


class WilesNotation(Scene):
    """Translate between the affine count in the Clay statement and our projective one."""

    def construct(self):
        title = words("Counting the point at infinity", y=3.18, scale=1.24)
        self.add(title)
        grid, place = residue_grid(5, pt(-3.85, -0.04), 4.17)
        points = finite_points(6, 5, place, A_AQUA, 0.133)
        self.play(FadeIn(grid), FadeIn(points))
        affine = eq(r"N_5=7", 2.61, 1.92, 1.22, A_AQUA)
        self.play(Write(affine))
        extra = eq(r"\mathcal O", -0.98, 1.99, 0.88, A_YELLOW)
        dot = Dot(pt(-0.98, 1.53), color=A_YELLOW, radius=0.114)
        total = eq(r"\#E(\mathbb F_5)=7+1", 2.63, 0.68, 1.08, A_YELLOW)
        self.play(Write(extra), GrowFromCenter(dot), Write(total))
        ap = eq(r"a_5=5-7=5+1-8", 2.63, -0.72, 1.01)
        self.play(Write(ap))
        self.play(Write(eq(r"a_5=-2", 2.63, -1.96, 1.19, A_GREEN)))
        self.wait(0.72)
        same = eq(r"a_p=p-N_p=p+1-\#E(\mathbb F_p)", 0, 2.43, 1.23, A_AQUA)
        self.play(
            *[FadeOut(m) for m in list(self.mobjects) if m is not ap],
            ReplacementTransform(ap, same),
        )
        primes = VGroup(
            *(eq(str(p), scale=0.99) for p in [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31])
        )
        for i, p in enumerate(primes):
            p.move_to(pt((i - 5) * 1.08, 0.9))
        self.play(Write(primes))
        bad = VGroup(*(Cross(p, stroke_color=A_RED, stroke_width=4) for p in primes[:2]))
        self.play(ShowCreation(bad))
        product = eq(
            r"L(C,s)=\prod_{p\nmid 2\Delta}\left(1-a_p p^{-s}+p^{1-2s}\right)^{-1}",
            0,
            -0.98,
            1.2,
        )
        self.play(Write(product), run_time=2)
        self.play(Write(eq(r"\mathrm{Re}(s)>\frac32", 0, -2.84, 1.05, A_YELLOW)))
        self.wait(1.7)


class OneEulerFactor(Scene):
    """The experiment gives the reciprocal of each good factor at the center."""

    def construct(self):
        def row(*items):
            return VGroup(*items).arrange(RIGHT, buff=0.16)

        def fraction(numerator, denominator):
            width = max(numerator.get_width(), denominator.get_width()) + 0.21
            bar = Line(LEFT * width / 2, RIGHT * width / 2, stroke_width=2)
            return VGroup(
                numerator.next_to(bar, UP, buff=0.10),
                bar,
                denominator.next_to(bar, DOWN, buff=0.10),
            )

        product = eq(r"L(E,s)=\prod_p L_p(E,s)", -2.26, 3, 1.19)
        region = eq(r"\Re(s)>\frac32", 3.46, 3, 1.09, A_AQUA)
        self.play(Write(product), Write(region), run_time=1.85)
        ap = eq(r"a_p=p+1-\#E(\mathbb F_p)", y=1.42, color=A_YELLOW)
        self.play(Write(ap))
        lhs = eq(r"\frac{1}{L_p(E,s)}=", -3.48, -0.18, 1.08)
        rhs = eq(r"1-\frac{a_p}{p^s}+\frac{p}{p^{2s}}", 0.42, -0.18, 1.08)
        good = words("Good prime", 4.6, -0.18, 0.85, A_AQUA)
        self.play(Write(lhs), Write(rhs), FadeIn(good), run_time=1.82)
        self.wait(0.6)

        data = eq(r"\#E_6(\mathbb F_{13})=20", -3.4, 1.44, 1, A_AQUA)
        concrete = eq(r"a_{13}=13+1-20=-6", 2.26, 1.44, 1, A_YELLOW)
        self.play(Write(data), ap.animate.move_to(concrete), run_time=1.17)
        self.play(ReplacementTransform(ap, concrete))
        s1 = eq(r"s=1", 4.76, -0.18, 1.16, A_PINK)
        self.play(ReplacementTransform(good, s1))
        name = eq(r"L_{13}(E_6,1)", color=A_AQUA)
        unit = eq("1")
        recip = fraction(unit, name).move_to(pt(-4.45, -0.18))
        equals = eq("=", -2.61, -0.18)
        six = fraction(eq("6", color=A_YELLOW), eq("13"))
        den = row(eq("13"), eq(r"\cdot"), eq("13"))
        last = fraction(eq("13"), den)
        calc = row(eq("1"), eq("+"), six, eq("+"), last).move_to(pt(0.64, -0.18))
        self.play(
            FadeOut(lhs),
            FadeOut(rhs),
            FadeIn(recip),
            FadeIn(equals),
            FadeIn(calc),
            run_time=1.32,
        )
        self.wait(0.6)

        def slash(number):
            return Line(
                number.get_corner(DL) - 0.04 * UR,
                number.get_corner(UR) + 0.04 * UR,
                stroke_width=3.1,
                color=A_RED,
            )

        cancellations = VGroup(slash(last[0]), slash(den[0]))
        self.play(ShowCreation(cancellations))
        self.wait(0.5)
        single = fraction(eq("1"), eq("13"))
        simpler = row(eq("1"), eq("+"), six.copy(), eq("+"), single).move_to(calc)
        self.play(FadeOut(cancellations), FadeOut(calc), FadeIn(simpler), run_time=0.75)
        self.wait(0.6)
        summed = row(eq("13"), eq("+"), eq("6", color=A_YELLOW), eq("+"), eq("1"))
        total = fraction(summed, eq("13")).move_to(calc)
        self.play(
            TransformFromCopy(simpler[0], summed[0]),
            TransformFromCopy(simpler[1], summed[1]),
            TransformFromCopy(simpler[2][0], summed[2]),
            TransformFromCopy(simpler[3], summed[3]),
            TransformFromCopy(single[0], summed[4]),
            TransformFromCopy(single[2], total[2]),
            ShowCreation(total[1]),
            FadeOut(simpler),
            run_time=1.25,
        )
        answer = fraction(eq("20", color=A_AQUA), eq("13")).move_to(pt(-1.62, -0.18))
        self.play(ReplacementTransform(total, answer), FadeOut(s1), run_time=1.0)
        self.wait(0.9)

        # Turn both sides upside down. The denominator from the point count
        # is now the numerator in this individual factor of the L-function.
        self.play(
            FadeOut(recip[0]),
            FadeOut(recip[1]),
            name.animate.move_to(pt(-4.29, -0.18)),
            Swap(answer[0], answer[2], path_arc=PI),
            FadeOut(data),
            FadeOut(concrete),
            run_time=1.55,
        )
        result = VGroup(name, equals, answer)
        self.play(result.animate.move_to(pt(0, 1.24)), run_time=1)
        self.wait(0.5)

        # For the full product we need analytic continuation to reach the center.
        x1, x32, y = -2.72, 0.57, -1.78
        axis = Arrow(pt(-5.95, y), pt(5.95, y), buff=0, stroke_width=2.3)
        self.play(ShowCreation(axis), Write(eq(r"\Re(s)", 6.16, y - 0.47, 0.78)))
        absolute = Line(pt(x32 + 0.07, y), pt(5.58, y), color=A_AQUA, stroke_width=5)
        edge = Circle(radius=0.076, stroke_width=3, color=A_AQUA).move_to(pt(x32, y))
        boundary = eq(r"\frac32", x32, -2.52, 1, A_AQUA)
        label = words("Absolute convergence", 3.32, -1.15, 0.83, A_AQUA)
        self.play(ShowCreation(absolute), ShowCreation(edge), Write(boundary), Write(label))
        self.play(Write(eq("1", x1, -2.33, 1.02, A_PINK)))
        bridge = ArcBetweenPoints(
            pt(1.5, y + 0.13), pt(x1, y + 0.13), angle=1.53, color=A_PINK
        )
        dot = Dot(bridge.get_start(), color=A_PINK, radius=0.09)
        caption = words("Analytic continuation", -1.64, -0.28, 0.88, A_PINK)
        self.play(
            Write(caption), ShowCreation(bridge), MoveAlongPath(dot, bridge), run_time=2
        )
        self.play(dot.animate.move_to(pt(x1, y)), run_time=0.35)
        self.wait(2)


class AnalyticContinuation(Scene):
    """One function, two descriptions. Only one still works past the unit circle."""

    def construct(self):
        def loc(x, y):
            return pt(-2.97 + 1.32 * x, -0.35 + 1.32 * y)

        axes = VGroup(
            Line(loc(-2.74, 0), loc(1.97, 0)), Line(loc(0, -1.96), loc(0, 2.08))
        ).set_stroke(A_GREY, 1.85)
        circle = Circle(
            radius=1.32, fill_opacity=0.14, fill_color=A_AQUA, color=A_AQUA, stroke_width=2.4
        ).move_to(loc(0, 0))
        labels = VGroup(
            *(eq(str(n), scale=0.78).next_to(loc(n, 0), DOWN, buff=0.16) for n in [-2, -1, 1])
        )
        self.play(ShowCreation(axes), Write(labels))
        series = eq(r"1+z+z^2+z^3+\cdots", 3.45, 1.82, 1.03, A_AQUA)
        self.play(Write(series), ShowCreation(circle))
        domain = eq("|z|<1", 3.45, 0.96, 0.89, A_AQUA)
        self.play(Write(domain))
        ratio = eq(r"\frac{1}{1-z}", 3.45, -0.45, 1.19, A_YELLOW)
        self.play(TransformFromCopy(series, ratio))
        test = Dot(loc(0.5, 0), color=A_YELLOW, radius=0.091)
        half = eq(r"z=\frac12", 3.44, -2.04, 1.02)
        self.play(GrowFromCenter(test), Write(half))
        self.wait(0.45)
        bad = Cross(series, stroke_color=A_RED, stroke_width=3)
        self.play(
            test.animate.move_to(loc(-2, 0)),
            ReplacementTransform(half, eq("z=-2", 3.44, -2.04, 1.05)),
            run_time=2,
        )
        self.play(ShowCreation(bad))
        self.play(Write(eq(r"\frac{1}{1-(-2)}=\frac13", 3.45, -3.05, 0.91, A_YELLOW)))
        self.wait(0.8)
        self.play(Write(words("Analytic continuation", 0, 3.16, 1.22)))
        self.wait(1.45)


class OrderOfZero(Scene):
    """Peel off powers of h, filling removable holes by taking limits."""

    def construct(self):
        colors = [A_YELLOW, A_AQUA, A_PINK]
        x = [-4.65, 0, 4.65]
        origins = [pt(u, -0.46) for u in x]
        length = 1.56

        def axes(i):
            o = origins[i]
            return VGroup(
                Line(o - 1.87 * RIGHT, o + 1.87 * RIGHT),
                Line(o - 1.8 * UP, o + 2.02 * UP),
                eq("h", x[i] + 1.88, -0.72, 0.72),
            ).set_stroke(A_GREY, 1.55)

        def curve(i):
            return ParametricCurve(
                lambda h: origins[i] + length * pt(h, h ** (2 - i)),
                (-1.075, 1.075, 0.025),
                stroke_width=4.3,
                color=colors[i],
            )

        def divide(i):
            mid = (x[i] + x[i - 1]) / 2
            return VGroup(
                Arrow(pt(mid - 1.21, 2.18), pt(mid + 1.21, 2.18), buff=0),
                eq(r"\divisionsymbol h", mid, 2.65, 0.85),
            )

        def measuring_stick(i, h):
            o = origins[i]
            base = o + length * h * RIGHT
            top = base + length * h ** (2 - i) * UP
            return VGroup(
                Line(o, base, stroke_width=4, color=A_PINK),
                Line(base, top, stroke_width=4, color=colors[i]),
                Dot(top, color=colors[i], radius=0.085),
                Dot(base, color=A_PINK, radius=0.055),
            )

        graphs = [curve(i) for i in range(3)]
        names = [eq(s, x[i], 2.18, 1.35, colors[i]) for i, s in enumerate(("h^2", "h", "1"))]
        header = eq(r"h=s-1", 0, 3.33, 1.12)
        self.play(Write(header), run_time=1)
        self.play(FadeIn(axes(0)), Write(names[0]), ShowCreation(graphs[0]), run_time=1.6)
        stick = measuring_stick(0, 1)
        original = stick.copy().set_opacity(0.32)
        self.play(FadeIn(stick), run_time=0.6)
        self.add(original)
        h = ValueTracker(1)
        stick.add_updater(lambda m: m.become(measuring_stick(0, h.get_value())))
        self.play(h.animate.set_value(0.5), run_time=1.8)
        stick.clear_updaters()
        half = eq(r"\frac12", x[0] + 0.79, -1.03, 0.72, A_PINK)
        quarter = eq(r"\frac14", x[0] + 1.19, -0.01, 0.64, A_YELLOW)
        self.play(Write(half), Write(quarter), run_time=0.85)
        self.wait(0.8)
        self.play(FadeOut(original), ShowCreation(divide(1)), run_time=1)
        self.play(
            FadeIn(axes(1)),
            TransformFromCopy(graphs[0], graphs[1]),
            TransformFromCopy(names[0], names[1]),
            run_time=1.65,
        )
        stick2 = measuring_stick(1, 0.5)
        next_half = half.copy().shift(4.65 * RIGHT)
        next_height = eq(r"\frac12", 1.19, -0.01, 0.64, A_AQUA)
        self.play(
            TransformFromCopy(stick, stick2),
            TransformFromCopy(half, next_half),
            TransformFromCopy(quarter, next_height),
            run_time=1.35,
        )
        self.wait(0.55)
        measures = VGroup(stick, half, quarter, stick2, next_half, next_height)
        self.play(FadeOut(measures), ShowCreation(divide(2)), run_time=1.0)
        self.play(
            FadeIn(axes(2)),
            TransformFromCopy(graphs[1], graphs[2]),
            TransformFromCopy(names[1], names[2]),
            run_time=1.6,
        )
        dots = VGroup(
            *(
                Dot(origins[i] + length * pt(1, 1), color=colors[i], radius=0.095)
                for i in range(3)
            )
        )
        self.play(FadeIn(dots), run_time=0.5)

        def approach_origin(group, a):
            t = 1 - a
            for i, dot in enumerate(group):
                dot.move_to(origins[i] + length * pt(t, t ** (2 - i)))

        self.play(UpdateFromAlphaFunc(dots, approach_origin), run_time=2.5)
        self.play(
            ShowCreation(Circle(radius=0.22, color=A_PINK, stroke_width=2).move_to(dots[2])),
            run_time=0.7,
        )
        for i in range(3):
            self.play(
                Write(words(f"Order {2 - i}", x[i], -3.02, 1.05, colors[i])),
                run_time=0.68,
            )
        self.wait(1.5)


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
    """Three schematic examples. Each new row is a different curve."""

    def construct(self):
        colors = [A_PINK, A_AQUA, A_YELLOW]
        ys = [1.65, 0, -1.65]
        heads = VGroup(
            words("Ignoring torsion", -4.7, 3.24, 0.88),
            eq(r"L(E,1+h)", 0, 3.24, 1.16),
            words("Local models", 4.7, 3.24, 0.88),
        )
        self.play(Write(heads), run_time=1.3)

        def row(i, j=0):
            return VGroup(
                *(
                    Dot(pt(-5.38 + 0.36 * k, ys[i] + 0.28 * j), radius=0.059, color=colors[i])
                    for k in range(-3, 4)
                )
            )

        def terms(i):
            # Keep like powers exactly aligned while the leading coefficient shifts.
            group = VGroup()
            for j, term in enumerate(("c_0", "c_1 h", "c_2 h^2")):
                pos = [-2.12, -0.54, 1.1][j]
                group.add(
                    eq(
                        "0" if j < i else term,
                        pos,
                        ys[i],
                        0.95,
                        colors[i] if j == i else A_GREY,
                    )
                )
            for pos, symbol in [(-1.37, "+"), (0.26, "+"), (1.94, "+"), (2.5, r"\cdots")]:
                group.add(eq(symbol, pos, ys[i], 0.78, A_GREY))
            return group

        def graph(i):
            o = pt(5.44, ys[i] - 0.07)
            axes = VGroup(
                Line(o + 1.19 * LEFT, o + 1.19 * RIGHT),
                Line(o + 0.59 * DOWN, o + 0.71 * UP),
            ).set_stroke(A_GREY, 1.45)
            model = ParametricCurve(
                lambda h: o + pt(h, 0.48 * h**i),
                (-1.06, 1.06, 0.025),
                stroke_width=3.6,
                color=colors[i],
            )
            return VGroup(
                axes, model, Dot(o + 0.48 * UP * (i == 0), radius=0.064, color=colors[i])
            )

        def counts(i):
            return VGroup(
                eq("m=" + str(i), -3.43, ys[i], 0.82, colors[i]),
                eq("r=" + str(i), 3.56, ys[i], 0.82, colors[i]),
            )

        single = Dot(pt(-5.38, ys[0]), radius=0.074, color=colors[0])
        series = [terms(i) for i in range(3)]
        models = [graph(i) for i in range(3)]
        self.play(GrowFromCenter(single), Write(series[0]), run_time=1.7)
        self.play(ShowCreation(models[0]), Write(counts(0)), run_time=1.3)
        self.wait(0.65)

        line = row(1)
        self.play(TransformFromCopy(single, line), run_time=1.2)
        self.play(TransformFromCopy(series[0], series[1]), run_time=1.2)
        self.play(TransformFromCopy(models[0], models[1]), Write(counts(1)), run_time=1.45)
        self.wait(0.65)

        middle = row(2)
        self.play(TransformFromCopy(line, middle), run_time=1.05)
        self.play(
            *[TransformFromCopy(middle, row(2, j)) for j in [1, -1, 2, -2]], run_time=1.75
        )
        self.wait(0.9)
        self.play(TransformFromCopy(series[1], series[2]), run_time=1.3)
        self.play(TransformFromCopy(models[1], models[2]), Write(counts(2)), run_time=1.45)
        self.wait(0.7)
        for i in range(3):
            self.play(
                ShowCreation(Underline(series[i][i], color=colors[i], buff=0.11)),
                run_time=0.45,
            )
        result = eq(
            r"\operatorname{rank} E(\mathbb Q)=\operatorname{ord}_{s=1}L(E,s)",
            y=-3.21,
            scale=1.18,
            color=WHITE,
        )
        self.play(Write(result), run_time=2.2)
        self.wait(1.65)


class ReadingTheStatement(Scene):
    """Read the same positive rank on the two sides of BSD."""

    def construct(self):
        def exponent(base):
            return (
                eq("r", scale=0.88, color=A_YELLOW)
                .next_to(base, UR, buff=0.055)
                .shift(0.11 * DOWN)
            )

        left, right = -3.59, 3.59
        theorem = words("Mordell-Weil", left, 3.36, 1.03, A_AQUA)
        conjecture = words("BSD conjecture", right, 3.36, 1.03, A_YELLOW)
        mw = eq(
            r"E(\mathbb Q) \cong E(\mathbb Q)_{\mathrm{tors}} \oplus \mathbb Z",
            left - 0.12,
            2.39,
            1.14,
        )
        rank = exponent(mw)
        definition = eq(r"r = \operatorname{rank} E(\mathbb Q)", left, 1.42, 0.87)
        self.play(Write(theorem), Write(mw), run_time=1.75)
        self.play(Write(rank), Write(definition), run_time=1.1)

        lead = eq(r"L(E,s) = c(s-1)", 0, 0, 1.14)
        order = exponent(lead)
        more = eq(r"+\cdots", scale=1.03).next_to(order, RIGHT, buff=0.12).set_y(0)
        VGroup(lead, order, more).move_to(pt(right, 2.465))
        coefficient = eq(r"c\ne 0", right - 1.02, 1.42, 0.94)
        rest = words("higher powers", more.get_x() - 0.13, 1.42, 0.72)
        brace = Brace(more, DOWN, buff=0.065)
        self.play(Write(conjecture), Write(lead), run_time=1.7)
        self.play(TransformFromCopy(rank, order, path_arc=PI / 4), run_time=1.45)
        self.play(
            Write(more), Write(coefficient), GrowFromCenter(brace), Write(rest), run_time=1.3
        )
        self.wait(0.6)

        # A single infinite cyclic subgroup suffices, even when the rank is larger.
        rows = [0.13, -1.18]
        tests = [
            eq(symbol, 0, y, 1.05, color)
            for symbol, y, color in zip(("r=0", "r>0"), rows, (A_PINK, A_AQUA))
        ]
        finite = words("finite", -2.14, rows[0], 1.02, A_PINK)
        infinite = words("infinite", -2.14, rows[1], 1.02, A_AQUA)
        torsion = eq(r"E(\mathbb Q)_{\mathrm{tors}}", -4.93, rows[0], 1.03, A_PINK)
        points = VGroup(
            *(
                Dot(pt(-4.93 + 0.33 * i, rows[1]), color=A_AQUA, radius=0.064)
                for i in range(-3, 4)
            )
        )
        ends = VGroup(
            *(eq(r"\cdots", -4.93 + i * 1.46, rows[1], 0.78, A_AQUA) for i in (-1, 1))
        )

        def expansion(row, at_one=False):
            variable, factor = ("1", "0") if at_one else ("s", "(s-1)")
            constant = "c+" if row == 0 else ""
            expression = Tex(f"L(E,{variable})={constant}", factor, r"(\cdots)")
            expression[1].set_color(A_YELLOW)
            return expression.scale(0.94).move_to(pt(right, rows[row]))

        expansions = [expansion(i) for i in range(2)]
        self.play(TransformFromCopy(rank, tests[0]), run_time=0.85)
        self.play(Write(torsion), Write(finite), Write(expansions[0]), run_time=1.65)
        self.wait(0.45)
        self.play(TransformFromCopy(rank, tests[1]), run_time=0.85)
        self.play(
            LaggedStart(
                *(GrowFromCenter(points[i]) for i in (3, 2, 4, 1, 5, 0, 6)), lag_ratio=0.17
            ),
            Write(expansions[1]),
            run_time=1.45,
        )
        self.play(Write(ends), Write(infinite), run_time=0.9)
        self.wait(0.55)

        freeze = eq("s=1", right + 1.25, 1.42, 1.03, A_YELLOW)
        self.play(FadeOut(rest), FadeOut(brace), Write(freeze), run_time=1.05)
        zeroed = [expansion(i, at_one=True) for i in range(2)]
        self.play(
            *(ReplacementTransform(a, b) for a, b in zip(expansions, zeroed)), run_time=1.5
        )
        self.wait(0.8)
        values = [
            eq(r"L(E,1)=c\ne 0", right, rows[0], 1.05, A_PINK),
            eq(r"L(E,1)=0", right, rows[1], 1.05, A_AQUA),
        ]
        self.play(
            *(ReplacementTransform(a, b) for a, b in zip(zeroed, values)), run_time=1.35
        )
        self.wait(0.85)
        conclusion = (
            VGroup(
                words(r"$E(\mathbb Q)$ is infinite", scale=1.16),
                eq(r"\Longleftrightarrow", scale=1.23, color=A_YELLOW),
                eq(r"L(E,1)=0", scale=1.16),
            )
            .arrange(RIGHT, buff=0.34)
            .move_to(pt(0, -2.92))
        )
        self.play(
            TransformFromCopy(infinite, conclusion[0]),
            TransformFromCopy(values[1], conclusion[2]),
            run_time=1.4,
        )
        self.play(Write(conclusion[1]), run_time=0.8)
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


class FixedPoints(Scene):
    """The graph of an involution, then the actual Frobenius action on E_6(F_25)."""

    @staticmethod
    def frobenius_picture():
        # A pair (a,b) represents a + b*sqrt(2) over F_5. Frobenius conjugates
        # sqrt(2) since sqrt(2)^5 = 4 sqrt(2) = -sqrt(2). None denotes O.
        field = [(a, b) for a in range(5) for b in range(5)]

        def mul(x, y):
            a, b = x
            c, d = y
            return (a * c + 2 * b * d) % 5, (a * d + b * c) % 5

        points = [None]
        for x in field:
            a, b = mul(mul(x, x), x)
            rhs = ((a - 36 * x[0]) % 5, (b - 36 * x[1]) % 5)
            points.extend((x, y) for y in field if mul(y, y) == rhs)

        # Index both axes in the same order, scattering conjugate pairs.
        np.random.default_rng(469).shuffle(points)
        permutation = []
        for point in points:
            image = None if point is None else tuple((a, -b % 5) for a, b in point)
            permutation.append(points.index(image))
        return points, permutation

    def construct(self):
        perm = [1, 0, 2, 4, 3, 5]
        colors = [A_RED, A_AQUA, A_YELLOW, A_GREEN, A_PINK, A_LAVENDER]
        title = words("Which points stay put?", y=3.12, scale=1.33)

        def ball(k, y):
            disk = Circle(radius=0.34, color=colors[k], fill_opacity=1, stroke_width=0)
            return VGroup(disk, eq(str(k + 1), color=BLACK)).move_to(pt(1.66 * (k - 2.5), y))

        inputs = VGroup(*(ball(i, -1.84) for i in range(6)))
        outputs = VGroup(*(ball(i, 1.28) for i in range(6)))
        links = VGroup(
            *(
                Arrow(
                    inputs[i].get_top(),
                    outputs[j].get_bottom(),
                    buff=0.12,
                    color=colors[i],
                    thickness=0.034,
                )
                for i, j in enumerate(perm)
            )
        )
        self.play(Write(title), FadeIn(inputs), run_time=1.15)
        self.play(
            FadeIn(outputs), LaggedStartMap(GrowArrow, links, lag_ratio=0.23), run_time=1.92
        )
        self.wait(0.88)

        # Stand the second row on end; encode an arrow by the dot at its elbow.
        grid, loc = residue_grid(6, pt(-3.26, 0.18), 4.58)
        self.play(
            FadeOut(links),
            FadeOut(title),
            *[
                a.animate.scale(0.64).move_to(loc(i, 0) + 0.64 * DOWN)
                for i, a in enumerate(inputs)
            ],
            *[
                b.animate.scale(0.64).move_to(loc(0, i) + 0.64 * LEFT)
                for i, b in enumerate(outputs)
            ],
            run_time=1.78,
        )
        self.play(FadeIn(grid), run_time=0.6)
        graph = VGroup(
            *(Dot(loc(i, j), color=A_PINK, radius=0.12) for i, j in enumerate(perm))
        )
        elbow = VGroup(
            Line(inputs[0].get_top(), loc(0, 1), color=A_PINK),
            Line(loc(0, 1), outputs[1].get_right(), color=A_PINK),
        )
        example = eq(r"F(1)=2", 3.13, 1.68, 1.27, A_PINK)
        self.play(ShowCreation(elbow), Write(example), run_time=1.15)
        self.play(GrowFromCenter(graph[0]), run_time=0.48)
        self.play(
            FadeOut(elbow),
            LaggedStartMap(GrowFromCenter, graph[1:], lag_ratio=0.34),
            run_time=1.55,
        )
        legend = eq(r"(P,F(P))", 3.13, 1.68, 1.28, A_PINK)
        same = eq(r"(P,P)", 3.13, 0.12, 1.28, A_AQUA)
        diagonal = VGroup(
            *(
                Circle(radius=0.196, color=A_AQUA, stroke_width=2.5).move_to(loc(i, i))
                for i in range(6)
            )
        )
        self.play(
            ReplacementTransform(example, legend),
            Write(same),
            LaggedStartMap(ShowCreation, diagonal, lag_ratio=0.32),
            run_time=1.9,
        )
        self.wait(0.84)
        fixed = VGroup(*(Dot(loc(i, i), radius=0.118, color=A_YELLOW) for i in [2, 5]))
        test = eq(r"F(P)=P", 3.13, -1.56, 1.36, A_YELLOW)
        self.play(
            FadeIn(fixed),
            Write(test),
            *(
                Flash(d.get_center(), color=A_YELLOW, flash_radius=0.27, line_length=0.16)
                for d in fixed
            ),
            run_time=1.22,
        )
        self.wait(1.4)

        # This time the two axes each index the 32 points of the elliptic curve
        # over the quadratic extension. The eight diagonal hits include O.
        points, perm = self.frobenius_picture()
        N = len(points)
        x0, y0, width = -6.19, -2.49, 5.02

        def spot(i, j):
            return pt(x0 + width * i / (N - 1), y0 + width * j / (N - 1))

        lines = VGroup()
        for i in range(N):
            for a, b in [(spot(i, 0), spot(i, N - 1)), (spot(0, i), spot(N - 1, i))]:
                lines.add(Line(a, b, stroke_width=0.86, color="#2b3541"))
        phi = VGroup(
            *(Dot(spot(i, j), color=A_PINK, radius=0.068) for i, j in enumerate(perm))
        )
        diag = Line(spot(0, 0), spot(N - 1, N - 1), color=A_AQUA, stroke_width=2.6)
        indices = [i for i, j in enumerate(perm) if i == j]
        hits = VGroup(*(Dot(spot(i, i), color=A_YELLOW, radius=0.092) for i in indices))
        left = eq(r"E_6(\mathbb F_{25})", -3.68, 3.15, 1.13)
        size = words("32 points", -3.68, -3.15, 0.94)
        power = eq(r"F(x,y)=(x^5,y^5)", 3.11, 1.75, 1.19, A_PINK)
        flip = eq(r"a+b\sqrt{2}\ \longmapsto\ a-b\sqrt{2}", 3.11, 0.23, 1.03)
        self.play(
            FadeOut(VGroup(grid, inputs, outputs, graph, diagonal, fixed, same)),
            ReplacementTransform(legend, power),
            FadeIn(left),
            FadeIn(lines),
            FadeIn(size),
            run_time=1.31,
        )
        self.play(Write(flip), run_time=1.55)
        self.play(LaggedStartMap(GrowFromCenter, phi, lag_ratio=0.1), run_time=1.97)
        self.play(ShowCreation(diag), run_time=1.68)
        self.play(LaggedStartMap(GrowFromCenter, hits, lag_ratio=0.26), run_time=1.5)
        self.wait(1.25)

        xy, cell = residue_grid(5, pt(3.2, 0.16), 3.65)
        right = eq(r"E_6(\mathbb F_5)", 3.2, 3.15, 1.13)
        identity = eq(r"\mathcal O", 0.51, 1.85, 0.94, A_YELLOW)
        image = VGroup()
        for i in indices:
            P = points[i]
            if P is None:
                image.add(Dot(pt(0.51, 1.35), color=A_YELLOW, radius=0.122))
            else:
                image.add(Dot(cell(P[0][0], P[1][0]), color=A_AQUA, radius=0.14))
        count_eq = eq("7+1=8", 3.2, -2.34, 1.16, A_YELLOW)
        self.play(
            FadeOut(power),
            FadeOut(flip),
            FadeOut(test),
            FadeIn(xy),
            Write(right),
            run_time=1.26,
        )
        self.play(
            LaggedStart(
                *(TransformFromCopy(a, b, path_arc=-0.36) for a, b in zip(hits, image)),
                lag_ratio=0.29,
            ),
            Write(identity),
            run_time=3.04,
        )
        self.play(Write(count_eq), run_time=1.12)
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


class MovingLines(Scene):
    """Compare the conditions on a line through P and a line through 2P."""

    def construct(self):
        left = eq(r"m = \operatorname{rank} E(\mathbb{Q})", -3.48, 3.1, 1.1, A_AQUA)
        right = eq(r"r = \operatorname{ord}_{s=1} L(E,s)", 3.48, 3.1, 1.1, A_PINK)
        self.play(Write(left), Write(right), run_time=1.2)
        self.wait(0.6)
        row = Line(pt(-6.1, 1.44), pt(6.1, 1.44), color=A_GREY, stroke_width=2)
        slots = VGroup(
            *(
                Dot(pt(2.32 * j, 1.44), radius=0.086, color=A_GREY)
                for j in [-2.5, -1.5, -0.5, 0.5, 1.5, 2.5]
            )
        )
        label1 = eq("Q", -1.16, 0.94, 0.91, A_YELLOW)
        label2 = eq("Q+P", 1.16, 0.94, 0.91, A_GREEN)
        slots[2].set_color(A_YELLOW)
        self.play(ShowCreation(row), FadeIn(slots), Write(label1), run_time=0.8)
        pointer = ArcBetweenPoints(
            slots[2].get_center(), slots[3].get_center(), angle=-PI / 2, stroke_width=2.7
        )
        moving = Dot(slots[2].get_center(), radius=0.092, color=A_GREEN)
        self.play(
            ShowCreation(pointer), MoveAlongPath(moving, pointer), Write(label2), run_time=0.8
        )
        self.play(Write(eq("ax+by+c=0", 0, 0.02, 1.12)), run_time=0.8)
        q = eq("Q=P=(12,36)", -3.52, -1.2, 1.02, A_YELLOW)
        double = eq(r"Q+P=\left(\frac{25}{4},-\frac{35}{8}\right)", 3.52, -1.2, 0.98, A_GREEN)
        line1 = eq("12a+36b+c=0", -3.52, -2.5, 1.01, A_YELLOW)
        line2 = eq("50a-35b+8c=0", 3.52, -2.5, 1.01, A_GREEN)
        self.play(Write(q), Write(line1), run_time=1)
        self.play(Write(double), Write(line2), run_time=1)
        self.play(
            ShowCreation(Underline(line1, color=A_YELLOW)),
            ShowCreation(Underline(line2, color=A_GREEN)),
            run_time=0.6,
        )
        self.wait(1.2)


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
    """A right angle which never occurred. The toy target here is the identity."""

    def construct(self):
        # Keep the two entries being averaged separate from the diagonal.
        def gram(x, sign):
            bracket = eq(
                r"\left(\begin{matrix}\phantom{-1}&\phantom{-1}\\"
                r"\phantom{-1}&\phantom{-1}\end{matrix}\right)",
                x,
                -0.43,
                1.27,
            )
            a = eq("1", x - 0.57, -0.043, 1.25)
            d = eq("1", x + 0.57, -0.817, 1.25)
            b = eq(sign, x + 0.57, -0.043, 1.25, A_YELLOW)
            c = eq(sign, x - 0.57, -0.817, 1.25, A_YELLOW)
            return VGroup(bracket, a, d, b, c)

        def pair(base):
            return VGroup(
                Arrow(base, base + 1.72 * RIGHT, color=A_AQUA, buff=0),
                Arrow(base, base + 1.72 * UP, color=A_PINK, buff=0),
            )

        # Split the preceding scene's perpendicular pair into two trials.
        start = pt(-0.86, 1.0)
        original = pair(start)
        marker = (
            VMobject()
            .set_points_as_corners(
                [start + 0.32 * RIGHT, start + 0.32 * UR, start + 0.32 * UP]
            )
            .set_stroke(A_YELLOW, 3)
        )
        x = 4.58
        left, right = pair(pt(-x, 1.0)), pair(pt(x - 0.86, 1.0))
        parallel = gram(x, "+1")
        opposite = gram(-x, "-1")
        target = gram(0, "0")
        self.play(
            GrowArrow(original[0]),
            GrowArrow(original[1]),
            ShowCreation(marker),
            FadeIn(target),
            run_time=1.18,
        )
        self.wait(0.47)
        self.play(
            FadeOut(marker),
            FadeOut(target),
            ReplacementTransform(original, left),
            ReplacementTransform(original.copy(), right),
            run_time=1.48,
        )
        # These pivots separate the shafts slightly as the vectors turn.
        self.play(
            Rotate(right[1], angle=-PI / 2, about_point=pt(x - 0.70, 1.16)),
            Rotate(left[1], angle=PI / 2, about_point=pt(-x - 0.16, 1.16)),
            run_time=1.84,
        )
        self.play(Write(parallel), run_time=0.98)
        self.play(Write(opposite), run_time=0.98)
        self.wait(0.65)

        heading = words("Average", 0, 3.28, 1.17)
        self.play(Write(heading), run_time=0.77)
        other = target.copy()
        self.play(
            TransformFromCopy(opposite, target),
            TransformFromCopy(parallel, other),
            run_time=1.69,
        )
        # Reconstruct the vectors the average matrix would describe.
        middle = pair(start)
        self.play(GrowArrow(middle[0]), GrowArrow(middle[1]), run_time=1.05)
        self.play(ShowCreation(marker), run_time=0.48)
        two = words("2 directions", 0, -2.09, 1.15, A_YELLOW)
        one = VGroup(*(words("1 direction", i, -2.09, 1.15) for i in (-x, x)))
        self.play(Write(two), run_time=0.75)
        self.play(Write(one), run_time=1.25)
        self.wait(1.25)

        # Read the upper right entries as signed errors from zero.
        self.play(
            FadeOut(VGroup(left, middle, right, marker, one, two, heading)),
            FadeOut(target),
            FadeOut(other),
            opposite.animate.move_to(pt(-x, 2.17)),
            parallel.animate.move_to(pt(x, 2.17)),
            run_time=1.24,
        )
        title = words("Average error", 0, 2.93, 1.18)
        error = eq(r"\langle u,v\rangle-0", 0, 1.87, 1.09, A_YELLOW)
        h = 1.96
        base = pt(0, -1.11)
        axis = VGroup(
            Line(base + 3.38 * LEFT, base + 3.38 * RIGHT, color=A_GREY, stroke_width=2)
        )
        for k in [-1, 0, 1]:
            p = base + k * h * RIGHT
            axis.add(Line(p + 0.12 * UP, p + 0.12 * DOWN, color=A_GREY, stroke_width=2))
        signs = VGroup(
            *(eq(label, i * h, -1.61, 1.13, A_YELLOW) for i, label in [(-1, "-1"), (1, "+1")])
        )
        zero = eq("0", 0, -1.61, 1.13)
        self.play(ShowCreation(axis), Write(zero), Write(title), Write(error), run_time=1.31)
        dots = VGroup(
            *(Dot(base + i * h * RIGHT, radius=0.103, color=A_YELLOW) for i in (-1, 1))
        )
        self.play(
            *(
                TransformFromCopy(g[3], label, path_arc=0.42 * i)
                for g, label, i in zip((opposite, parallel), signs, (-1, 1))
            ),
            GrowFromCenter(dots[0]),
            GrowFromCenter(dots[1]),
            run_time=1.45,
        )

        mean = eq(r"\frac{(-1)+(+1)}{2}=0", 0, -2.82, 1.13)
        midpoint = Dot(base, color=A_YELLOW, radius=0.103)
        self.play(
            TransformFromCopy(dots[0], midpoint),
            TransformFromCopy(dots[1], midpoint.copy()),
            Write(mean),
            run_time=1.56,
        )
        self.wait(0.8)

        # The very same lengths become sides. Both areas are positive.
        squared = words("Average squared error", 0, 2.93, 1.05)
        square_error = eq(r"(\langle u,v\rangle-0)^2", 0, 1.87, 1.09, A_YELLOW)
        areas = VGroup(
            *(
                Square(
                    side_length=h,
                    stroke_width=3,
                    color=A_YELLOW,
                    fill_color=A_YELLOW,
                    fill_opacity=0.22,
                ).move_to(base + pt(i * h / 2, h / 2))
                for i in (-1, 1)
            )
        )
        ones = VGroup(*(eq("1", i * h / 2, base[1] + h / 2, 1.34, A_YELLOW) for i in (-1, 1)))
        self.play(
            ReplacementTransform(title, squared),
            ReplacementTransform(error, square_error),
            FadeOut(mean),
            run_time=0.96,
        )
        for square, label in zip(areas, ones):
            # Keep the entire base fixed while raising the square.
            flat = square.copy().stretch(1e-4, 1, about_edge=DOWN)
            self.play(ReplacementTransform(flat, square), run_time=0.86)
            self.play(Write(label), run_time=0.53)
        rms2 = eq(r"\frac{(-1)^2+(+1)^2}{2}=1", 0, -2.8, 1.13)
        self.play(Write(rms2), run_time=1.64)
        self.wait(1.5)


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


class LastTriangle(Scene):
    """Scaling a triangle divides the last unit of length too."""

    def construct(self):
        def gap(c, b, unit, color, y=3.04):
            return (
                VGroup(
                    eq(c, color=color),
                    eq("-"),
                    eq(b, color=color),
                    eq("="),
                    eq(unit, color=A_YELLOW),
                )
                .arrange(RIGHT, buff=0.24)
                .move_to(pt(0, y))
            )

        def area(amount, multiple, color):
            return (
                VGroup(
                    words("Area"),
                    eq("="),
                    eq(amount, color=color),
                    eq(r"= 6 \cdot"),
                    eq(multiple, color=color),
                )
                .arrange(RIGHT, buff=0.18)
                .move_to(pt(0, 1.58))
            )

        alt = triangle(-3.24, -2.4, 2.7, 6.48, A_PINK)
        sides = lengths(alt, ("5", "12", "13"), 1.03)
        before = area("30", "5", A_PINK)
        self.play(ShowCreation(alt), Write(sides), run_time=1.35)
        self.play(Write(before), run_time=1.05)
        under = Underline(before[-1], color=A_RED)
        self.play(ShowCreation(under), run_time=0.6)
        first = gap("13", "12", "1", A_PINK)
        self.play(
            TransformFromCopy(sides[2], first[0]),
            TransformFromCopy(sides[1], first[2]),
            Write(first[1]),
            Write(first[3:]),
            run_time=1.45,
        )
        self.wait(0.65)
        skinny = triangle(-5.44, -1.75, 0.49, 12, A_GREEN)

        def thin_sides(labels):
            labels = lengths(skinny, labels, 0.94)
            labels[2].shift(1.46 * LEFT + 0.25 * UP)
            return labels

        long = thin_sides(("49", "1200", "1201"))
        second = gap("1201", "1200", "1", A_GREEN)
        self.play(
            FadeOut(before),
            FadeOut(under),
            Transform(alt, skinny),
            Transform(sides[1:], long[1:]),
            FadeOut(sides[0]),
            Transform(first, second),
            run_time=2.05,
        )
        difference = eq(r"{{1201^2 - 1200^2 =}} 1\cdot (1201 + 1200)", y=1.56, scale=1.04)
        square = eq(r"{{1201^2 - 1200^2 =}} 2401 = {{49^2}}", y=1.56, scale=1.04)
        self.play(Write(difference), run_time=1.8)
        self.wait(0.55)
        self.play(TransformMatchingTex(difference, square), run_time=1.3)
        self.play(TransformFromCopy(square.get_part_by_tex("49^2"), long[0]), run_time=0.85)
        self.wait(0.5)
        after = area(r"29{,}400", "70^2", A_GREEN)
        self.play(FadeOut(square), run_time=0.45)
        self.play(Write(after[:3]), run_time=1.15)
        self.play(Write(after[3:]), run_time=0.95)
        emphasis = SurroundingRectangle(after[-1], buff=0.12, color=A_YELLOW)
        self.play(ShowCreation(emphasis), run_time=0.55)
        self.wait(0.9)
        # Keep the framing fixed, changing units on the diagram and in the subtraction.
        ratios = thin_sides((r"\frac{49}{70}", r"\frac{1200}{70}", r"\frac{1201}{70}"))
        reduced = thin_sides((r"\frac7{10}", r"\frac{120}7", r"\frac{1201}{70}"))
        final_area = words(r"Area $6$", y=1.35, scale=1.25, color=A_YELLOW)
        new_area = eq(r"\frac{6\cdot70^2}{70^2} = 6", y=1.24, scale=1.02)
        old_labels = VGroup(long[0], sides[1], sides[2])
        self.play(
            FadeOut(emphasis),
            ReplacementTransform(after, new_area),
            Transform(old_labels, ratios),
            run_time=1.85,
        )
        self.wait(0.5)
        third = gap(r"\frac{1201}{70}", r"\frac{1200}{70}", r"\frac1{70}", A_GREEN, 2.85)
        self.play(
            Transform(first[:4], third[:4]),
            Transform(first[4], eq("?", color=A_YELLOW).move_to(third[4])),
            run_time=1.15,
        )
        self.play(Transform(first[4], third[4]), run_time=1.1)
        self.wait(0.85)
        self.play(
            Transform(old_labels[:2], reduced[:2]),
            ReplacementTransform(new_area, final_area),
            run_time=1.45,
        )
        original = triangle(-5.44, 0.19, 2.8, 2.1, A_AQUA)
        self.play(
            first.animate.move_to(pt(2.68, 2.33)),
            final_area.animate.move_to(pt(2.68, 0.62)),
            ShowCreation(original),
            Write(lengths(original, ("4", "3", "5"), 0.92)),
            run_time=1.65,
        )
        self.wait(2)


SCENES_IN_ORDER = [
    ThisIsAnEllipticCurve,
    WhichCurve,
    AComputerAtBothEnds,
    NoDoubleRoots,
    PartOne,
    AnotherTriangle,
    SixAgain,
    WhySix,
    MakeTheHeight,
    TwoLengths,
    MakeACubic,
    Tangent,
    SameCircle,
    BackToSix,
    Directions,
    MordellWeil,
    FiniteOrInfinite,
    PartTwo,
    FiveByFive,
    FoldingPoints,
    SameCounts,
    PrimeRace,
    WilesNotation,
    OneEulerFactor,
    AnalyticContinuation,
    OrderOfZero,
    AtTheCenter,
    RankEquality,
    ReadingTheStatement,
    PartThree,
    SharedValues,
    FixedPoints,
    OneCondition,
    SlidingIntervals,
    MovingLines,
    TwoBounds,
    TheAverage,
    HiddenPoint,
    AreasRevisited,
    LastTriangle,
]
