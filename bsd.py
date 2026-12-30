"""The Birch and Swinnerton-Dyer conjecture. Render with ManimGL 1.6.1.

Run from this directory, e.g.:
    manimgl bsd.py RationalCoordinates -w --hd --frame_rate 30
    manimgl bsd.py -aw -r 1920x1080 --frame_rate 30
    manimgl bsd.py -asw -r 3840x2160

SCENES_IN_ORDER gives the main cut. Render at 30 fps for the timed
sequences. Extend the remaining holds to fit the voice track.

Use the single Google Docs recording tab for all narration. When a scene
changes, refresh its render and matching script stills. When the script or
timing changes, rebuild the captions, review, excerpts and production bundle.
Run bsd_sync.py on a fresh script export before sharing the cut.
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
    """A geometric riddle, an experiment and the coordinates of the fixed point."""

    def construct(self):
        frame = 0
        extra = 0

        def to(seconds, *animations, **kwargs):
            """Lock all beats to the 30 fps narration guide."""
            nonlocal frame
            end = round(30 * (seconds + extra))
            assert end > frame
            length = (end - frame - 1e-6) / 30
            frame = end
            if animations:
                self.play(*animations, run_time=length, **kwargs)
            else:
                self.wait(length)

        def loc(x, y):
            return pt(-0.48 + 2.45 * x, 1.10 * y)

        base = "#666D79"
        horizontal = Line(loc(-2.35, 0), loc(2.72, 0))
        vertical = Line(loc(0, -3.03), loc(0, 3.03))
        axes = VGroup(horizontal, vertical).set_stroke(base, 1.7)
        curve, oval = real_example(1, loc)
        curve.set_stroke(width=4.8)
        a, b = 9 / 4, 19 / 8
        assert b**2 == a**3 - 3 * a + 1
        P = loc(a, b)

        def positions(t):
            """Q, the third intersection, and P + Q on the actual cubic."""
            x, y = oval(t)
            slope = (b - y) / (a - x)
            u = slope**2 - a - x
            v = b + slope * (u - a)
            return loc(x, y), loc(u, v), loc(u, -v)

        def ends(hit):
            d = (P - hit) / np.linalg.norm(P - hit)
            return P + 0.58 * d, hit - 0.58 * d

        def ripple(point, color, size=0.43):
            ring = Circle(radius=0.135).move_to(point)
            ring.set_stroke(color, 4).set_fill(opacity=0)

            def expand(mob, alpha):
                mob.set_width(2 * (0.135 + (size - 0.135) * alpha))
                mob.set_stroke(opacity=1 - alpha)

            return UpdateFromAlphaFunc(ring, expand, rate_func=rush_from, remover=True)

        def sweep(A, B, color, width=6):
            """The bright portion of a straightedge travels from A to B."""
            line = Line(A, B).set_stroke(color, width)

            def push(mob, alpha):
                x = max(0.0, 1.4 * alpha - 0.4)
                y = min(1.0, 1.4 * alpha + 1e-6)
                mob.set_points_as_corners([interpolate(A, B, x), interpolate(A, B, y)])

            return UpdateFromAlphaFunc(line, push, remover=True, rate_func=smooth)

        start, pose, guess = -2.25, 2.95, 1.735
        Q, H, S = positions(pose)
        p = Dot(P, radius=0.125, color=A_YELLOW)
        q = Dot(positions(-3.6)[0], radius=0.125, color=A_PINK)
        hit = Dot(H, radius=0.094, color=WHITE)
        s = Dot(positions(start)[2], radius=0.125, color=A_GREEN)
        line = Line(*ends(H)).set_stroke(WHITE, 2.9)
        mirror = Line(H, S).set_stroke(A_GREEN, 2.5, opacity=0.86)
        pl = eq("P", color=A_YELLOW).next_to(p, UL, buff=0.13)
        ql = eq("Q", color=A_PINK).next_to(Q, UP, buff=0.32).shift(RIGHT * 0.38)
        sl = eq("P+Q", color=A_GREEN).next_to(S, UP, buff=0.31)

        # A fixed anchor. The two moving dots leave only a short memory of their motion.
        self.add(axes, curve.copy().set_stroke(opacity=0.17))
        to(1.63, *(ShowCreation(c) for c in curve), rate_func=smooth)
        self.clear()
        self.add(axes, curve)
        to(2.22)
        to(2.78, GrowFromCenter(p), rate_func=rush_from)
        to(3.44, ripple(P, A_YELLOW))
        to(4.47)
        to(4.98, GrowFromCenter(q), rate_func=rush_from)
        to(5.58, ripple(q.get_center(), A_PINK))
        to(
            7.13,
            UpdateFromAlphaFunc(
                q, lambda m, k: m.move_to(positions(interpolate(-3.6, start, k))[0])
            ),
        )
        to(7.62)
        to(8.12, GrowFromCenter(s), rate_func=rush_from)
        to(8.76, ripple(s.get_center(), A_GREEN))
        to(9.50)

        def path_at(t):
            # Short acceleration and braking leave a useful interval at constant speed.
            t = np.clip(t, 0, 1)
            r = 0.18
            f = (
                t * t / (2 * r)
                if t < r
                else t - r / 2
                if t < 1 - r
                else 1 - r - (1 - t) ** 2 / (2 * r)
            )
            return positions(interpolate(start, pose, f / (1 - r)))

        tails = VGroup(VMobject(), VMobject())
        moving = VGroup(tails, q, s)

        def orbit(g, alpha):
            qq, _, ss = path_at(alpha)
            g[1].move_to(qq)
            g[2].move_to(ss)
            recent = [path_at(z) for z in np.linspace(alpha - 0.097, alpha, 21)]
            for tail, i, color in zip(g[0], [0, 2], [A_PINK, A_GREEN]):
                points = [v[i] for v in recent]
                tail.set_points_as_corners(points)
                tail.set_stroke(
                    color,
                    width=list(np.linspace(0.15, 15, 41)),
                    opacity=min(1, np.linalg.norm(points[0] - points[-1]) * 7),
                )

        to(13.63, UpdateFromAlphaFunc(moving, orbit), rate_func=linear)
        self.remove(moving)
        self.add(q, s)
        to(14.16)
        to(14.88, FadeOut(s))
        to(15.49)
        to(16.13, FadeIn(pl, shift=0.12 * UP), ripple(P, A_YELLOW))
        to(16.47)
        to(17.10, FadeIn(ql, shift=0.12 * UP), ripple(Q, A_PINK))
        to(17.53)

        # First encounter with the third intersection.
        self.add(line, p, q)
        to(19.97, ShowCreation(line), rate_func=smooth)
        to(20.39)
        to(21.05, GrowFromCenter(hit), ripple(H, WHITE))
        to(22.47)

        # Try using the intersection itself. Retrace precisely the same straightedge.
        to(
            23.6,
            line.animate.set_stroke(opacity=0.27),
            hit.animate.set_color(A_GREEN).scale(1.33),
            ripple(H, A_GREEN, 0.52),
        )
        to(25.4)
        to(
            26.23,
            q.animate.set_opacity(0.25),
            ql.animate.set_opacity(0.25),
            ripple(P, A_YELLOW),
        )
        retrace = Line(H, P).set_stroke(A_YELLOW, 3.3)
        self.add(retrace, p, hit, q)
        to(28.3, ShowCreation(retrace))
        to(28.63)
        to(29.39, sweep(H, Q, WHITE, 7))
        to(30.14, q.animate.set_opacity(1), ql.animate.set_opacity(1), ripple(Q, A_PINK, 0.53))
        to(31.07)
        to(
            31.95,
            FadeOut(retrace),
            line.animate.set_stroke(opacity=1),
            hit.animate.set_color(WHITE).scale(1 / 1.33),
        )
        to(32.81, horizontal.animate.set_stroke("#c2c8d2", 2.7))
        to(33.05)

        def reflect(t, end, with_marks=False):
            _, h, result = positions(t)
            mirror.set_points_as_corners([h, result])
            s.move_to(h)
            self.add(mirror, hit, s, p, q)
            to(end, ShowCreation(mirror), s.animate.move_to(result), rate_func=smooth)
            marks = VGroup()
            if with_marks:
                for middle in [interpolate(h, result, k) for k in (0.25, 0.75)]:
                    d = 0.104 * RIGHT + 0.045 * UP
                    marks.add(Line(middle - d, middle + d).set_stroke(A_GREEN, 3.7))
            return marks

        marks = reflect(pose, 34.54, True)
        to(35.22, FadeIn(marks), ripple(S, A_GREEN))
        to(35.55)
        to(36.37, FadeIn(sl, shift=0.12 * UP))
        to(37.73)

        # This is a real prediction interval. The construction now crosses the axis.
        to(38.47, *(FadeOut(obj) for obj in [s, mirror, marks, pl, ql, sl]))
        to(38.91, ripple(Q, A_PINK))

        def turn(t0, t1, live):
            group = VGroup(line, hit, q, p)
            if live:
                group.add(mirror, s)

            def drag(g, alpha):
                qq, hh, ss = positions(interpolate(t0, t1, alpha))
                g[0].set_points_as_corners(ends(hh))
                g[1].move_to(hh)
                g[2].move_to(qq)
                if live:
                    g[4].set_points_as_corners([hh, ss + 1e-7 * UP])
                    g[5].move_to(ss)

            return group, UpdateFromAlphaFunc(group, drag)

        group, drag = turn(pose, guess, False)
        to(40.72, drag)
        self.remove(group)
        self.add(*group)
        to(42.85)
        reflect(guess, 43.66)
        to(44.17, ripple(positions(guess)[2], A_GREEN))
        # Run the very same experiment again, now using the reflection.
        # Q stays pink, so the viewer can see that we escaped the cycle.
        old_q, old_hit, green = positions(guess)
        snd_x = (green[0] + 0.48) / 2.45
        snd_y = green[1] / 1.10
        m = (b - snd_y) / (a - snd_x)
        u = m * m - a - snd_x
        v = b + m * (u - a)
        new_hit = loc(u, v)
        answer = loc(u, -v)
        assert abs(u**3 - 3 * u + 1 - v**2) < 1e-10
        path = Line(*ends(green)).set_stroke(WHITE, 3.0)
        white = Dot(new_hit, radius=0.093, color=WHITE)
        link = Line(new_hit, answer).set_stroke(A_LAVENDER, 2.6)
        new = Dot(new_hit, radius=0.127, color=A_LAVENDER)
        to(44.9, FadeOut(mirror), FadeOut(line), FadeOut(hit))
        to(45.62, ripple(P, A_YELLOW), ripple(green, A_GREEN))
        self.add(path, q, s, p)
        to(47.25, ShowCreation(path), rate_func=smooth)
        to(47.91, ripple(old_q, A_PINK))
        to(48.22)
        to(48.89, GrowFromCenter(white), ripple(new_hit, WHITE))
        self.add(link, white, new)
        to(49.72, ShowCreation(link), new.animate.move_to(answer))
        to(50.42, ripple(answer, A_LAVENDER))
        to(50.93)

        # The rest of the sequence keeps the original point and both axes.
        extra = 5
        to(
            46.83,
            *(FadeOut(obj) for obj in [q, s, white, link, path, new]),
            horizontal.animate.set_stroke(base, 1.7),
        )
        equation = eq("y^2=x^3-3x+1", -2.8, -2.90, scale=1.08)
        to(48.57, Write(equation))
        to(48.86)
        to(49.48, ripple(P, A_YELLOW), curve.animate.set_stroke(opacity=0.48))
        X, Y = loc(a, 0), loc(0, b)
        dx, dy = (
            DashedLine(P, end, dash_length=0.095, positive_space_ratio=0.59).set_stroke(
                A_YELLOW, 2.45, opacity=0.9
            )
            for end in (X, Y)
        )
        self.add(dx, p)
        to(50.38, ShowCreation(dx))
        to(51.19, ShowCreation(dy))

        def ticks(axis, divisions, count, only_units=False):
            points = VGroup()
            for i in range(1, count + 1):
                major = i % divisions == 0
                if only_units != major:
                    continue
                pos = loc(i / divisions, 0) if axis == 0 else loc(0, i / divisions)
                normal = [UP, RIGHT][axis]
                size = (0.11 if major else 0.054) * normal
                points.add(
                    Line(pos - size, pos + size).set_stroke(
                        "#ffffff" if major else "#b1b7c3", 2.8 if major else 1.9
                    )
                )
            return points

        units = VGroup(ticks(0, 4, 10, True), ticks(1, 8, 21, True))
        unitlabels = VGroup(
            eq("1", scale=0.63).next_to(loc(1, 0), DOWN, buff=0.24),
            eq("2", scale=0.63).next_to(loc(2, 0), DOWN, buff=0.24),
            eq("2", scale=0.63).next_to(loc(0, 2), RIGHT, buff=0.24),
        )
        to(51.85, FadeIn(units), FadeIn(unitlabels))
        to(52.17)
        xf = eq(r"\frac{9}{4}", scale=0.88, color=A_YELLOW).next_to(X, DOWN, buff=0.22)
        yf = eq(r"\frac{19}{8}", scale=0.88, color=A_YELLOW).next_to(Y, LEFT, buff=0.23)
        for axis, div, last, spot, label, time in (
            (0, 4, 10, X, xf, 52.96),
            (1, 8, 21, Y, yf, 54.02),
        ):
            small = ticks(axis, div, last)
            to(time, LaggedStartMap(FadeIn, small, lag_ratio=0.13))
            step = Line(loc(2, 0) if axis == 0 else loc(0, 2), spot)
            step.set_stroke(A_YELLOW, 4.1)
            to(
                time + 0.53,
                ShowCreation(step),
                GrowFromCenter(Dot(spot, color=A_YELLOW, radius=0.068)),
                FadeIn(label),
                ripple(spot, A_YELLOW, 0.30),
            )
        to(56.73)
        self.add(horizontal, vertical)
        rest = Group(*[m for m in self.mobjects if m is not horizontal and m is not vertical])
        to(57.2, FadeOut(rest))


def play_until(scene, offset):
    """Time relative to the first frame of the full opening."""
    frame = round(30 * offset)

    def to(end_seconds, *animations, **kwargs):
        nonlocal frame
        end = round(30 * end_seconds)
        assert end > frame
        length = (end - frame - 1e-6) / 30
        frame = end
        if animations:
            scene.play(*animations, run_time=length, **kwargs)
        else:
            scene.wait(length)

    return to


def hint():
    tri = triangle(-1.365, -1.82, 3.64, 2.73, A_YELLOW)
    labs = lengths(tri, ("4", "3", "5"), 0.94)
    return tri, labs


class WhichCurve(Scene):
    """What is the same in these two drawings, and what changes?"""

    def construct(self):
        to = play_until(self, 57.2)
        old = VGroup(
            Line(pt(-6.2375, 0), pt(6.184, 0)), Line(pt(-0.48, -3.333), pt(-0.48, 3.333))
        ).set_stroke("#666D79", 1.7)

        def xy(x, y, center=0):
            return pt(center - 0.82 + 1.56 * x, 0.90 * y)

        def drawing(color):
            axes = VGroup(
                Line(xy(-1.40, 0), xy(2.46, 0)), Line(xy(0, -2.47), xy(0, 2.47))
            ).set_stroke("#707884", 1.8)

            # Normalize each drawing by its own x and y scales.
            def ov(t):
                u = -0.5 - 0.5 * np.cos(t)
                return xy(u, 0.5 * np.sin(t) * np.sqrt(1 - u))

            def tail(t):
                u = 1 + t * t
                return xy(u, t * np.sqrt(u * (u + 1)))

            shape = VGroup(
                *[
                    VMobject().set_points_as_corners([f(t) for t in ts])
                    for f, ts in (
                        (ov, np.linspace(0, TAU, 251)),
                        (tail, np.linspace(-1.055, 1.055, 211)),
                    )
                ]
            )
            return VGroup(axes, shape.set_stroke(color, 4.35))

        left, right = drawing(A_PINK), drawing(A_AQUA)
        self.add(old)
        to(57.99, Transform(old, left[0]))
        to(59.03, *(ShowCreation(m) for m in left[1]))
        self.clear()
        self.add(left, right)
        # The diagrams literally sit on top of each other before separating.
        offsets = [-3.52, 3.52]
        to(60.64, left.animate.shift(LEFT * 3.52), right.animate.shift(RIGHT * 3.52))
        to(61.57)
        titles = VGroup(
            eq("y^2=x^3-x", -3.52, 3.12, 1.16, A_PINK),
            eq("y^2=x^3-36x", 3.52, 3.12, 1.16, A_AQUA),
        )
        to(62.98, *(Write(title) for title in titles))
        bars = VGroup()
        for title, width in zip(titles, [0.84, 1.41]):
            end = title.get_corner(DR) + 0.17 * DOWN
            bars.add(Line(end - width * RIGHT, end).set_stroke(A_YELLOW, 3.1))
        to(63.49)
        to(64.27, ShowCreation(bars[0]))
        to(65.34, ShowCreation(bars[1]))

        # The scale change is visible in two different rulers for the same interval.
        rulers = VGroup()
        for off, n in zip(offsets, (1, 6)):
            ticks = VGroup()
            for i in range(-n, n + 1):
                length = 0.108 if i % n == 0 else 0.065
                tick = Line(xy(i / n, 0, off) - length * UP, xy(i / n, 0, off) + length * UP)
                ticks.add(tick.set_stroke(WHITE, 2.4 if i % n == 0 else 1.6))
            rulers.add(ticks)
        to(
            66.4,
            LaggedStartMap(FadeIn, rulers[0], lag_ratio=0.15),
            LaggedStartMap(FadeIn, rulers[1], lag_ratio=0.09),
        )
        to(67.4, FadeOut(bars))
        to(68.12)

        bands = VGroup(*(Line(xy(-1.40, 0, off), xy(2.46, 0, off)) for off in offsets))
        bands.set_stroke(A_YELLOW, 3.4)
        to(69.35, *(ShowCreation(band) for band in bands))
        dots, nums = VGroup(), VGroup()
        for t, shift in [(-1, 0.40 * LEFT), (0, 0.30 * RIGHT), (1, 0.25 * LEFT)]:
            pair, labels = VGroup(), VGroup()
            for off, n in zip(offsets, (1, 6)):
                v = xy(t, 0, off)
                pair.add(Dot(v, radius=0.105, color=A_YELLOW))
                labels.add(
                    eq(str(t * n), scale=0.80, color=A_YELLOW)
                    .next_to(v, DOWN, buff=0.26)
                    .shift(shift)
                )
            dots.add(pair)
            nums.add(labels)
        to(69.86, bands.animate.set_stroke(width=2, opacity=0.45))
        for dotpair, numbers, moment in zip(dots, nums, (70.78, 71.83, 72.88)):
            to(
                moment,
                *(GrowFromCenter(dot) for dot in dotpair),
                FadeIn(numbers, shift=0.13 * UP),
            )
        to(73.56, FadeOut(bands), FadeOut(rulers))
        to(75.32)
        to(
            76.53,
            *(dot.animate.scale(1.42) for pair in dots for dot in pair),
            rate_func=there_and_back,
        )
        to(77.03)

        # The same two screen positions need not have the same arithmetic.
        # At these positions the left y is sqrt(6)/4, the right y is 9.
        probes = VGroup(
            *(Circle(radius=0.126).set_stroke(WHITE, 2.7).set_fill(BLACK, 1) for _ in offsets)
        )

        def compare(mob, alpha):
            t = interpolate(0, PI / 2, alpha)
            u = -0.5 - 0.5 * np.cos(t)
            for marker, off in zip(mob, offsets):
                marker.move_to(xy(u, 0.5 * np.sin(t) * np.sqrt(1 - u), off))
                marker.set_opacity(min(1, 6 * alpha))

        to(79.38, UpdateFromAlphaFunc(probes, compare))
        stems = VGroup(
            *(
                DashedLine(
                    xy(-0.5, 0, off), marker.get_center(), dash_length=0.065
                ).set_stroke(WHITE, 1.75)
                for off, marker in zip(offsets, probes)
            )
        )
        self.add(stems, probes)
        to(80.21, *(ShowCreation(stem) for stem in stems))
        questions = VGroup(*(eq("?", scale=0.88).next_to(m, UP, buff=0.17) for m in probes))
        to(80.91, FadeIn(questions, shift=0.10 * UP))
        to(83.79)
        to(
            84.35,
            FadeOut(questions),
            FadeOut(probes),
            FadeOut(stems),
            FadeOut(dots),
            FadeOut(nums),
            FadeOut(titles),
        )
        # Make room for the hint. Stroke-only fades keep the open branches open.
        to(
            85.18,
            left.animate.scale(0.70).shift(LEFT * 0.96).set_stroke(opacity=0.31),
            right.animate.scale(0.70).shift(RIGHT * 0.96).set_stroke(opacity=0.31),
        )
        tri, labels = hint()
        to(86.24, ShowCreation(tri[0]), FadeIn(tri[1]))
        for lab, moment in zip((labels[1], labels[0], labels[2]), (86.87, 87.53, 88.19)):
            to(moment, FadeIn(lab))
        to(89.19)
        to(89 + 28 / 30, FadeOut(left), FadeOut(right))


class AComputerAtBothEnds(Scene):
    """Keep an exact record of the solutions on every grid."""

    def construct(self):
        to = play_until(self, 89 + 28 / 30)
        tri, labs = hint()
        self.add(tri, labs)
        other = tri.copy().set_color(A_AQUA)
        to(90.34, FadeOut(labs))
        to(91.49, Rotate(other, PI, about_point=ORIGIN))
        unit = 0.91
        rectangle = VGroup(
            *(Line(pt(x * unit, -1.82), pt(x * unit, 1.82)) for x in [-1.5, -0.5, 0.5, 1.5]),
            *(Line(pt(-1.365, y * unit), pt(1.365, y * unit)) for y in [-2, -1, 0, 1, 2]),
        ).set_stroke("#b6bfcb", 2.1, opacity=0.80)
        to(92.31, *(ShowCreation(ln) for ln in rectangle), FadeIn(labs[0]), FadeIn(labs[1]))
        to(93.17)

        # The corners of the 3 by 4 rectangle yield four columns of five.
        center = pt(-3.72, -0.12)
        side = 4.12
        g, pos = residue_grid(5, center, side)
        initial = VGroup(
            *[g[0][2 * i] for i in range(4)], *[g[0][2 * i + 1] for i in range(5)]
        )
        to(
            94.62,
            Transform(rectangle, initial),
            FadeOut(tri),
            FadeOut(other),
            FadeOut(labs[0]),
            FadeOut(labs[1]),
        )
        self.clear()
        self.add(initial)
        to(95.61, ShowCreation(g[0][8]), LaggedStartMap(FadeIn, g[1], lag_ratio=0.033))
        self.clear()
        self.add(g)
        year = words("1960s", y=3.13, scale=1.29, color=A_YELLOW)
        to(96.75, Write(year))
        lo, hi = pos(0, 0), pos(4, 0)
        measure = VGroup(
            Line(lo + DOWN * 0.29, hi + DOWN * 0.29),
            *[Line(v + DOWN * 0.19, v + DOWN * 0.39) for v in (lo, hi)],
        )
        measure.set_stroke("#b9c3c8", 2)
        prime = eq("5", center[0], -2.98, 1.12)
        to(97.15)
        to(98.19, ShowCreation(measure), FadeIn(prime))
        to(98.96)

        # The sweep leaves exactly the affine points behind. O lives off the grid.
        def solutions(p, at):
            coords = [
                (x, y)
                for x in range(p)
                for y in range(p)
                if (y * y - x * x * x + 36 * x) % p == 0
            ]
            assert len(coords) + 1 == {5: 8, 7: 8, 11: 12, 13: 20}[p]
            return VGroup(
                *(Dot(at(x, y), radius=min(0.135, 1.28 / p), color=A_AQUA) for x, y in coords)
            ), coords

        def scan(p, at, end):
            selected, coords = solutions(p, at)
            bar = Line(at(0, 0) + 0.16 * DOWN, at(0, p - 1) + 0.16 * UP).set_stroke(A_AQUA, 2)
            ghosts = VGroup(bar, selected)
            pitch = side / (p - 1)

            def reveal(mob, progress):
                x = interpolate(-0.46, p - 0.54, progress)
                mob[0].set_x(at(x, 0)[0])
                mob[0].set_stroke(opacity=min(0.76, 13 * progress, 13 * (1 - progress)))
                for d, (i, j) in zip(mob[1], coords):
                    k = np.clip((x - i + 0.13) / 0.55, 0, 1)
                    d.set_width(2 * min(0.135, 1.28 / p) * (0.02 + 0.98 * k))
                    d.set_opacity(k)

            to(end, UpdateFromAlphaFunc(ghosts, reveal), rate_func=linear)
            self.remove(ghosts)
            self.add(selected)
            return selected

        affine = scan(5, pos, 102.06)
        extra = Dot(pt(-0.96, 1.94), radius=0.116, color=A_YELLOW)
        extra_label = eq(r"\mathcal O", -0.96, 2.36, 0.74, A_YELLOW)
        to(102.42)
        to(103.29, GrowFromCenter(extra), FadeIn(extra_label))
        to(104.18)
        centers = [0.54, 2.13, 3.72, 5.31]
        rule = Line(pt(-0.19, 0.69), pt(6.04, 0.69)).set_stroke("#bec7d0", 1.9)
        to(
            105.49,
            Transform(prime, eq("5", centers[0], 1.29, 1.05), path_arc=PI / 2),
            ShowCreation(rule),
            FadeOut(measure),
        )

        def count_into(i, dots, finish, print_at):
            # Each little bead is the image of exactly one point.
            source = [*dots, extra]
            flights = []
            for j, dot in enumerate(source):
                u, v = j % 4, j // 4
                dest = Dot(
                    pt(centers[i] + (u - 1.5) * 0.267, -0.64 - 0.29 * v),
                    radius=0.092,
                    color=dot.get_color(),
                )
                flights.append(TransformFromCopy(dot, dest, path_arc=-PI / 6))
            to(finish, LaggedStart(*flights, lag_ratio=0.55 / len(source)))
            total = eq(str(len(source)), centers[i], 0.13, 1.12, A_AQUA)
            to(print_at, FadeIn(total, shift=0.1 * UP))

        count_into(0, affine, 106.91, 107.44)
        for i, p, change, scanned, stacked, printed in [
            (1, 7, 108.15, 109.34, 110.37, 110.86),
            (2, 11, 112.04, 112.88, 113.69, 114.03),
            (3, 13, 114.64, 115.46, 116.36, 116.76),
        ]:
            new, pos = residue_grid(p, center, side)
            heading = eq(str(p), centers[i], 1.29, 1.05)
            to(change, FadeOut(affine), FadeOut(g), FadeIn(new), FadeIn(heading))
            g = new
            affine = scan(p, pos, scanned)
            count_into(i, affine, stacked, printed)
            if i == 1:
                to(111.42)
        to(118.20)

        self.reveal_statement()

    def reveal_statement(self):
        """Hold the counts in place until the historical question takes over."""
        to = play_until(self, 118.20)
        previous = Group(*self.mobjects)
        heading = words("Birch and Swinnerton-Dyer conjecture", y=1.22, scale=1.24)
        year = words("2000", y=3.13, scale=1.29, color=A_YELLOW)
        clay = words("Clay Mathematics Institute", y=-1.88, scale=1.02)
        prize = eq(r"\$1{,}000{,}000", y=-0.36, scale=2.05, color=A_GREEN)
        to(119.27, FadeOut(previous), FadeIn(year))
        to(120.91, Write(clay))
        to(122.33, Write(prize))
        to(124.58, Write(heading))
        to(125.38)

        # The conjecture's name moves onto the paper. Give the byline its own beat.
        first = words("On the Birch and Swinnerton-Dyer Conjecture", y=1.70, scale=1.07)
        second = words(r"for elliptic curves over $\mathbb Q$", y=1.04, scale=1.07)
        stamp = words("19 December 2026", y=3.13, scale=1.03, color=A_YELLOW)
        to(
            126.83,
            FadeOut(clay),
            FadeOut(prize),
            Transform(year, stamp),
            ReplacementTransform(heading, first),
        )
        to(127.84, FadeIn(second))
        # The final page number is the only detail we need from the stack.
        pages = VGroup(
            *(
                Rectangle(width=3.5, height=1.28, stroke_width=1.6)
                .set_stroke(A_GREY, opacity=0.54)
                .set_fill(BLACK, 1)
                .move_to(pt(-0.32 + 0.054 * j, -2.6 + 0.048 * j))
                for j in range(13)
            )
        )
        page = eq("896", 0.328, -2.024, 0.9)
        to(129.54, LaggedStartMap(FadeIn, pages, lag_ratio=0.18))
        to(130.14, FadeIn(page))
        to(130.59)
        author = words("OpenAI", y=-0.25, scale=1.33, color=A_AQUA)
        to(132.54, Write(author))
        to(133.12)
        to(134.14, ShowPassingFlash(Underline(author, color=A_AQUA), time_width=0.6))
        to(135.32)

        left = words("1960s", -3.34, 2.50, 1.07, A_YELLOW)
        right = words("2026", 3.34, 2.50, 1.07, A_YELLOW)
        to(
            137.48,
            *(FadeOut(o) for o in (pages, page, first, second)),
            author.animate.scale(0.86).move_to(pt(3.34, 1.18)),
            ReplacementTransform(year, right),
        )
        small, loc = residue_grid(5, pt(-3.34, 0.10), 2.54)
        hits = finite_points(6, 5, loc, A_AQUA, 0.097)
        top = Dot(pt(-1.66, 1.37), radius=0.093, color=A_YELLOW)
        to(138.77, FadeIn(left), FadeIn(small))
        to(140.33, LaggedStartMap(GrowFromCenter, hits, lag_ratio=0.14), GrowFromCenter(top))
        total = eq("8", -3.34, -2.12, 1.15, A_AQUA)
        to(141.61, TransformFromCopy(VGroup(hits, top), total))
        to(142.33)
        # The same numerical experiment on the left and the statement on the right.
        lhs = eq(r"\operatorname{rank} E(\mathbb Q)", color=A_YELLOW)
        equals = eq("=")
        rhs = eq(r"\operatorname{ord}_{s=1} L(E,s)", color=A_AQUA)
        identity = VGroup(lhs, equals, rhs).arrange(RIGHT, buff=0.25).scale(0.82)
        identity.move_to(pt(3.34, -0.41))
        to(144.91, Write(identity))
        to(146.22)
        to(
            148.11,
            *(FadeOut(o) for o in (left, right, small, hits, top, total, author)),
            identity.animate.scale(1.70).move_to(pt(0, 1.00)),
        )
        to(149.1)
        title = words("Birch and Swinnerton-Dyer conjecture", y=3.05, scale=1.09)
        to(151.53, Write(title))
        to(152.66)
        to(154.03, rhs.animate.set_opacity(0.33))
        to(155.7)
        to(156.87, rhs.animate.set_opacity(1), lhs.animate.set_opacity(0.33))
        to(158.44)
        to(159.49, lhs.animate.set_opacity(1))
        x1, x2 = lhs.get_x(), rhs.get_x()
        pair = eq(r"\left(\frac94,\frac{19}8\right)", x1, -1.75, 1.29, A_YELLOW)
        primes = VGroup(
            *(eq(n, scale=1.07, color=A_AQUA) for n in ["5,", "7,", "11,", "13,", r"\ldots"])
        )
        primes.arrange(RIGHT, buff=0.19).move_to(pt(x2, -1.75))
        leftline = Line(pt(x1, 0.10), pt(x1, -0.74)).set_stroke(A_YELLOW, 2.0)
        rightline = Line(pt(x2, 0.10), pt(x2, -0.74)).set_stroke(A_AQUA, 2.0)
        to(160.61, ShowCreation(leftline))
        to(162.18, FadeIn(pair, shift=0.23 * DOWN))
        to(163.21, ShowCreation(rightline))
        to(165.15, LaggedStartMap(FadeIn, primes, lag_ratio=0.24))
        to(166 + 10 / 30)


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
    CONFIG = {"n": 1, "title": "Rational points", "title_color": A_AQUA}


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
    """The twelve cells keep their areas as the long sides converge."""

    def construct(self):
        small = triangle(-5.44, 0.19, 2.8, 2.1, A_AQUA)
        given = lengths(small, ("4", "3", "5"), 0.92)
        self.add(small, given)
        self.play(Write(eq(r"\frac12\cdot3\cdot4=6", 0.48, 1.9, 1.17, A_AQUA)))
        tri = small.copy()
        self.play(tri.animate.shift(3.56 * DOWN).set_color(A_GREEN), run_time=1)
        o = pt(-5.44, -3.37)

        # Every cell changes shape, but its area stays fixed throughout.
        def mesh(w, h):
            lines = VGroup()
            for i in range(4):
                p = o + w * i / 3 * RIGHT
                lines.add(Line(p, p + h * UP))
            for j in range(5):
                p = o + h * j / 4 * UP
                lines.add(Line(p, p + w * RIGHT))
            return lines.set_stroke(A_GREY, 1.8, opacity=0.58)

        lattice = mesh(2.1, 2.8)
        self.play(ShowCreation(lattice), run_time=0.7)
        self.add(tri)
        shape = VGroup(lattice, tri)

        def stretch(m, t):
            h = 2.8 * (0.49 / 2.8) ** t
            w = 5.88 / h
            m[0].become(mesh(w, h))
            m[1].become(triangle(o[0], o[1], h, w, A_GREEN))

        self.play(UpdateFromAlphaFunc(shape, stretch), run_time=3.4)
        self.wait(0.5)
        self.play(FadeOut(lattice), tri.animate.shift(1.62 * UP))
        sides = lengths(tri, (r"\frac7{10}", r"\frac{120}7", r"\frac{1201}{70}"), 0.94)
        sides[2].shift(1.46 * LEFT + 0.25 * UP)
        sides[2].set_color(A_PINK)
        self.play(Write(sides[:2]))
        self.wait(0.8)
        self.play(Write(sides[2]))
        self.wait(0.8)

        # Move an exact copy of the hypotenuse onto the base. At HD their
        # endpoints differ by only 1.35 pixels. Enlarge just this final gap.
        lower, tip, upper = tri[0].get_vertices()[:3]
        base = Line(lower, tip, stroke_width=5, color=A_GREEN)
        hyp = Line(upper, tip, stroke_width=5, color=A_PINK)
        rewritten = eq(r"\frac{1200}{70}", scale=0.94, color=A_GREEN).move_to(sides[1])
        self.play(ShowCreation(hyp), ShowCreation(base),
                  ReplacementTransform(sides[1], rewritten))
        aligned = hyp.copy()
        self.add(aligned)
        self.play(aligned.animate.shift(lower - upper))
        self.play(Rotate(aligned, np.arctan2(0.49, 12), about_point=lower),
                  run_time=0.85)
        self.play(Flash(tip, color=A_YELLOW, flash_radius=0.35), FadeOut(aligned),
                  run_time=0.65)
        enlarged = Line(pt(3.42, 0.58), pt(5.96, 0.58), stroke_width=5, color=A_YELLOW)
        ends = enlarged.get_start_and_end()
        guide = VGroup(*[
            DashedLine(a, b, color=A_GREY, stroke_width=1.8, dash_length=0.072)
            for a, b in zip((tip, aligned.get_end()), ends)
        ])
        caps = VGroup(*[
            Line(p + DOWN*0.15, p + UP*0.15, color=c, stroke_width=5)
            for p, c in zip(ends, (A_GREEN, A_PINK))
        ])
        self.play(ShowCreation(guide), ShowCreation(enlarged), FadeIn(caps))
        self.play(Write(eq(r"\frac1{70}", 4.69, 1.36, 1, A_YELLOW)))
        self.wait(1.5)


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

        # Let the coefficients of the two curves tell us which length to build.
        def formula(coefficient, y, color):
            terms = VGroup(
                eq("y^2=x^3-", scale=1.19), eq(coefficient, scale=1.19), eq("x", scale=1.19)
            )
            terms.set_color(color)
            return terms.arrange(RIGHT, buff=0.11).move_to(pt(0, y))

        one = eq("y^2=x^3-x", 0, 1.05, 1.19, A_PINK)
        six = eq("y^2=x^3-36x", 0, -1.05, 1.19, A_AQUA)
        first, second = formula("1^2", 1.05, A_PINK), formula("6^2", -1.05, A_AQUA)
        self.play(Write(one), run_time=1.1)
        self.play(Write(six), run_time=1)
        self.play(
            ReplacementTransform(one, first), ReplacementTransform(six, second), run_time=0.9
        )
        for expr in (first, second):
            expr[1].shift(0.06 * UP)
        self.play(*(Indicate(expr[1], color=A_YELLOW) for expr in (first, second)), run_time=1)
        common = formula("n^2", 2.30, WHITE)
        common[1].set_color(A_YELLOW)
        self.play(ReplacementTransform(first, common), FadeOut(second), run_time=1)
        self.play(
            common.animate.scale(0.92).move_to(pt(3.65, 2.32)), FadeIn(original), run_time=1
        )

        self.play(Write(VGroup(a, b, c)))
        area = eq(r"n=\frac{ab}{2}", 3.65, 2.32, 1.3)
        self.play(ReplacementTransform(common, area), run_time=1)
        self.play(Indicate(b, color=A_YELLOW, scale_factor=1.5), run_time=1)
        unknown = eq(r"b\,\cdot\,?=n", 3.65, 0.66, 1.12, A_YELLOW)
        self.play(FadeIn(unknown), run_time=0.7)
        self.wait(1)
        factor = eq(r"\times\,\frac{a}2", -3.65, 1.47, 1.22, A_YELLOW)
        self.play(Write(factor), FadeOut(unknown), run_time=1)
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
    """A diameter piece gives x. Its product with the original leg gives y."""

    def construct(self):
        arc, tri, labels, x, z = diameter_parts()
        diff = eq("x-z=a^2", 3.63, 1.69, 1.25, A_AQUA)
        product = eq("xz=n^2", 3.63, -1.54, 1.25, A_YELLOW)
        self.add(arc, tri, labels, x, z, diff, product)
        solved = eq(r"z=\frac{n^2}x", 3.63, -0.05, 1.12, A_YELLOW)
        self.play(ReplacementTransform(product, solved))
        sub = eq(r"x-\frac{n^2}x=a^2", 3.63, 1.43, 1.22)
        self.play(FadeOut(solved), ReplacementTransform(diff, sub))
        self.wait(0.55)
        hint = Underline(sub[-2:], buff=0.12, color=A_AQUA)
        self.play(ShowCreation(hint), run_time=0.7)
        self.wait(0.75)
        times = eq(r"\times\,x^2", 3.63, 0.10, 0.95, A_PINK)
        factor = eq(r"x^3-n^2x=(ax)^2", 3.63, -1.15, 1.08, A_AQUA)
        y_is = eq("y=ax", 3.63, -2.35, 1, A_YELLOW)
        self.play(FadeOut(hint), Write(times))
        self.play(TransformFromCopy(sub, factor))
        self.play(Write(y_is))
        self.wait(0.6)

        # Keep the geometric construction in view as its measurements become numbers.
        formula = eq(r"y^2=x^3-n^2x", 3.48, 2.78, 1.23, A_AQUA)
        self.play(FadeOut(sub), FadeOut(times), FadeOut(y_is),
                  ReplacementTransform(factor, formula), run_time=1.3)
        self.wait(0.5)
        centre = pt(-3.15, -0.25)
        unit = 0.42
        o, l, r, f, h = diameter_points(unit, centre)
        arc2, tri2, labels2, x2, z2 = diameter_parts(unit, centre)
        for tag, val in zip((labels2[0], labels2[1]), ("4.5", "6")):
            tag.become(eq(val, scale=0.86, color=tag.get_color()).move_to(tag))
        given = eq(r"y^2=x^3-36x", 3.48, 2.78, 1.23, A_AQUA)
        self.play(ReplacementTransform(arc, arc2), ReplacementTransform(tri, tri2),
                  ReplacementTransform(labels, labels2), ReplacementTransform(x, x2),
                  ReplacementTransform(z, z2), ReplacementTransform(formula, given),
                  run_time=1.3)
        radius = Line(l, o, color=A_GREEN, stroke_width=5)
        base = Line(o, f, color=A_AQUA, stroke_width=5)
        rad_label = eq("7.5", scale=0.86, color=A_GREEN).next_to(radius, UP, buff=0.16)
        self.play(ShowCreation(radius), ShowCreation(base), Write(rad_label))
        self.wait(0.6)
        # Draw the locus without a highlighted point. It will be located by the two rulers.
        axes, curves, _ = cubic()
        ax = axes[:2]
        ax.set_stroke(A_GREY, 1.7, opacity=0.72)
        right_panel = VGroup(ax, curves)
        right_panel.scale(0.508, about_point=ORIGIN).shift(pt(3.50, -0.62))
        self.play(ShowCreation(ax), ShowCreation(curves), run_time=1.5)
        self.wait(0.65)
        x_value = eq("x=7.5+4.5=12", -3.21, -2.17, 1, A_GREEN)
        y_value = eq(r"y=3\cdot12=36", -3.21, -3.03, 1, A_YELLOW)
        # Project the same x and y using the graph's separate display units.
        start = pt(3.50 - 1.75 * 0.508, -0.62)
        foot = start + 12 * 0.45 * 0.508 * RIGHT
        point = foot + 36 * 0.055 * 0.508 * UP
        horizontal = Line(start, foot, color=A_GREEN, stroke_width=6)
        vertical = Line(foot, point, color=A_YELLOW, stroke_width=6)
        x_tag = eq("12", scale=0.83, color=A_GREEN).next_to(foot, DOWN, buff=0.18)
        y_tag = eq("36", scale=0.83, color=A_YELLOW).next_to(vertical, RIGHT, buff=0.2)
        twelve = eq("12", scale=0.86, color=A_GREEN).move_to(x2[-1])
        self.play(ReplacementTransform(VGroup(radius, base), x2[0].copy()),
                  ReplacementTransform(x2[-1], twelve), Write(x_value))
        self.play(TransformFromCopy(x2[0], horizontal, path_arc=PI/6),
                  TransformFromCopy(twelve, x_tag), run_time=1.35)
        self.play(Write(y_value))
        self.play(ShowCreation(vertical), Write(y_tag))
        dot = Dot(point, color=A_YELLOW, radius=0.095)
        self.play(GrowFromCenter(dot), Flash(point, flash_radius=0.37, color=A_YELLOW))
        self.wait(1.5)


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
        # Q actually has rational coordinates, even in the opening secant.
        q0 = 19602 / 2209
        u = ValueTracker(q0)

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
        moving = Dot(loc(q0, height(q0)), color=A_PINK, radius=0.106)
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
        moving_x = Dot(marker(q0), color=A_PINK, radius=0.095)

        def reading():
            return marker(slope() ** 2 - 12 - u.get_value())

        last_x = Dot(reading(), color=A_GREEN, radius=0.097)
        num = eq("12", *marker(12)[:2], 0.77, A_YELLOW).shift(0.38 * DOWN)
        caption = eq(r"x", *marker(5)[:2], 0.82).shift(0.29 * LEFT)
        # Track the three roots by color. No value of x needs to be guessed.
        line_eq = eq("y=mx+b", -4.37, 1.88, 0.96)
        subst = eq("(mx+b)^2=x^3-36x", -4.38, 1.88, 0.89)
        polynomial = eq(r"x^3-m^2x^2+\cdots=0", -4.38, 1.88, 0.90)
        self.play(Write(line_eq), run_time=0.8)
        self.play(ReplacementTransform(line_eq, subst), run_time=1)
        self.play(ReplacementTransform(subst, polynomial), run_time=0.93)
        self.play(
            ShowCreation(baseline),
            Write(caption),
            TransformFromCopy(P, pinned),
            TransformFromCopy(moving, moving_x),
            TransformFromCopy(hit, last_x),
            run_time=1.2,
        )
        labels = VGroup(
            *(
                eq(f"x_{i}", scale=0.82, color=c).next_to(d, DOWN, buff=0.21)
                for i, c, d in [
                    (1, A_YELLOW, pinned),
                    (2, A_PINK, moving_x),
                    (3, A_GREEN, last_x),
                ]
            )
        )
        self.play(FadeIn(labels[0]), FadeIn(labels[1]), run_time=0.6)
        self.play(FadeIn(labels[2]), run_time=0.5)
        addends = VGroup(*(lab.copy() for lab in labels))
        total = VGroup(
            addends[0],
            eq("+", scale=0.78),
            addends[1],
            eq("+", scale=0.78),
            addends[2],
            eq("=m^2", scale=0.85),
        )
        total.arrange(RIGHT, buff=0.10).move_to(pt(-4.38, -3.21))
        self.play(
            *(TransformFromCopy(lab, dst) for lab, dst in zip(labels, addends)),
            FadeIn(total[1]),
            FadeIn(total[3]),
            FadeIn(total[5]),
            run_time=1.3,
        )
        solved = VGroup(
            eq("x_3", scale=0.83, color=A_GREEN),
            eq("=m^2-", scale=0.83),
            eq("x_1", scale=0.83, color=A_YELLOW),
            eq("-", scale=0.8),
            eq("x_2", scale=0.83, color=A_PINK),
        )
        solved.arrange(RIGHT, buff=0.1).move_to(pt(-4.38, -3.21))
        self.play(ReplacementTransform(total, solved), run_time=1)
        back = eq(r"y_3=m x_3+b", -4.38, 1.88, 0.94, A_GREEN)
        self.play(ReplacementTransform(polynomial, back), run_time=0.8)
        self.play(FadeOut(back), FadeOut(solved), FadeOut(labels), FadeIn(num), run_time=0.9)
        self.play(Indicate(P, color=A_YELLOW), run_time=0.8)
        self.play(Indicate(moving, color=A_PINK), run_time=0.8)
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
    """The difference of the diameter pieces becomes an area of 49 hundredths."""

    def construct(self):
        # Hold the height at six, just as in the original semicircle.
        origin = pt(-2.75, -0.53)
        unit = 0.46
        x = ValueTracker(12)
        six = eq("6", scale=0.94, color=A_YELLOW)

        def geometry():
            a = x.get_value()
            b = 36 / a
            rad = unit * (a + b) / 2
            l, r = origin - rad * RIGHT, origin + rad * RIGHT
            f = l + a * unit * RIGHT
            h = f + 6 * unit * UP
            return VGroup(
                Arc(start_angle=0, angle=PI, radius=rad, arc_center=origin)
                .set_stroke(A_GREY, 2.6),
                Line(l, r, color=A_GREY, stroke_width=2),
                Polygon(origin, f, h, color=A_AQUA, fill_opacity=0.23, stroke_width=3),
                Line(f, h, color=A_YELLOW, stroke_width=4),
                six.copy().next_to((f + h) / 2, RIGHT, buff=0.16),
                Dot(origin, radius=0.064),
                Line(l, f, color=A_GREEN, stroke_width=7).shift(0.58 * DOWN),
                Line(f, r, color=A_PINK, stroke_width=7).shift(0.58 * DOWN),
            )

        diagram = geometry()
        product = eq("xz=36", 3.55, 2.73, 1.18)
        initial_x = eq("x=12", 3.55, 1.45, 1.1, A_GREEN)
        initial_z = eq("z=3", 3.55, 0.2, 1.1, A_PINK)
        gap_label = eq("x-z=a^2", 3.55, -1.35, 1.13, A_AQUA)
        self.play(ShowCreation(diagram[:6]), Write(product))
        self.play(ShowCreation(diagram[6]), Write(initial_x),
                  ShowCreation(diagram[7]), Write(initial_z))
        self.play(Write(gap_label))
        self.wait(0.6)

        # Change x and z together. Keep the new z hidden until after the guess.
        self.remove(*diagram)
        self.add(diagram)
        diagram.add_updater(lambda m: m.become(geometry()))
        self.play(x.animate.set_value(6.25), FadeOut(initial_x), FadeOut(initial_z),
                  run_time=3.6)
        diagram.clear_updaters()
        xval = eq(r"x=\frac{25}4=6.25", 3.55, 1.45, 1, A_GREEN)
        self.play(Write(xval))
        self.wait(0.6)
        zval = eq(r"z=\frac{144}{25}=5.76", 3.55, 0.12, 1, A_PINK)
        self.play(Write(zval))
        self.wait(0.6)

        # The actual pink segment slides under the green one. Enlarge the excess.
        green, pink = diagram[6], diagram[7]
        slide = pink.copy().shift(green.get_start() - pink.get_start() + 0.43 * DOWN)
        self.play(TransformFromCopy(pink, slide), run_time=1.4)
        gap = Line(slide.get_end(), green.get_end() + 0.43 * DOWN,
                   color=A_AQUA, stroke_width=8)
        self.play(ShowCreation(gap), Flash(gap.get_center(), color=A_AQUA,
                                         flash_radius=0.35), run_time=0.7)
        strip = Line(pt(-5.69, -2.56), pt(0.19, -2.56), color=A_AQUA, stroke_width=8)
        self.play(
            TransformFromCopy(gap, strip),
            *[ShowCreation(DashedLine(a, b, color=A_GREY, stroke_width=1.6,
                                      dash_length=0.07))
              for a, b in zip(gap.get_start_and_end(), strip.get_start_and_end())],
            run_time=1.25,
        )
        value = eq("0.49", -2.75, -3.08, 1, A_AQUA)
        self.play(Write(value))
        area = eq("a^2=0.49", 3.55, -1.35, 1.13, A_AQUA)
        self.play(ReplacementTransform(gap_label, area))
        self.wait(0.55)

        # Each tile is one hundredth of the unit square. Count along its edge.
        cell = 0.39
        corner = pt(1.57, -2.04)
        grid = VGroup()
        for k in range(11):
            for start, direction in [(RIGHT, UP), (UP, RIGHT)]:
                p = corner + k * cell * start
                grid.add(Line(p, p + 10 * cell * direction,
                              stroke_width=2.4 if k in [0, 10] else 1.3,
                              color=A_GREY, stroke_opacity=0.83 if k in [0, 10] else 0.49))
        length = Line(corner, corner + 7 * cell * RIGHT)
        edge = Brace(length, DOWN, color=A_YELLOW, buff=0.12)
        answer = eq(r"\frac7{10}", color=A_YELLOW).next_to(edge, DOWN, buff=0.11)
        number = eq("1", scale=0.9).next_to(grid, RIGHT, buff=0.17)
        rows = VGroup()
        for i in range(7):
            row = VGroup()
            for j in range(7):
                tile = Square(side_length=cell, fill_color=A_AQUA, fill_opacity=0.49,
                              stroke_color=A_AQUA, stroke_width=2)
                row.add(tile.move_to(corner + cell * pt(j + 0.5, i + 0.5)))
            rows.add(row)
        flat = VGroup()
        for k in range(49):
            tile = Square(side_length=0.101, fill_color=A_AQUA, fill_opacity=0.9,
                          stroke_width=0)
            flat.add(tile.move_to(strip.get_start() + (k + 0.5) * 0.12 * RIGHT))
        # Leave the same 49 tiles under the magnifier while grouping their copies.
        self.play(FadeOut(product), FadeOut(xval), FadeOut(zval),
                  FadeOut(strip), FadeIn(flat), FadeIn(grid), Write(number),
                  area.animate.move_to(pt(3.52, 2.73)))
        self.play(
            LaggedStart(*[
                TransformFromCopy(flat[7*k:7*k+7], rows[k], path_arc=-PI/7)
                for k in reversed(range(7))
            ], lag_ratio=0.20), run_time=2.55,
        )
        self.wait(0.5)
        self.play(GrowFromCenter(edge), Write(answer))
        self.wait(1.75)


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
    """Keep each point's identity while exchanging Euclidean distance for addition."""

    def construct(self):
        frame = 21416

        def at(t, *anims, **kw):
            nonlocal frame
            end = round(30 * t)
            assert end > frame
            span = (end - frame - 1e-6) / 30
            frame = end
            if anims:
                self.play(*anims, run_time=span, **kw)
            else:
                self.wait(span)

        # An actual piece of E_6, zoomed out enough to see P+2P. All three
        # points are on the unbounded component. Its leftmost point is (6,0).
        def loc(x, y):
            return pt((x - 18.6) * 0.362, 1.52 + 0.0107 * y)

        def below(i):
            return pt(1.10 * (i - 1), -1.97)

        def where(i, j=0):
            return pt(1.10 * (i - 1), 1.10 * (j - 1))

        def ring(v, hue=A_YELLOW, size=0.18):
            return Circle(radius=size, color=hue, stroke_width=3.2).move_to(v)

        def dot(v, hue, r=0.09):
            return Dot(v, radius=r, color=hue)

        axis = Line(loc(3.4, 0), loc(34.7, 0)).set_stroke("#56616a", 1.9)
        left, right = 6.25, 12.0
        slope = (36 + 35 / 8) / (right - left)
        u = slope * slope - left - right
        v = 36 + slope * (u - right)
        points = [loc(12, 36), loc(left, -35 / 8), loc(u, -v)]
        hues = [A_YELLOW, A_GREEN, A_ORANGE]
        branch = (
            VMobject()
            .set_points_as_corners(
                [
                    loc(6 + t * t, t * np.sqrt((6 + t * t) * (12 + t * t)))
                    for t in np.linspace(-5.17, 5.17, 281)
                ]
            )
            .set_stroke(A_AQUA, 4.3)
        )
        d = [dot(pos, c, 0.111) for pos, c in zip(points, hues)]
        labels = [
            eq(name, scale=0.9, color=c).next_to(vv, way, buff=0.23)
            for name, c, vv, way in zip(["P", "2P", "3P"], hues, points, [UL, LEFT, DR])
        ]
        labels[1].shift(0.20 * DOWN)
        self.add(axis, branch, *d[:2], *labels[:2])
        rowline = Line(below(-4.65), below(6.65)).set_stroke("#697780", 2)
        row = {i: dot(below(i), WHITE if i == 0 else A_AQUA) for i in range(-4, 7)}
        tags = {
            i: eq(tex, scale=0.80, color=WHITE if i == 0 else A_AQUA).next_to(
                row[i], DOWN, buff=0.22
            )
            for i, tex in zip(range(-2, 4), ["-2P", "-P", r"\mathcal O", "P", "2P", "3P"])
        }
        at(714.5)
        at(716.35, ShowCreation(rowline))
        at(717.56, GrowFromCenter(row[0]), FadeIn(tags[0]))
        tracker = ring(below(0))
        at(718.33, ShowCreation(tracker))
        arcs = VGroup()

        def step(i, j, t):
            hop = ArcBetweenPoints(
                below(i),
                below(j),
                angle=-np.sign(j - i) * PI / 2,
                color=A_AQUA,
                stroke_width=3,
            )
            tag = eq("+P" if j > i else "-P", scale=0.72, color=A_AQUA).next_to(
                hop, UP, buff=0.12
            )
            arcs.add(hop, tag)
            at(t - 0.31, ShowCreation(hop), MoveAlongPath(tracker, hop), FadeIn(tag))
            at(t, GrowFromCenter(row[j]), FadeIn(tags[j]))

        step(0, 1, 719.69)
        step(1, 2, 720.74)
        step(2, 3, 721.76)
        at(722.44, FadeOut(tracker), FadeOut(arcs))
        tracker = ring(below(0))
        arcs = VGroup()
        at(722.8, FadeIn(tracker))
        step(0, -1, 723.82)
        step(-1, -2, 724.90)
        # The chord actually passes through 2P, P and the reflection of 3P.
        h = loc(u, v)
        straight = Line(points[1], h).set_stroke(WHITE, 2.4)
        hit = dot(h, WHITE, 0.084)
        self.add(straight, *d[:2])
        at(725.55, FadeOut(tracker), FadeOut(arcs))
        at(726.69, ShowCreation(straight))
        at(727.03, GrowFromCenter(hit))
        beam = DashedLine(h, points[2], dash_length=0.098).set_stroke(A_ORANGE, 2.45)
        at(728.17, ShowCreation(beam), TransformFromCopy(hit, d[2]))
        at(728.8, FadeIn(labels[2]))
        at(
            729.61,
            FadeOut(hit),
            FadeOut(beam),
            FadeOut(straight),
            branch.animate.set_stroke(opacity=0.42),
            d[0].animate.set_opacity(0.43),
            labels[0].animate.set_opacity(0.43),
        )
        # Watch this long gap shrink to exactly one hop on the new scale.
        gap = Line(points[1], points[2]).set_stroke(A_YELLOW, 2.25, opacity=0.70)
        twins = VGroup(ring(points[1], A_GREEN), ring(points[2], A_ORANGE))
        at(730.07, ShowCreation(gap), FadeIn(twins))
        short = Line(below(2), below(3)).set_stroke(A_YELLOW, 3.4)
        at(
            731.62,
            Transform(gap, short),
            twins[0].animate.move_to(below(2)),
            twins[1].animate.move_to(below(3)),
        )
        hop = ArcBetweenPoints(below(2), below(3), angle=-PI / 2, color=A_AQUA)
        plus = eq("+P", scale=0.76, color=A_AQUA).next_to(hop, UP, buff=0.14)
        at(732.35, ShowCreation(hop), FadeIn(plus))
        at(733.16)

        # The next row is hypothetical. Leave the specific curve behind.
        top = Group(axis, branch, *d, *labels, twins, gap, hop, plus)
        at(734.09, FadeOut(top), *(FadeOut(tag) for i, tag in tags.items() if i not in (0, 1)))
        core = VGroup(*(row[i] for i in range(-2, 4)), rowline, tags[0], tags[1])
        at(734.97, core.animate.shift(0.87 * UP))
        self.remove(core)
        self.add(*core)
        more = VGroup(*(row[i].move_to(where(i)) for i in [4, -3, 5, -4, 6]))
        at(736.34, LaggedStartMap(GrowFromCenter, more, lag_ratio=0.17))
        whole = VGroup(*(row[i] for i in range(-4, 7)))
        self.add(whole)
        off = 1.34 * RIGHT + 1.035 * UP
        qd = VGroup(*(dot(where(0) + n * off, A_PINK) for n in (1, 2, 3)))
        qn = VGroup(
            *(
                eq(tex, color=A_PINK, scale=0.85).next_to(s, UL, buff=0.17)
                for s, tex in zip(qd, ("Q", "2Q", "3Q"))
            )
        )
        slant = VGroup(
            *(
                Arrow(
                    where(0) + i * off,
                    where(0) + (i + 1) * off,
                    buff=0.155,
                    color=A_PINK,
                    stroke_width=3.5,
                )
                for i in range(3)
            )
        )
        at(737.58)
        # A point can fail to be an integer multiple of P and still fit on
        # this very line. Keep the endpoints of the three P steps fixed
        # while two equal Q steps span the same distance.
        to = play_until(self, 0)
        strip = VGroup(rowline, whole, tags[0], tags[1])
        strip.save_state()

        def close(i):
            return pt(2.0 * (i - 1.5), -0.45)

        to(
            1.22,
            rowline.animate.stretch(1.4, 0).set_y(-0.45),
            *(row[i].animate.move_to(close(i)) for i in row),
            *(tags[i].animate.shift(close(i) - where(i)) for i in (0, 1)),
        )
        ends = VGroup(*(
            eq(tex, scale=0.8, color=A_AQUA).next_to(row[i], DOWN, buff=0.22)
            for i, tex in [(2, "2P"), (3, "3P")]
        ))
        hops = VGroup(*(
            ArcBetweenPoints(close(i), close(i + 1), angle=-PI/2, color=A_AQUA,
                             stroke_width=3.2) for i in range(3)
        ))
        cursor = ring(close(0))
        to(1.7, FadeIn(ends), FadeIn(cursor))
        for i, hop in enumerate(hops):
            to(2.26 + 0.56 * i, ShowCreation(hop), MoveAlongPath(cursor, hop))
        equality = VGroup(eq("2Q", color=A_PINK), eq("="), eq("3P", color=A_AQUA))
        equality.arrange(RIGHT, buff=0.17).scale(1.22).move_to(pt(0, 2.26))
        to(4.22, Write(equality), FadeOut(cursor))
        middle = dot(close(1.5), A_PINK, 0.106)
        mark = eq("Q", scale=0.85, color=A_PINK).next_to(middle, DOWN, buff=0.21)
        # A pair of equal arcs meeting at the midpoint locates Q.
        jumps = VGroup(*(
            ArcBetweenPoints(close(i), close(i + 1.5), angle=-0.84 * PI,
                             color=A_PINK, stroke_width=4.3) for i in [0, 1.5]
        ))
        cursor = ring(close(0))
        to(4.94, FadeIn(cursor), hops.animate.set_stroke(opacity=0.47))
        to(6.08, ShowCreation(jumps[0]), MoveAlongPath(cursor, jumps[0]))
        to(6.57, GrowFromCenter(middle), FadeIn(mark))
        to(7.71, ShowCreation(jumps[1]), MoveAlongPath(cursor, jumps[1]))
        to(8.32)
        to(8.77, FadeOut(VGroup(equality, ends, cursor, hops, jumps, middle, mark)))
        to(9.5, Restore(strip))
        self.remove(strip)
        self.add(rowline, whole, tags[0], tags[1])

        at(738.62, GrowFromCenter(qd[0]), FadeIn(qn[0]))
        at(739.93, GrowArrow(slant[0]))
        for i, t in ((1, 741.04), (2, 742.09)):
            at(t - 0.26, GrowArrow(slant[i]))
            at(t, GrowFromCenter(qd[i]), FadeIn(qn[i]))
        at(742.85)
        at(743.7, rowline.animate.set_stroke(A_AQUA, width=3.8), rate_func=smooth)
        sweep = Line(where(-4.65), where(6.65), color=WHITE, stroke_width=5)
        at(745.5, ShowPassingFlash(sweep, time_width=0.24))
        at(746.25, rowline.animate.set_stroke("#697780", width=2))
        at(747.51)
        # Straighten the Q steps without moving P, then lift copies of the P row.
        at(748.51, FadeOut(tags[1]), FadeOut(rowline))
        align = VGroup(
            *(
                Arrow(where(0, i), where(0, i + 1), buff=0.15, color=A_PINK, stroke_width=3.5)
                for i in range(3)
            )
        )
        at(
            750.91,
            Transform(slant, align),
            *(d0.animate.move_to(where(0, i + 1)) for i, d0 in enumerate(qd)),
            *(
                name.animate.next_to(where(0, i + 1), LEFT, buff=0.29)
                for i, name in enumerate(qn)
            ),
        )
        at(751.91, FadeOut(qn), FadeOut(tags[0]), FadeOut(slant))
        rows = {}
        for j, t in zip((1, 2, 3), (753.26, 754.46, 755.65)):
            rows[j] = whole.copy().shift(1.1 * j * UP).set_color(A_PINK)
            source = whole if j == 1 else rows[j - 1]
            at(t, TransformFromCopy(source, rows[j]))
        self.remove(qd)
        lattice = VGroup(whole, *rows.values())
        at(756.59, lattice.animate.set_color("#596978"))
        marker = ring(where(3, 2), size=0.22)
        origin = dot(where(0), WHITE, 0.104)
        tag = eq(r"\mathcal O", scale=0.8).next_to(origin, DL, buff=0.15)
        at(757.29, ShowCreation(marker), FadeIn(origin), FadeIn(tag))
        at(758.71)

        # Same endpoints, two routes. Keep the destination visible for the guess.
        def edge(i, j, is_p):
            return Arrow(
                where(i, j),
                where(i + int(is_p), j + int(not is_p)),
                buff=0.125,
                stroke_width=4.8,
                color=A_AQUA if is_p else A_PINK,
            )

        def walk(steps, ends):
            i = j = 0
            head = dot(where(0), A_YELLOW, 0.103)
            trail = VGroup()
            self.add(head)
            for moving_right, t in zip(steps, ends):
                arrow = edge(i, j, moving_right)
                trail.add(arrow)
                i += int(moving_right)
                j += int(not moving_right)
                self.add(arrow, head)
                at(t, GrowArrow(arrow), head.animate.move_to(where(i, j)))
            self.remove(head)
            return trail

        def sum_tag(reverse):
            a, b = eq("3P", color=A_AQUA), eq("2Q", color=A_PINK)
            parts = [a, eq("+"), b]
            return (
                VGroup(*(parts[::-1] if reverse else parts))
                .arrange(RIGHT, buff=0.14)
                .scale(1.11)
                .move_to(pt(1.81 if reverse else -1.81, -2.93))
            )

        first = walk([1, 1, 1, 0, 0], (759.27, 759.83, 760.37, 760.94, 761.50))
        goal = dot(where(3, 2), A_YELLOW, 0.112)
        lhs, rhs = sum_tag(False), sum_tag(True)
        at(762.23, FadeIn(lhs), GrowFromCenter(goal))
        at(762.79, first.animate.set_stroke(opacity=0.54).set_fill(opacity=0.54))
        second = walk([0, 0, 1, 1, 1], (763.35, 763.95, 764.52, 765.11, 765.69))
        at(766.44, FadeIn(rhs), marker.animate.scale(1.28), rate_func=smooth)
        equal = eq("=", 0, -2.93, 1.03, A_YELLOW)
        at(767.47, Write(equal), marker.animate.scale(1 / 1.28))
        at(768.42)
        # The arrows are identical pieces. Translate the first path onto the second.
        at(
            769.03,
            second.animate.set_stroke(opacity=0.2).set_fill(opacity=0.2),
            first.animate.set_stroke(opacity=1).set_fill(opacity=1),
        )
        at(
            770.81,
            *(a.animate.shift(2.2 * UP) for a in first[:3]),
            *(a.animate.shift(3.3 * LEFT) for a in first[3:]),
        )
        at(771.61)
        at(
            773.08,
            *(a.animate.shift(2.2 * DOWN) for a in first[:3]),
            *(a.animate.shift(3.3 * RIGHT) for a in first[3:]),
            second.animate.set_stroke(opacity=1).set_fill(opacity=1),
        )
        at(23230 / 30)


class MordellWeil(Scene):
    """Follow the four finite choices from the curve to one fiber over each integer."""

    def construct(self):
        frame = 23230

        def at(t, *anims, **kw):
            nonlocal frame
            end = round(30 * t)
            assert end > frame
            span = (end - frame - 1e-6) / 30
            frame = end
            if anims:
                self.play(*anims, run_time=span, **kw)
            else:
                self.wait(span)

        def ring(v, c=A_YELLOW):
            return Circle(radius=0.19, stroke_width=3.5, color=c).move_to(v)

        def dot(v, c=WHITE):
            return Dot(v, radius=0.098, color=c)

        def pos(u, v):
            return pt(-4.04 + 1.56 * u, 0.91 * v)

        # Only the geometry from the last example is needed here.
        def tail(t):
            u = 1 + t * t
            return pos(u, t * np.sqrt(u * (u + 1)))

        def oval(t):
            u = -0.5 - 0.5 * np.cos(t)
            return pos(u, 0.5 * np.sin(t) * np.sqrt(1 - u))

        graph = VGroup(
            *(
                VMobject().set_points_as_corners([f(t) for t in ts])
                for f, ts in (
                    (oval, np.linspace(0, TAU, 221)),
                    (tail, np.linspace(-1.03, 1.03, 211)),
                )
            )
        )
        graph.set_stroke(A_AQUA, 4.3)
        axes = VGroup(
            Line(pos(-1.52, 0), pos(2.41, 0)), Line(pos(0, -2.77), pos(0, 2.77))
        ).set_stroke("#707884", 1.8)
        palette = [WHITE, A_PINK, A_LAVENDER, A_GREEN]
        tors = VGroup(
            *(
                dot(v, c)
                for v, c in zip((pt(-5.62, 1.71), pos(1, 0), pos(0, 0), pos(-1, 0)), palette)
            )
        )
        tlabs = VGroup(
            *(
                eq(tex, scale=0.82, color=c).next_to(o, d, buff=0.20)
                for o, c, d, tex in zip(
                    tors, palette, [UP, LEFT, DR, DL], [r"\mathcal O", "T_1", "T_2", "T_3"]
                )
            )
        )
        targets = [pt(1.18, 1.04), pt(3.39, 1.04)]
        top = VGroup(*(dot(v, c) for v, c in zip(targets, palette)))
        walk = VGroup(
            *(dot(pt(1.18 + 1.11 * i, -1.28), A_AQUA if i else WHITE) for i in range(5))
        )
        axis = Line(pt(0.7, -1.28), pt(6.25, -1.28)).set_stroke("#6c7985", 2)
        wand = ring(walk[0].get_center())
        at(775.43, ShowCreation(axis), GrowFromCenter(walk[0]))
        self.add(wand)
        roll = VGroup()
        for n, t in zip((1, 2, 3), (776.28, 777.05, 777.74)):
            arc = ArcBetweenPoints(
                walk[n - 1].get_center(),
                walk[n].get_center(),
                angle=-PI / 2,
                color=A_AQUA,
                stroke_width=3,
            )
            roll.add(arc)
            at(t, MoveAlongPath(wand, arc), ShowCreation(arc), GrowFromCenter(walk[n]))
        at(778.19, FadeOut(roll), FadeOut(wand))
        at(779.79, FadeIn(axes), *(ShowCreation(c) for c in graph))
        pair = VGroup(dot(tail(0.91), A_PINK), dot(tail(-0.91), A_PINK))
        connector = Line(tail(0.91), tail(-0.91)).set_stroke(A_PINK, 2.3, opacity=0.7)
        at(780.59, FadeIn(pair), ShowCreation(connector))
        group = VGroup(connector, pair)

        def reflect(g, alpha):
            t = max(1e-6, 0.91 * (1 - alpha))
            g[0].set_points_as_corners([tail(t), tail(-t)])
            g[1][0].move_to(tail(t))
            g[1][1].move_to(tail(-t))

        at(782.51, UpdateFromAlphaFunc(group, reflect))
        self.remove(group)
        self.add(tors[1])
        focus = ring(pos(1, 0), A_PINK)
        # These are the points fixed by reflection.
        at(783.42, ShowCreation(focus), FadeIn(tlabs[1]), FadeIn(tors[0]), FadeIn(tlabs[0]))
        oid = eq(r"\mathcal O", scale=0.83).next_to(top[0], LEFT, buff=0.18)
        tid = eq("T_1", scale=0.83, color=A_PINK).next_to(top[1], RIGHT, buff=0.18)
        at(
            784.44,
            TransformFromCopy(tors[0], top[0]),
            TransformFromCopy(tors[1], top[1]),
            FadeOut(focus),
            FadeIn(oid),
            FadeIn(tid),
        )
        upper = ArcBetweenPoints(*targets, angle=-PI * 0.68, color=A_PINK, stroke_width=3.0)
        lower = ArcBetweenPoints(
            *targets[::-1], angle=-PI * 0.68, color=A_PINK, stroke_width=3.0
        )
        # Put the names outside this tiny two-position orbit.
        oid.next_to(top[0], LEFT, buff=0.18)
        tid.next_to(top[1], RIGHT, buff=0.18)
        hero = ring(targets[0])
        unit = eq("+T_1", scale=0.81, color=A_PINK).next_to(upper, UP, buff=0.16)
        at(785.53, ShowCreation(upper), MoveAlongPath(hero, upper), FadeIn(unit))
        at(786.62, ShowCreation(lower), MoveAlongPath(hero, lower))
        at(787.53)
        at(788.74, MoveAlongPath(hero, upper))
        at(789.92, MoveAlongPath(hero, lower))
        ident = eq(r"2T_1=\mathcal O", 5.34, 1.04, 0.83, A_PINK)
        at(790.89, Write(ident))
        at(791.97, FadeIn(tors[2]), FadeIn(tors[3]), FadeIn(tlabs[2]), FadeIn(tlabs[3]))
        at(793.06)
        p0 = eq(r"\mathcal O", scale=0.78).next_to(walk[0], DOWN, buff=0.23)
        increment = eq("+P", scale=0.81, color=A_AQUA)
        wand.move_to(walk[0])
        at(793.61, FadeIn(p0), FadeIn(wand))
        compare = VGroup()
        for n, t in zip((1, 2, 3, 4), (794.43, 795.29, 796.09, 796.89)):
            arc = ArcBetweenPoints(
                walk[n - 1].get_center(),
                walk[n].get_center(),
                angle=-PI / 2,
                color=A_AQUA,
                stroke_width=3,
            )
            tag = increment.copy().next_to(arc, UP, buff=0.11)
            compare.add(arc, tag)
            anims = [
                MoveAlongPath(wand, arc),
                ShowCreation(arc),
                FadeIn(tag),
                MoveAlongPath(hero, upper if n % 2 else lower),
            ]
            if n == 4:
                anims.append(GrowFromCenter(walk[n]))
            at(t, *anims)
        at(797.54)

        # One finite column reappears at every integer. Keep its colors.
        title = words("The Mordell-Weil theorem", y=3.12, scale=1.12)
        at(
            798.57,
            FadeOut(
                Group(
                    top,
                    oid,
                    tid,
                    hero,
                    upper,
                    lower,
                    unit,
                    ident,
                    walk,
                    axis,
                    wand,
                    compare,
                    p0,
                )
            ),
            Write(title),
        )

        def slot(i, j):
            return pt(1.12 * i, -0.61 * j - 0.06)

        column0 = VGroup(*(dot(slot(0, j), c) for j, c in enumerate(palette)))
        oldnames = VGroup(
            *(tag.copy().next_to(column0[j], RIGHT, buff=0.24) for j, tag in enumerate(tlabs))
        )
        generator = dot(slot(1, 0), A_AQUA)
        ptag = eq("P", scale=0.85, color=A_AQUA).next_to(generator, UP, buff=0.22)
        at(
            800.26,
            FadeOut(graph),
            FadeOut(axes),
            Transform(tors, column0),
            Transform(tlabs, oldnames),
        )
        at(801.48, tlabs.animate.shift(LEFT * 1.42))
        at(802.39, GrowFromCenter(generator), FadeIn(ptag))
        # Translate the finite set by P and -P, then return to our original column.
        blocks = {i: column0.copy().shift(i * 1.12 * RIGHT) for i in range(-4, 5)}
        blocks[0] = tors
        at(803.31, FadeOut(tlabs))
        at(804.73, TransformFromCopy(tors, blocks[1]), FadeOut(generator))
        minus = eq("-P", scale=0.85, color=A_AQUA).next_to(blocks[-1][0], UP, buff=0.22)
        at(806.11, TransformFromCopy(tors, blocks[-1]), FadeIn(minus))
        at(807.23)
        at(808.37, FadeOut(ptag), FadeOut(minus), FadeOut(blocks[-1]), FadeOut(blocks[1]))
        heads = {
            i: eq(str(i), color=A_AQUA, scale=0.83).move_to(pt(slot(i, 0)[0], 0.60))
            for i in range(-4, 5)
        }
        rail = Line(pt(-5.33, 0.60), pt(5.33, 0.60)).set_stroke("#52616c", 1.55)
        at(809.55, ShowCreation(rail))
        at(810.18, FadeOut(rail), FadeIn(heads[0]))
        at(811.32, FadeIn(heads[1]))
        at(812.41)
        hop = ArcBetweenPoints(
            heads[0].get_top(),
            heads[1].get_top(),
            angle=-PI / 1.9,
            color=A_AQUA,
            stroke_width=3,
        ).shift(0.16 * UP)
        plus = eq("+1", scale=0.75, color=A_AQUA).next_to(hop, UP, buff=0.10)
        at(813.28, ShowCreation(hop), FadeIn(plus))
        at(
            815.51,
            LaggedStart(
                *(FadeIn(heads[i]) for i in (-1, 2, -2, 3, -3, 4, -4)), lag_ratio=0.22
            ),
        )
        at(816.23, FadeOut(hop), FadeOut(plus))
        at(817.37, TransformFromCopy(tors, blocks[1]))
        at(
            820.69,
            LaggedStart(
                *(TransformFromCopy(tors, blocks[i]) for i in (-1, 2, -2, 3, -3, 4, -4)),
                lag_ratio=0.37,
            ),
        )
        at(821.82)
        target = ring(slot(3, 2))
        at(822.76, ShowCreation(target))
        at(823.81)
        box = RoundedRectangle(width=0.74, height=3.18, corner_radius=0.16).set_stroke(
            A_AQUA, 2.6
        )
        box.move_to(pt(slot(3, 0)[0], -0.64))
        horiz = RoundedRectangle(width=10.05, height=0.46, corner_radius=0.14).set_stroke(
            A_LAVENDER, 2.5
        )
        horiz.move_to(slot(0, 2))
        sample = VGroup(eq("3P", color=A_AQUA), eq("+"), eq("T_2", color=A_LAVENDER))
        sample.arrange(RIGHT, buff=0.14).scale(1.04).move_to(pt(0, -2.98))
        at(824.91, ShowCreation(box))
        at(826.12, TransformFromCopy(heads[3], sample[0]))
        at(827.05, ShowCreation(horiz))
        at(828.08, FadeIn(sample[1]), TransformFromCopy(tors[2], sample[2]))
        formula = VGroup(
            eq(r"E(\mathbb Q)"),
            eq(r"\simeq"),
            eq(r"E(\mathbb Q)_{\rm tors}", color=A_PINK),
            eq(r"\oplus"),
            eq(r"\mathbb Z", color=A_AQUA),
        )
        formula.arrange(RIGHT, buff=0.20).scale(1.02).move_to(pt(0, 1.88))
        at(830.26, Write(formula))
        at(831.42, FadeOut(box), FadeOut(horiz), FadeOut(target), FadeOut(sample))
        # Erasing the torsion coordinate only identifies points in a single column.
        at(
            834.46,
            LaggedStart(
                *(
                    Transform(blocks[i], VGroup(*(dot(slot(i, 0), A_AQUA) for j in range(4))))
                    for i in range(-4, 5)
                ),
                lag_ratio=0.09,
            ),
        )
        self.remove(*blocks.values())
        row = VGroup(*(dot(slot(i, 0), A_AQUA) for i in range(-4, 5)))
        self.add(row)
        at(835.65, FadeOut(title), FadeOut(formula), FadeOut(VGroup(*heads.values())))
        at(836.61, row.animate.shift(1.56 * UP))
        arrow = Arrow(pt(-1.9, 1.5), pt(1.9, 1.5), buff=0.10, color=A_AQUA, stroke_width=4.2)
        arrow.shift(0.36 * DOWN)
        rank1 = eq("m=1", 5.71, 1.50, 0.97, A_AQUA)
        at(838.11, GrowArrow(arrow))
        at(839.6, Write(rank1))
        at(840.71)
        base = row.copy().shift(3.02 * DOWN)
        lower, upper = (base.copy().shift(y * UP) for y in (-0.82, 0.82))
        at(841.68, TransformFromCopy(row, base))
        at(842.69, TransformFromCopy(base, lower), TransformFromCopy(base, upper))
        bx = Arrow(pt(0, -1.52), pt(1.12, -1.52), buff=0.12, color=A_AQUA, stroke_width=4.5)
        by = Arrow(pt(0, -1.52), pt(0, -0.70), buff=0.12, color=A_PINK, stroke_width=4.5)
        rank2 = eq("m=2", 5.71, -1.52, 0.97, A_PINK)
        at(843.73, GrowArrow(bx), GrowArrow(by), Write(rank2))
        at(25387 / 30)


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
            self.play(Write(eq(r"m=0" if n == 1 else r"m\geq 1", x, -2.85, 1.22, color)))
        self.wait(0.9)

        # (12,36) is a rational solution. Its twin in the real picture isn't.
        right = pt(3.5 - 0.82 + 1.54 * 2, 0.76 * np.sqrt(6))
        left = right + 7 * LEFT
        halo = Circle(radius=0.18, stroke_width=2.8, color=A_YELLOW).move_to(right)
        number = eq("(12,36)", scale=0.84, color=A_AQUA).next_to(right, LEFT, buff=0.3)
        self.play(ShowCreation(halo), Write(number))
        twin = Dot(left, radius=0.095, color=A_PINK)
        ring = halo.copy().move_to(left)
        self.play(TransformFromCopy(halo, ring, path_arc=0.12), run_time=1.6)
        back = eq(r"(2,\sqrt{6})", scale=0.84, color=A_PINK).next_to(left, LEFT, buff=0.30)
        self.play(GrowFromCenter(twin), TransformFromCopy(number, back, path_arc=0.1),
                  run_time=1.27)
        self.wait(1.35)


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
    """Three four-step walks close up into three copies of the same clock."""

    def construct(self):
        colors = [A_YELLOW, A_AQUA, A_ORANGE, A_PINK]
        # Keep the actual eight points in view as each multiple arrives.
        grid, place = residue_grid(5, pt(-3.65, -0.78), 3.86)
        spots = [pt(-1.06, 1.15), place(2, 1), place(0, 0), place(2, 4)]
        extra = eq(r"\mathcal O", -1.06, 1.59, 0.7, A_YELLOW)
        used = VGroup(*(Dot(v, radius=0.128, color=A_AQUA) for v in spots))
        unused = VGroup(*(
            Dot(place(x, y), radius=0.128, color=A_AQUA)
            for x, y in [(1, 0), (3, 2), (3, 3), (4, 0)]
        ))
        labels = VGroup()
        for i in range(5):
            labels.add(eq(str(i), scale=0.67).next_to(place(i, 0), DOWN, 0.24))
            labels.add(eq(str(i), scale=0.67).next_to(place(0, i), LEFT, 0.26))
        used[0].set_color(colors[0])
        field = VGroup(grid, labels, extra, unused, used)
        self.play(FadeIn(field), run_time=0.9)
        head = eq(r"P=(12,36)\ \longrightarrow\ (2,1)", 3.22, 0.9, 1, colors[1])
        twice = eq(
            r"2P=\left(\frac{25}{4},-\frac{35}{8}\right)\ \longrightarrow\ (0,0)",
            3.22, -0.21, 0.96, colors[2],
        )
        third = eq(r"3P\ \longrightarrow\ (2,4)", 3.22, -1.35, 1, colors[3])
        fourth = eq(r"4P\ \longrightarrow\ \mathcal O", 3.22, -2.32, 1, colors[0])
        row = [head, twice, third, fourth]

        def pos(k):
            return pt(k - 2, 2.57)

        def name(k):
            return {-1: "-P", 0: r"\mathcal O", 1: "P"}.get(k, f"{k}P")

        line = Line(pos(-4.53), pos(8.53), stroke_width=1.8, color=A_GREY)
        dots = VGroup(*(Dot(pos(k), radius=0.084, color=A_GREY) for k in range(-4, 9)))
        names = VGroup(*(
            eq(name(k), scale=0.73).next_to(pos(k), UP, 0.24) for k in range(-4, 9)
        ))
        dots[4].set_color(colors[0])
        marker = Circle(radius=0.194, stroke_width=2.7, color=A_YELLOW).move_to(pos(0))
        rings = VGroup(*(
            Circle(radius=0.206, stroke_width=2.5, color=c).move_to(v)
            for c, v in zip(colors, spots)
        ))
        self.play(ShowCreation(line), FadeIn(names), FadeIn(dots), run_time=1.1)
        self.play(GrowFromCenter(marker), GrowFromCenter(rings[0]), run_time=0.5)

        def step(k, seconds):
            r = k % 4
            self.play(
                marker.animate.move_to(pos(k)),
                dots[4+k].animate.set_color(colors[r]),
                Write(row[k-1]),
                run_time=seconds,
            )
            if r:
                self.play(
                    GrowFromCenter(rings[r]), used[r].animate.set_color(colors[r]),
                    run_time=0.6,
                )
            else:
                self.play(Flash(spots[0], color=colors[0], flash_radius=0.35), run_time=0.9)

        step(1, 1.3)
        self.wait(0.5)
        step(2, 1.6)
        self.wait(0.7)
        self.play(unused.animate.set_color("#737d86"), run_time=0.6)
        self.wait(0.6)
        step(3, 1.0)
        step(4, 1.0)
        self.wait(0.5)
        self.play(
            FadeOut(marker),
            *[d.animate.set_color(colors[k % 4]) for k, d in enumerate(dots)],
            run_time=0.8,
        )
        chosen = [3, 7, 11]
        rings_above = VGroup(*(
            Circle(radius=0.18, stroke_width=2.5, color=A_PINK).move_to(dots[j])
            for j in chosen
        ))
        self.play(
            ShowCreation(rings_above),
            *[names[i].animate.set_color(A_PINK) for i in chosen],
            run_time=0.8,
        )
        self.play(
            *[TransformFromCopy(dots[i], used[3].copy(), path_arc=-0.48) for i in chosen],
            run_time=1.5,
        )
        # The copies coincide. Remove them before moving the grid away.
        self.clear()
        self.add(field, rings, line, dots, names, rings_above, *row)
        self.play(Flash(spots[3], color=A_PINK, flash_radius=0.38), run_time=0.8)
        self.wait(0.5)
        self.play(
            FadeOut(rings_above), FadeOut(VGroup(*row)), FadeOut(field),
            FadeOut(rings), run_time=0.7,
        )
        self.clear()
        self.add(line, dots, names)

        # A straight segment of four steps turns through 2 pi. Neighboring
        # segments share a point until their ends split and rejoin in pairs.
        loops = VGroup()
        for i in range(3):
            segment = VMobject(color=A_GREY, stroke_width=2.5)
            beads = VGroup(*(dots[4*i+j].copy() for j in range(5)))
            loops.add(VGroup(segment, beads))
        centers = [pt(-4, -0.75), pt(0, -0.75), pt(4, -0.75)]

        def wrap(group, t):
            a = max(1e-6, t) * PI
            radius = 2 / a + 0.66 * t**2

            def point(j):
                theta = a * (j/2 - 1)
                return radius * pt(np.sin(theta), (1 + np.cos(a))/2 - np.cos(theta))

            for center, (segment, beads) in zip(centers, group):
                segment.set_points_as_corners([center + point(u) for u in np.linspace(0, 4, 121)])
                for j, bead in enumerate(beads):
                    bead.move_to(center + point(j))

        wrap(loops, 0)
        start = loops.copy().shift(3.32 * UP)
        self.play(Transform(start, loops), run_time=1.12)
        self.play(UpdateFromAlphaFunc(start, wrap), run_time=2.85)
        self.wait(0.6)
        target = pt(3.23, -0.78)
        self.play(
            *[loop.animate.scale(1.34).move_to(target) for loop in start],
            FadeIn(field), FadeIn(rings), run_time=1.55,
        )
        self.remove(start[0], start[1])
        dial = start[2]
        radius = (2/PI + 0.66) * 1.34
        arrows = VGroup()
        for i in range(4):
            theta = PI/2 + (i+1)*PI/2 - 0.19
            p = target + radius * pt(np.cos(theta), np.sin(theta))
            forward = pt(-np.sin(theta), np.cos(theta))
            side = pt(np.cos(theta), np.sin(theta))
            arrows.add(Polygon(
                p, p-0.2*forward+0.078*side, p-0.2*forward-0.078*side,
                stroke_width=0, fill_opacity=1, fill_color=A_GREY,
            ))
        tags = VGroup(*(
            eq(s, scale=0.89, color=colors[i]).next_to(dial[1][i], d, 0.21)
            for i, (s, d) in enumerate(zip(
                [r"\mathcal O", "(2,1)", "(0,0)", "(2,4)"], [UP, LEFT, DOWN, RIGHT],
            ))
        ))
        self.play(FadeIn(arrows), LaggedStartMap(FadeIn, tags, lag_ratio=0.24), run_time=1.2)
        self.wait(1.55)


class SameCounts(Scene):
    """Pair points from the two grids before revealing either count."""

    def construct(self):
        frame = 0

        def to(t, *moves, **kw):
            nonlocal frame
            end = round(t * 30)
            assert end > frame
            duration = (end - frame - 1e-6) / 30
            frame = end
            if moves:
                self.play(*moves, run_time=duration, **kw)
            else:
                self.wait(duration)

        colors = (A_PINK, A_AQUA)
        centers = (-4.58, 4.58)
        signs = (-1, 1)
        title = VGroup(
            eq(r"y^2\equiv x^3-x", centers[0], 3.08, 1.09, A_PINK),
            eq(r"y^2\equiv x^3-36x", centers[1], 3.08, 1.09, A_AQUA),
        )
        infinity = VGroup(
            *(eq(r"\mathcal O", x - 0.24, -2.67, 0.84, A_YELLOW) for x in centers)
        )
        label = eq("p=", -0.29, 3.08, 1.08, A_YELLOW)

        def prime(p):
            return eq(str(p), 0.57, 3.08, 1.09, A_YELLOW)

        def grids(p):
            mesh, dots = VGroup(), VGroup()
            for center, n, color in zip(centers, [1, 6], colors):
                g, xy = residue_grid(p, pt(center, 0), 4.0)
                mesh.add(g)
                # Match points from the top row down. This order keeps the
                # points from crossing over one another as they leave a grid.
                pts = sorted(
                    (
                        (x, y)
                        for x in range(p)
                        for y in range(p)
                        if (y * y - x**3 + n * n * x) % p == 0
                    ),
                    key=lambda q: (-q[1], q[0]),
                )
                field = VGroup(
                    *(Dot(xy(x, y), radius=min(0.13, 1.32 / p), color=color) for x, y in pts)
                )
                field.add(Dot(pt(center + 0.22, -2.67), radius=0.116, color=A_YELLOW))
                assert len(field) == count(n, p)
                dots.add(field)
            return mesh, dots

        def pack(fields, n, end):
            # Every bead has one source. Stops are shared across both columns.
            packed = VGroup(VGroup(), VGroup())
            batches = []
            for i in range(n):
                pair = []
                for j, sign in enumerate(signs):
                    src = fields[j][i]
                    dest = Dot(
                        pt(sign * 0.32, 2.04 - i * 0.251), color=src.get_color(), radius=0.093
                    )
                    pair.append(TransformFromCopy(src, dest, path_arc=-sign * 0.24))
                    packed[j].add(dest)
                batches.append(AnimationGroup(*pair))
            to(end, LaggedStart(*batches, lag_ratio=1.54 / n))
            return packed

        def connect(packed, end):
            ties = VGroup(
                *(
                    Line(
                        a.get_center() + RIGHT * 0.106,
                        b.get_center() - RIGHT * 0.106,
                        stroke_width=2.1,
                        color="#bcc4cf",
                    )
                    for a, b in zip(*packed)
                )
            )
            to(end, LaggedStart(*(ShowCreation(link) for link in ties), lag_ratio=0.19))
            return ties

        def total(sign, n, color):
            return eq(str(n), 1.09 * sign, 2.04 - 0.251 * (n - 1), 1.2, color)

        def tally(n):
            return VGroup(*(total(s, n, c) for s, c in zip(signs, colors)))

        digit = prime(5)
        mesh, fields = grids(5)
        self.add(mesh[1], fields[1], title[1], infinity[1], label, digit)
        to(0.97, FadeIn(mesh[0]), FadeIn(infinity[0]), Write(title[0]))
        to(2.03, LaggedStartMap(GrowFromCenter, fields[0], lag_ratio=0.14))
        beads = pack(fields, 8, 3.47)
        links = connect(beads, 3.99)
        nums = tally(8)
        to(4.50, FadeIn(nums))
        to(4.74)
        # Switch the two factors. The same remainder explains both early ties.
        remainder = VGroup(
            *(eq(tex, scale=1.01) for tex in ["36", "=", "7", r"\cdot", "5", "+", "1"])
        )
        remainder.arrange(RIGHT, buff=0.117).move_to(pt(0, -1.42))
        remainder[4].set_color(A_YELLOW)
        remainder[6].set_color(A_AQUA)
        to(5.98, Write(remainder[:5]))
        to(6.78, FadeIn(remainder[5:], shift=0.12 * LEFT))
        to(7.41)
        reduced = title[0].copy().set_color(A_AQUA).set_x(centers[1])
        original = title[1].copy()
        to(8.56, Transform(title[1], reduced))
        to(
            9.39,
            *(dot.animate.scale(1.29) for group in fields for dot in group),
            rate_func=there_and_back,
        )
        to(10.33)

        g7, f7 = grids(7)
        to(
            11.17,
            Transform(digit, prime(7)),
            FadeOut(mesh),
            FadeIn(g7),
            *(Transform(a, b) for a, b in zip(fields, f7)),
        )
        to(11.62)
        seven, five = remainder[2], remainder[4]
        to(
            12.83,
            Transform(five, five.copy().move_to(seven).set_color(WHITE), path_arc=-PI),
            Transform(seven, seven.copy().move_to(five).set_color(A_YELLOW), path_arc=-PI),
        )
        to(13.61, remainder[6].animate.scale(1.37), rate_func=there_and_back)
        to(14.01)
        to(
            14.69,
            FadeOut(remainder),
            FadeOut(nums),
            FadeOut(beads),
            FadeOut(links),
            Transform(title[1], original),
            FadeOut(fields),
        )

        g11, f11 = grids(11)
        to(15.54, Transform(digit, prime(11)), FadeOut(g7), FadeIn(g11))
        to(16.83, *(LaggedStartMap(GrowFromCenter, col, lag_ratio=0.10) for col in f11))
        to(17.39)
        beads = pack(f11, 12, 19.66)
        links = connect(beads, 20.77)
        nums = tally(12)
        to(21.24, FadeIn(nums[0], shift=0.16 * RIGHT))
        to(21.93)
        to(22.44, FadeIn(nums[1], shift=0.16 * LEFT))
        to(24.53)
        # Leave a beat for a guess before showing either solution set.
        g13, f13 = grids(13)
        to(
            25.65,
            FadeOut(g11),
            FadeOut(f11),
            FadeOut(nums),
            FadeOut(beads),
            FadeOut(links),
            Transform(digit, prime(13)),
            FadeIn(g13),
        )
        to(27.65)
        to(28.71, *(LaggedStartMap(GrowFromCenter, col, lag_ratio=0.057) for col in f13))
        # Put O in the same slot on each side, even though the counts now differ.
        right = VGroup(*f13[1][:7], f13[1][-1], *f13[1][7:-1])
        beads = pack((f13[0], right), 8, 29.77)
        links = connect(beads, 30.21)
        left_number = total(-1, 8, A_PINK)
        right_number = total(1, 20, A_AQUA)
        to(30.64, FadeIn(left_number))
        others = VGroup(
            *(
                Dot(pt(0.32, 2.04 - i * 0.251), color=A_AQUA, radius=0.093)
                for i in range(8, 20)
            )
        )
        to(
            31.96,
            LaggedStart(
                *(
                    TransformFromCopy(src, dest, path_arc=0.28)
                    for src, dest in zip(right[8:], others)
                ),
                lag_ratio=0.117,
            ),
        )
        to(32.54, FadeIn(right_number))
        to(33.26)
        # A ruler stops exactly where the other curve runs out of partners.
        gap = 2.04 - 7.5 * 0.251
        boundary = DashedLine(
            pt(-0.72, gap), pt(0.72, gap), dash_length=0.079, stroke_width=2.15, color=A_YELLOW
        )
        to(
            34.10,
            ShowCreation(boundary),
            beads.animate.set_opacity(0.35),
            links.animate.set_stroke(opacity=0.28),
        )
        to(
            35.73,
            LaggedStart(
                *(ApplyMethod(dot.scale, 1.34, rate_func=there_and_back) for dot in others),
                lag_ratio=0.20,
            ),
        )
        to(37.87)

        # Bring the earlier primes back into view so the exceptional row can
        # be read in the context of the three ties that precede it.
        to(
            38.72,
            *(FadeOut(m) for m in [boundary, beads, links, others, g13, f13, infinity, label]),
        )
        line = Line(pt(-3.04, 2.42), pt(3.04, 2.42)).set_stroke(A_GREY, 1.55)
        to(
            39.86,
            title[0].animate.scale(0.72).move_to(pt(-2.36, 3.06)),
            title[1].animate.scale(0.72).move_to(pt(2.36, 3.06)),
            Transform(digit, eq("13", 0, -2.04, 1.11, A_YELLOW)),
            left_number.animate.move_to(pt(-2.36, -2.04)),
            right_number.animate.move_to(pt(2.36, -2.04)),
            ShowCreation(line),
            FadeIn(eq("p", 0, 3.06, 1.04, A_YELLOW)),
        )
        rows = VGroup()
        for i, p in enumerate([5, 7, 11]):
            y = 1.65 - 1.23 * i
            rows.add(
                VGroup(
                    eq(str(p), 0, y, 1.11, A_YELLOW),
                    eq(str(count(1, p)), -2.36, y, 1.20, A_PINK),
                    eq(str(count(6, p)), 2.36, y, 1.20, A_AQUA),
                )
            )
        to(41.44, LaggedStartMap(FadeIn, rows, lag_ratio=0.48))
        to(42.8)


class PrimeRace(Scene):
    """Redistribute the pairs, multiply the counts, and follow the moving cutoff."""

    def construct(self):
        frame = 0

        def to(t, *moves, **kw):
            nonlocal frame
            end = round(t * 30)
            assert end > frame
            duration = (end - frame - 1e-6) / 30
            frame = end
            if moves:
                self.play(*moves, run_time=duration, **kw)
            else:
                self.wait(duration)

        # Eleven happens to have precisely eleven affine solutions. Pull one
        # from each double column to fill the four empty columns in this example.
        def xy(x, y):
            return pt(0.96 * (x - 5), -0.58 + 0.286 * y)

        grid = VGroup()
        for i in range(11):
            grid.add(Line(xy(0, i), xy(10, i)), Line(xy(i, 0), xy(i, 10)))
        grid.set_stroke("#53606b", 1.48)
        title = eq("p=11", 0, 3.10, 1.11, A_YELLOW)
        legend = eq(r"\mathcal O", 5.83, 1.97, 0.80, A_YELLOW)
        gold = Dot(pt(5.83, 1.51), color=A_YELLOW, radius=0.119)
        to(1.19, FadeIn(grid), Write(title))
        cols, markers = VGroup(), VGroup()
        doubles, holes = [], []
        for x in range(11):
            ys = [y for y in range(11) if (y * y - x**3 + 36 * x) % 11 == 0]
            if len(ys) == 2:
                doubles.append(x)
            if not ys:
                holes.append(x)
            dots = VGroup(*(Dot(xy(x, y), color=A_AQUA, radius=0.119) for y in ys))
            cols.add(dots)
            markers.add(
                Line(pt(x * 0.96 - 5.08, -2.24), pt(x * 0.96 - 4.52, -2.24)).set_stroke(
                    A_GREY, 2.8
                )
            )
        to(
            3.33,
            LaggedStart(*(GrowFromCenter(d) for col in cols for d in col), lag_ratio=0.17),
        )
        to(4.13, FadeIn(legend), GrowFromCenter(gold))
        to(4.41)
        to(5.87, LaggedStart(*(ShowCreation(m) for m in markers), lag_ratio=0.22))
        to(6.29)
        to(
            8.72,
            *(
                d.animate.move_to(pt((x - 5) * 0.96, -1.91 + k * 0.47))
                for x, col in enumerate(cols)
                for k, d in enumerate(col)
            ),
            grid.animate.set_stroke(opacity=0.19),
        )
        to(
            10.18,
            *(col.animate.scale(1.34) for col in [cols[x] for x in doubles]),
            rate_func=there_and_back,
        )
        to(10.76)
        to(11.88, *(markers[x].animate.set_stroke(A_YELLOW, 4.4) for x in holes))
        to(
            13.68,
            LaggedStart(
                *(
                    Transform(
                        cols[x][1],
                        cols[x][1].copy().move_to(pt((h - 5) * 0.96, -1.91)),
                        path_arc=1.08 if x > h else -1.08,
                    )
                    for x, h in zip(doubles, holes)
                ),
                lag_ratio=0.28,
            ),
            markers.animate.set_stroke(A_GREY, 2.8),
        )
        to(14.33)
        # The off-grid point joins the others in the numerator. The prime
        # survives in the denominator of the same factor.
        row = VGroup(*(d for col in cols for d in col), gold)
        factor = eq(r"\frac{12}{11}", 1.74, 0.86, 1.36)
        # Bring all twelve points together before replacing them by one number.
        # A glyph-by-glyph morph would give each point its own whole fraction.
        meet = factor.get_center() + 0.27 * UP
        to(
            15.10,
            FadeOut(grid),
            FadeOut(legend),
            FadeOut(markers),
            FadeOut(title),
            *(Transform(d, d.copy().scale(0.70).move_to(meet), path_arc=-0.42) for d in row),
        )
        to(15.52, FadeOut(row), FadeIn(factor))
        factors = VGroup(
            eq(r"\frac{8}{5}", -1.74, 0.86, 1.36),
            eq(r"\cdot", -0.87, 0.86, 1.16),
            eq(r"\frac{8}{7}", 0, 0.86, 1.36),
            eq(r"\cdot", 0.87, 0.86, 1.16),
        )
        to(17.34, LaggedStartMap(FadeIn, factors, lag_ratio=0.24))
        product = VGroup(*factors, factor)
        to(18.23)

        def step(fraction, x, color, up):
            y = 0.59 if up else -0.59
            return VGroup(
                eq(fraction, x, -1.34, 1.33, color),
                Arrow(
                    pt(x + 0.76, -1.34 - y),
                    pt(x + 0.76, -1.34 + y),
                    buff=0,
                    color=color,
                    stroke_width=4.3,
                ),
            )

        rise = step(r"\frac{20}{13}", 1.35, A_AQUA, True)
        fall = step(r"\frac{8}{13}", -2.1, A_PINK, False)
        to(19.53, FadeIn(rise[0]), GrowArrow(rise[1]))
        to(20.68)
        to(21.89, FadeIn(fall[0]), GrowArrow(fall[1]))
        to(22.69)

        # Start close enough to see each multiplication separately.
        def near(x, y):
            return pt(-5.67 + 10.77 * np.log(x / 4) / np.log(4), -2.91 + 1.34 * y)

        def far(x, y):
            return pt(-5.67 + 10.77 * np.log(x / 4) / np.log(1250), -2.91 + 0.379 * y)

        def axes(place, ceiling, yticks, xticks):
            base = VGroup(
                Line(place(4, 0), place(4, ceiling)), Line(place(4, 0), pt(5.62, -2.91))
            ).set_stroke(A_GREY, 2.15)
            base.add(eq("X", 5.95, -2.91, 0.86))
            for y in yticks:
                base.add(
                    Line(place(4, y), pt(5.10, place(4, y)[1])).set_stroke("#343e48", 1.33)
                )
                base.add(eq(str(y), scale=0.72).next_to(place(4, y), LEFT, 0.20))
            for x in xticks:
                base.add(Line(place(x, 0), place(x, 0) + DOWN * 0.10).set_stroke(A_GREY, 2))
                base.add(eq(str(x), scale=0.74).next_to(place(x, 0), DOWN, 0.23))
            return base

        close = axes(near, 3.65, [1, 2, 3], [5, 7, 11, 13])
        far_axes = axes(far, 13, [3, 6, 9, 12], [5, 13, 50, 100, 500, 1000, 5000])
        to(
            23.70,
            FadeOut(rise),
            FadeOut(fall),
            FadeIn(close),
            product.animate.scale(0.82).move_to(pt(-0.52, 2.98)),
        )
        prompts = VGroup()
        lengths = [5, 7, 11]
        value = 1
        trajectory = [(4, 1)]
        for p in lengths:
            trajectory.append((p, value))
            value *= count(6, p) / p
            trajectory.append((p, value))
        trajectory.append((13, value))

        def stroke(coords, color, width, place=near):
            return (
                VMobject()
                .set_points_as_corners([place(x, y) for x, y in coords])
                .set_stroke(color, width)
            )

        common = VGroup(stroke(trajectory, A_AQUA, 9), stroke(trajectory, A_PINK, 4.2))
        to(26.47, *(ShowCreation(m) for m in common), rate_func=linear)
        to(26.83)
        jumps = VGroup()
        for i, (n, color, t1, t2) in enumerate(
            [(1, A_PINK, 27.62, 28.99), (6, A_AQUA, 29.95, 31.16)]
        ):
            nxt = value * count(n, 13) / 13
            path = stroke([(13, value), (13, nxt)], color, 5.1)
            head = Dot(near(13, value), color=color, radius=0.101)
            marker = eq(
                r"\times\frac{" + str(count(n, 13)) + "}{13}",
                near(13, value)[0] + 1.08,
                near(13, (nxt + value) / 2)[1],
                0.97,
                color,
            )
            to(t1, FadeIn(marker))
            to(t2, ShowCreation(path), head.animate.move_to(near(13, nxt)))
            prompts.add(marker)
            jumps.add(VGroup(path, head))
        to(32.03)

        # Only the viewport changes here. All four measured jumps map to
        # their true logarithmic positions, including the tiny shared prefix.
        mini = VGroup(
            stroke(trajectory, A_AQUA, 6.5, far), stroke(trajectory, A_PINK, 3.1, far)
        )
        small = VGroup()
        for n, color in zip([1, 6], [A_PINK, A_AQUA]):
            nxt = value * count(n, 13) / 13
            small.add(
                VGroup(
                    stroke([(13, value), (13, nxt)], color, 3.6, far),
                    Dot(far(13, nxt), radius=0.080, color=color),
                )
            )
        # Carry the axes and two shared tick labels along with their points.
        # Clear the other labels before the new scale comes into view.
        anchors = VGroup(*close[:3], *close[9:11], *close[15:17])
        targets = VGroup(*far_axes[:3], *far_axes[11:15])
        old_labels = VGroup(*close[3:9], *close[11:15])
        new_labels = VGroup(*far_axes[3:11], *far_axes[15:])
        to(
            33.49,
            FadeOut(prompts),
            FadeOut(product),
            Transform(anchors, targets),
            FadeOut(old_labels, rate_func=lambda a: smooth(min(1, 4 * a))),
            FadeIn(new_labels, rate_func=lambda a: smooth(max(0, 4 * a - 3))),
            Transform(common, mini),
            Transform(jumps, small),
        )
        self.remove(anchors, new_labels)
        self.add(far_axes)

        primes = [
            p
            for p in range(17, 5001, 2)
            if all(p % d for d in range(3, int(np.sqrt(p)) + 1, 2))
        ]
        stops = np.log([13, *primes, 5000])
        paths, heads, tags = VGroup(), VGroup(), VGroup()
        for n, color in [(1, A_PINK), (6, A_AQUA)]:
            y = value * (count(n, 13) / 13)
            coords = [(13, y)]
            for p in primes:
                coords.append((p, y))
                z = np.arange(p, dtype=np.int64)
                residues = np.bincount(z * z % p, minlength=p)
                points = 1 + int(residues[(z * z * z - n * n * z) % p].sum())
                y *= points / p
                coords.append((p, y))
            coords.append((5000, y))
            paths.add(stroke(coords, color, 3.45, far))
            tags.add(eq(f"E_{n}", 5.88, far(5000, y)[1], 0.99, color))
            heads.add(Dot(far(5000, y), color=color, radius=0.080))

        def progress(alpha):
            u = interpolate(stops[0], stops[-1], alpha)
            k = np.searchsorted(stops, u, side="right") - 1
            if k >= len(stops) - 1:
                return 1.0
            return (2 * k + (u - stops[k]) / (stops[k + 1] - stops[k])) / (len(stops) * 2 - 3)

        cursor = Line(far(13, 0), far(13, 13)).set_stroke(A_YELLOW, 2.2)
        self.remove(jumps)
        initial = VGroup(*(item[0] for item in jumps))
        self.add(initial, cursor)
        to(
            37.54,
            *(ShowCreation(p, rate_func=progress) for p in paths),
            ApplyMethod(cursor.shift, far(5000, 0) - far(13, 0), rate_func=linear),
        )
        to(38.42, FadeOut(cursor), FadeIn(heads), FadeIn(tags))
        to(41.72)

        # On the log horizontal axis, the conjectured log X growth is a
        # straight line. These dashed guides convey shape, not exact constants.
        guide_pink = DashedLine(far(5, 1.55), far(5000, 1.55), dash_length=0.114)
        guide_blue = DashedLine(
            far(5, 1.27 * np.log(5)), far(5000, 1.27 * np.log(5000)), dash_length=0.114
        )
        guides = VGroup(guide_pink, guide_blue).set_stroke(WHITE, 2.45)
        to(43.47, paths.animate.set_stroke(opacity=0.53))
        to(45.21, *(ShowCreation(g) for g in guides))
        formula = VGroup(eq(r"C(\log X)", -0.10, 3.04, 1.22))
        exponent = eq("r", scale=0.87, color=A_YELLOW).next_to(formula[0], UR, buff=0.045)
        formula.add(exponent)
        to(46.60, Write(formula))
        to(47.43)
        graph = VGroup(far_axes, common, initial, paths, guides, tags, heads)
        to(48.76, graph.animate.scale(0.646).move_to(pt(-2.67, -0.35)))

        rows = VGroup()
        for i, (color, xs, ys) in enumerate(
            [
                (A_PINK, [0], [0]),
                (A_AQUA, range(-2, 3), [0]),
                (A_LAVENDER, range(-2, 3), range(-1, 2)),
            ]
        ):
            y = 1.30 - i * 1.65
            icon = VGroup(
                *(
                    Dot(pt(2.66 + x * 0.283, y + j * 0.283), color=color, radius=0.081)
                    for x in xs
                    for j in ys
                )
            )
            simplified = eq(["C", r"C\log X", r"C(\log X)^2"][i], 5.08, y, 0.96, color)
            rows.add(VGroup(icon, simplified))
        to(50.01, FadeIn(rows[0]))
        to(51.49)
        to(
            52.91,
            LaggedStartMap(GrowFromCenter, rows[1][0], lag_ratio=0.18),
            FadeIn(rows[1][1]),
        )
        to(54.16)
        to(
            55.78,
            LaggedStartMap(GrowFromCenter, rows[2][0], lag_ratio=0.058),
            FadeIn(rows[2][1]),
        )
        to(57.41)
        values = VGroup()
        for i, row in enumerate(rows):
            values.add(eq(str(i), 5.08, row[0].get_y(), 0.98, A_YELLOW))
        to(58.61, *(Transform(row[1], v) for row, v in zip(rows, values)))
        to(59.30)
        to(
            60.91,
            LaggedStart(
                *(TransformFromCopy(row[1], exponent.copy(), path_arc=-0.42) for row in rows),
                lag_ratio=0.38,
            ),
        )
        to(1879 / 30)


class WilesNotation(Scene):
    """Translate between the affine count in the Clay statement and our projective one."""

    def construct(self):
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
    """A partial sum walks up and down one vertical. The function can go farther."""

    def construct(self):
        to = play_until(self, 0)
        y0, unit = -0.59, 1.17

        def plane(z, value=0):
            return pt(1.85 + 3.28*z, y0 + unit*value)

        def tick(z, tex, dx=0):
            return VGroup(
                Line(plane(z) + 0.075*DOWN, plane(z) + 0.075*UP, stroke_width=2),
                eq(tex, scale=0.88).next_to(plane(z), DOWN, buff=0.2).shift(dx*RIGHT),
            )

        axes = VGroup(
            Arrow(plane(-2.49), plane(1.37), buff=0, stroke_width=2.3),
            Line(plane(0, -2.3), plane(0, 2.42), color=A_GREY, stroke_width=1.5),
            eq("z", 6.4, y0 - 0.33, 0.94),
        )
        inside = Rectangle(width=6.56, height=5.45, fill_color=A_AQUA,
                           fill_opacity=0.1, stroke_width=0).move_to(plane(0))
        endpoints = VGroup(tick(-1, "-1"), tick(1, "1"))
        series = eq(r"1+z+z^2+z^3+\cdots", -2.54, 3.08, 1.17, A_AQUA)[0]
        ratio = eq(r"\frac{1}{1-z}", 2.66, 3.08, 1.15, A_YELLOW)
        equals = eq("=", 1.06, 3.08, 1.08)

        def exact(left, right):
            return ParametricCurve(lambda z: plane(z, 1/(1-z)),
                                   (left, right, 0.005), color=A_YELLOW, stroke_width=4)

        # Draw each term of the sum on the same horizontal scale.
        def partial(n):
            return ParametricCurve(
                lambda z: plane(z, sum(z**i for i in range(n + 1))),
                (-1, 0.585, 0.005), color=A_AQUA, stroke_width=3.5,
            )

        plot = partial(0)
        to(2.1, ShowCreation(axes), FadeIn(endpoints))
        to(3.9, Write(series[:1]), ShowCreation(plot))
        for n, stop in enumerate((6, 7.45, 9.1)):
            a, b = [(1, 3), (3, 6), (6, len(series))][n]
            to(stop, Write(series[a:b]), Transform(plot, partial(n+1)))
        to(10.12, GrowFromCenter(inside), Transform(plot, partial(6)))
        to(11.3, Transform(plot, partial(11)))
        core = exact(-1, 0.585)
        to(13.75, Write(equals), Write(ratio), ReplacementTransform(plot, core))
        to(15.9)

        # The same moving dot and the same underline will be used for both inputs.
        def evaluated(terms):
            return VGroup(*(eq(term, color=A_AQUA, scale=1.05) for term in terms)
                          ).arrange(RIGHT, buff=0.15).move_to(series)

        half = evaluated(("1", r"+", r"\frac12", r"+", r"\frac14", r"+", r"\frac18", r"+", r"\cdots"))
        half_tick = tick(0.5, r"\frac12")
        half_tick[1].set_color(A_AQUA)
        walker = Dot(plane(0.5), radius=0.087, color=A_AQUA)

        def underline(term):
            return Line(term.get_left(), term.get_right(), color=A_AQUA,
                        stroke_width=3.2).set_y(2.42)

        to(17.24, FadeIn(half_tick), GrowFromCenter(walker), FadeOut(equals),
           core.animate.set_stroke(opacity=0.3))
        generic = series.copy()
        to(18.45, ReplacementTransform(series, half))
        cursor = underline(half[0])
        to(18.86, ShowCreation(cursor))
        trails = VGroup()
        for i, end in enumerate((20.04, 21.13, 22.02, 22.65, 23.08)):
            point = plane(0.5, 2 - 2**(-i))
            jump = Line(walker.get_center(), point, color=A_AQUA, stroke_width=4)
            trails.add(jump)
            self.add(jump, walker)
            to(end, ShowCreation(jump), walker.animate.move_to(point),
               Transform(cursor, underline(half[2*i])))
            if i < 3:
                bead = Dot(point, color=A_AQUA, radius=0.042)
                trails.add(bead)
                self.add(bead)
        two = Dot(plane(0.5, 2), radius=0.095, color=A_YELLOW)
        two_label = eq("2", scale=0.91, color=A_YELLOW).next_to(two, LEFT, buff=0.18)
        to(23.72, ReplacementTransform(walker, two), Write(two_label),
           FadeOut(cursor), core.animate.set_stroke(opacity=1))
        to(23.97)

        # Keep the argument fixed at -2. Zoom out vertically to fit the growing
        # steps, scaling the earlier traces and the function by the same amount.
        negative = evaluated(("1", "-2", "+4", "-8", "+16", r"-\cdots"))
        minus_tick = tick(-2, "-2", 0.59)
        minus_tick.add(Line(plane(-2) + 0.07*DR, plane(-2) + 0.26*DR,
                            color=A_AQUA, stroke_width=1.6))
        minus_tick[1].set_color(A_AQUA)
        walker = Dot(plane(-2), radius=0.087, color=A_AQUA)
        to(25.42, FadeOut(trails), FadeOut(two_label), FadeOut(two),
           FadeOut(half_tick), FadeIn(minus_tick), GrowFromCenter(walker),
           ReplacementTransform(half, negative), core.animate.set_stroke(opacity=0.35))
        cursor = underline(negative[0])
        to(26.68, ShowCreation(cursor))
        start, scale, history = 0, unit, VGroup()
        label = None
        for i, (end, value, new_scale) in enumerate([
            (28.35, 1, unit), (30.05, -1, unit), (31.3, 3, 0.82),
            (32.6, -5, 0.49), (33.96, 11, 0.225),
        ]):
            if i:
                to(end - 0.85, FadeOut(label), Transform(cursor, underline(negative[i])),
                   history.animate.stretch(new_scale/scale, 1, about_point=plane(-2)),
                   core.animate.stretch(new_scale/scale, 1, about_point=plane(-2)),
                   walker.animate.move_to(plane(-2) + UP*new_scale*start))
            point = plane(-2) + UP*new_scale*value
            step = ArcBetweenPoints(walker.get_center(), point, angle=-1.38*np.sign(value),
                                    color=A_AQUA, stroke_width=3.6)
            history.add(step)
            self.add(step, walker)
            to(end-0.27, ShowCreation(step), MoveAlongPath(walker, step))
            label = eq(str(value), scale=0.89, color=A_AQUA).next_to(point, RIGHT, buff=0.26)
            to(end, FadeIn(label), step.animate.set_stroke(opacity=0.52))
            start, scale = value, new_scale
        to(34.7, Transform(cursor, underline(negative[-1])))

        # Return to the original scale. The two initial steps remain in view
        # as the continuation crosses -1 and hits a different point at -2.
        to(36.12, FadeOut(cursor), FadeOut(history[2:]), FadeOut(label), FadeOut(walker),
           FadeOut(negative), FadeIn(generic), ratio.animate.scale(1.1),
           core.animate.stretch(unit/scale, 1, about_point=plane(-2)).set_stroke(opacity=1),
           history[:2].animate.stretch(unit/scale, 1, about_point=plane(-2)))
        extension = exact(-2.28, -1).reverse_points()
        to(39.22, ShowCreation(extension))
        target = Dot(plane(-2, 1/3), radius=0.093, color=A_YELLOW)
        answer = eq(r"\frac13", scale=1.12, color=A_YELLOW).next_to(target, UR, buff=0.19)
        to(40.03, GrowFromCenter(target))
        to(41.16, Write(answer))
        to(41.84)
        to(43.04, inside.animate.set_fill(opacity=0.19), core.animate.set_stroke(width=6))
        to(45.82, inside.animate.set_fill(opacity=0.1), core.animate.set_stroke(width=4),
           ShowPassingFlash(extension.copy().set_stroke(width=7), time_width=0.65))
        walker = Dot(plane(-2), radius=0.08, color=A_AQUA)
        to(46.34, GrowFromCenter(walker), FadeOut(generic))
        for path, end in zip(history[:2], (47.21, 48.06)):
            to(end, MoveAlongPath(walker, path), path.animate.set_stroke(opacity=1))
        last = ArcBetweenPoints(plane(-2, -1), plane(-2, 3), angle=-1.35,
                                color=A_AQUA, stroke_width=3.6)
        three = eq("3", scale=0.89, color=A_AQUA).next_to(last.get_end(), RIGHT, buff=0.26)
        to(49.28, MoveAlongPath(walker, last), ShowCreation(last))
        to(49.73, FadeIn(three))
        to(50.46)

        # Unfold the convergence interval into the half-plane of the product.
        real, imaginary, product, continued, center, one = continuation_plane()
        to(51.75, FadeOut(VGroup(walker, three, last, ratio, axes, endpoints, inside, core, minus_tick,
                                history[:2], extension, target, answer)))
        to(52.76, FadeIn(real), FadeIn(one), FadeIn(product[2:5]))
        to(54.71, FadeIn(imaginary), FadeIn(product[:2]), Write(product[5]))
        gold, name = continued
        gold.stretch_to_fit_width(7.12-0.57, about_edge=RIGHT)
        to(56.42, FadeIn(gold), Write(name))
        to(60.57, gold.animate.stretch_to_fit_width(14.24, about_edge=RIGHT))
        to(61.42, GrowFromCenter(center))
        self.clear()
        self.add(continuation_plane())
        to(1903/30)


def continuation_plane():
    """Same scale as OneEulerFactor. The imaginary axis itself is off screen."""
    x1, x32, y = -2.72, 0.57, -1.78
    real = VGroup(
        Arrow(pt(-5.95, y), pt(5.95, y), buff=0, stroke_width=2.3),
        eq(r"\Re(s)", 6.16, y - 0.47, 0.78),
    )
    grid = VGroup(
        *(Line(pt(x, -4), pt(x, 4)) for x in (-6.01, x1, 3.86)),
        *(Line(pt(-7.12, b), pt(7.12, b)) for b in (y, y + 3.29)),
    ).set_stroke(A_GREY, 1.15, opacity=0.25)
    imaginary = VGroup(
        grid,
        Arrow(pt(-6.01, 1.51), pt(-6.01, 2.6), buff=0, stroke_width=2.3),
        eq(r"\Im(s)", -6.01, 2.99, 0.78),
    )
    product = VGroup(
        Rectangle(width=7.12-x32, height=8, stroke_width=0,
                  fill_color=A_AQUA, fill_opacity=0.13).move_to(pt((7.12+x32)/2, 0)),
        DashedLine(pt(x32, -4), pt(x32, 4), color=A_AQUA, stroke_width=2, dash_length=0.1),
        Line(pt(x32 + 0.07, y), pt(5.58, y), color=A_AQUA, stroke_width=5),
        Circle(radius=0.076, stroke_width=3, color=A_AQUA).move_to(pt(x32, y)),
        eq(r"\frac32", x32, -2.52, 1, A_AQUA).set_backstroke(BLACK, 7),
        eq(r"\prod_p L_p(E,s)", 3.32, 0.19, 1.05, A_AQUA),
    )
    extension = VGroup(
        Rectangle(width=14.24, height=8, stroke_width=0,
                  fill_color=A_YELLOW, fill_opacity=0.09),
        eq(r"L(E,s)", x1, 0.19, 1.14, A_YELLOW),
    )
    return VGroup(
        real, imaginary, product, extension,
        Dot(pt(x1, y), color=A_PINK, radius=0.09),
        eq("1", x1, -2.33, 1.02, A_PINK).set_backstroke(BLACK, 7),
    )


class OrderOfZero(Scene):
    """Sample all three functions at the same h, on the same vertical scale."""

    def construct(self):
        to = play_until(self, 0)
        plane = continuation_plane()
        real, imag, product, extension, anchor, one = plane
        self.add(plane)

        # Keep the point from the preceding scene. The interval between the
        # two inputs will become the horizontal coordinate on the next plot.
        origin = pt(-3.52, -0.37)
        unit = 2.34

        def at(h, y=0):
            return origin + unit * pt(h, y)

        middle = pt(-1.18, origin[1])
        line = Line(pt(-5.83, origin[1]), pt(5.83, origin[1])).set_stroke("#969faa", 2)
        axis = Line(at(-1.25), at(1.22)).set_stroke("#969faa", 2)
        s_axis = eq("s", scale=0.92).next_to(line, RIGHT, buff=0.17)
        title = eq("L(E,1)", -2.72, 0.19, 1.14, A_YELLOW)
        to(0.57)
        to(1.92, FadeOut(imag), FadeOut(product), FadeOut(extension[0]),
           ReplacementTransform(extension[1], title))
        to(2.9, Indicate(anchor, color=A_PINK, scale_factor=1.8))
        to(4.54)
        to(5.92, ReplacementTransform(real[0], line), FadeOut(real[1]), FadeIn(s_axis),
           anchor.animate.move_to(middle), one.animate.move_to(middle + DOWN * 0.55),
           title.animate.move_to(pt(0, 1.77)))
        sample = Dot(middle + 4.62*RIGHT, color=A_AQUA, radius=0.092)
        s = eq("s", scale=0.93, color=A_AQUA).next_to(sample, DOWN, buff=0.28)
        to(6.5, GrowFromCenter(sample), FadeIn(s), FadeOut(s_axis))
        to(8.65, VGroup(sample, s).animate.shift(-3.42 * RIGHT))
        to(9.37, VGroup(sample, s).animate.shift(2.48 * RIGHT))
        gap = Line(middle, sample.get_center()).set_stroke(A_AQUA, 5)
        distance = eq("h", scale=0.98, color=A_AQUA).next_to(gap, UP, buff=0.2)
        to(10.06, ShowCreation(gap))
        to(10.72, Write(distance))
        definition = eq("h=s-1", 0, 1.77, 1.13)
        to(11.71, FadeOut(title), FadeIn(definition))
        to(12.1)

        vertical = Line(at(0, -1.15), at(0, 1.3)).set_stroke("#969faa", 2)
        zero = eq("0", scale=0.78).next_to(origin, DR, buff=0.21)
        h_label = eq("h", scale=0.92, color=A_AQUA).next_to(axis, RIGHT, buff=0.14)
        tick = Line(at(0, 1) - 0.07 * RIGHT, at(0, 1) + 0.07 * RIGHT)
        y_one = eq("1", scale=0.8).next_to(tick, UL, buff=0.18).set_backstroke(BLACK, 6)
        to(13.36, FadeOut(anchor), FadeOut(gap), FadeOut(s), ReplacementTransform(line, axis),
           definition.animate.move_to(pt(origin[0], 3.05)), sample.animate.move_to(at(0.88)),
           ReplacementTransform(distance, h_label, path_arc=0.9), FadeOut(one))
        to(13.86, FadeIn(zero), FadeIn(vertical), FadeIn(tick), FadeIn(y_one))

        # The dots on the right are copies of the graph heights. A fixed
        # baseline lets the eye compare the rates even near the intersection.
        colors = (A_YELLOW, A_AQUA, A_PINK)
        xs = (0.83, 3.43, 6.03)
        curves, names, bases, markers, rods, values = [], [], [], [], [], []
        cursor = Line(at(0.88, -1.06), at(0.88, 1.14)).set_stroke(WHITE, 1.9, 0.52)
        for i, (x, color) in enumerate(zip(xs, colors)):
            curve = ParametricCurve(
                lambda h: at(h, h ** (2 - i)), (-1.06, 1.06, 0.01),
                color=color, stroke_width=4.25,
            )
            curves.append(curve)
            names.append(eq(("h^2", "h", "1")[i], x, 3.05, 1.31, color))
            base = pt(x, origin[1])
            bases.append(Line(base - 0.50*RIGHT, base + 0.50*RIGHT).set_stroke(A_GREY, 2.1))
            markers.append(Dot(radius=0.091, color=color).set_backstroke(BLACK, 2))
            rods.append(VGroup(
                Line(ORIGIN, UP).set_stroke(color, 8),
                Dot(radius=0.096, color=color),
            ))
            values.append(eq((r"\frac14", r"\frac12", "1")[i], x, -1.34, 0.98, color))

        def place(i, h):
            height = h ** (2 - i)
            markers[i].move_to(at(h, height))
            base = bases[i].get_center()
            end = base + unit * height * UP
            rods[i][0].set_points_as_corners([base, end])
            rods[i][1].move_to(end)

        # Update only the measurements already introduced. Negative inputs
        # put the middle sample below the axis while the square stays above.
        def sweep(n, start, end):
            group = VGroup(cursor, sample, *markers[:n], *rods[:n])

            def update(m, alpha):
                h = interpolate(start, end, alpha)
                cursor.set_x(at(h)[0])
                sample.move_to(at(h)).set_opacity(min(1, abs(h) * 8))
                for i in range(n):
                    place(i, h)

            return UpdateFromAlphaFunc(group, update)

        def project(i, h):
            # Carry a copy of the actual ordinate across to the other view.
            lo = at(h)
            source = VGroup(
                Line(lo, markers[i].get_center()).set_stroke(colors[i], 6),
                markers[i].copy(),
            )
            return TransformFromCopy(source, rods[i])

        place(0, 0.88)
        to(14.86, ShowCreation(curves[0]), Write(names[0]))
        to(15.28, FadeIn(cursor), GrowFromCenter(markers[0]), FadeIn(bases[0]))
        to(15.88, project(0, 0.88))
        to(17.86, sweep(1, 0.88, 0.012))
        to(18.15)
        to(18.88, sweep(1, 0.012, 0.50))

        # Stop at 1/2. Dividing by h doubles the displayed height each time.
        half = eq(r"\frac12", scale=0.84, color=A_AQUA).next_to(at(0.5), DOWN, buff=0.21)
        half.set_backstroke(BLACK, 6)
        arrows = []
        for i in (1, 2):
            mid = (xs[i-1] + xs[i]) / 2
            arrows.append(VGroup(
                Arrow(pt(mid - 0.77, 3), pt(mid + 0.77, 3), buff=0, stroke_width=3.6),
                eq(r"\divisionsymbol h", mid, 3.46, 0.73),
            ))

        def divide(i, start):
            place(i, 0.5)
            # Slide a copy across without changing its length, then stretch
            # it to the new height. The input cursor never moves on a divide.
            duplicate = rods[i-1].copy()
            self.add(duplicate)
            to(start + 0.70, ShowCreation(arrows[i-1][0]), FadeIn(arrows[i-1][1]),
               FadeIn(bases[i]), duplicate.animate.shift((xs[i]-xs[i-1])*RIGHT))
            to(start + 1.32, ReplacementTransform(duplicate, rods[i]),
               FadeIn(values[i]), Write(names[i]))
            to(start + 1.97, ShowCreation(curves[i]))
            to(start + 2.37, TransformFromCopy(rods[i][1], markers[i]))

        to(19.25, FadeIn(half), FadeIn(values[0]))
        divide(1, 19.25)
        labels = VGroup(half, values[0], values[1])
        to(22.69, FadeOut(labels), sweep(2, 0.5, 0.008))
        to(23.63, sweep(2, 0.008, 0.5), FadeIn(labels))
        divide(2, 23.63)
        to(27.97)

        def follow(i, color=A_YELLOW):
            return ShowPassingFlash(
                arrows[i][0].copy().set_fill(color).set_stroke(color, width=2), time_width=0.8,
            )

        to(28.6, FadeOut(labels), FadeOut(values[2]), FadeOut(zero),
           *(a[0].animate.set_color("#9099a2") for a in arrows))
        to(29.62, sweep(3, 0.5, 0.86), follow(0))
        to(30.64, follow(1))
        to(32.93, sweep(3, 0.86, 0.004))
        to(33.23)
        # Approach from the other side as well, then show the limits.
        to(34.36, sweep(3, 0.004, -0.77))
        to(35.96, sweep(3, -0.77, 0))
        to(36.55, FadeIn(zero), FadeOut(cursor), FadeOut(sample), FadeOut(markers[1]),
           Indicate(rods[2][1], scale_factor=1.85, color=A_PINK))

        # Count the remaining divisions from each possible starting point.
        heading = words("Order of vanishing", 3.43, -1.83, 0.96)
        counts = [eq(str(2 - i), xs[i], -2.84, 1.31, colors[i]) for i in range(3)]
        to(37.87, Write(heading))
        to(38.52)
        to(39.32, Indicate(names[0], color=colors[0], scale_factor=1.26), follow(0))
        to(40.05, follow(1))
        to(40.69, FadeIn(counts[0], shift=0.14*DOWN))
        to(41.26)
        to(42.01, Indicate(names[1], color=colors[1], scale_factor=1.26), follow(1, A_AQUA))
        to(42.64, FadeIn(counts[1], shift=0.14*DOWN))
        to(43.44)
        to(44.51, Indicate(names[2], color=colors[2], scale_factor=1.26))
        to(45.42, Indicate(rods[2][1], color=colors[2], scale_factor=1.75))
        to(46.36, FadeIn(counts[2], shift=0.14*DOWN))
        to(48.15)
        to(1463 / 30, FadeOut(Group(*self.mobjects)))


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
    """Test the slope numerically, then ask what forces the intercept."""

    def construct(self):
        # Cue times are seconds within minute 23 of the narration.
        frame = 67

        def to(second, *animations, **kwargs):
            nonlocal frame
            end = round(second * 30)
            assert end > frame
            duration = (end - frame - 1e-6) / 30
            frame = end
            if animations:
                self.play(*animations, run_time=duration, **kwargs)
            else:
                self.wait(duration)

        # Use the actual L-functions for both the graph and its secants.
        grid = np.linspace(0.5, 1.5, 1001)
        pink = real_L(1, grid)
        blue = real_L(6, grid)
        # Divide the usual completion by its factor at 1. The central
        # value is unchanged, and the functional equation still has sign -1.
        completed = (12 / np.pi) ** (grid - 1) * gamma(grid) * blue
        assert np.max(np.abs(completed + completed[::-1])) < 1e-10
        assert abs(blue[500]) < 1e-12

        def wide(s, y=0):
            return pt(10.25 * (s - 1), 0.12 + 2.34 * y)

        def small(s, y=0):
            # Leave room for the entire semicircular sweep, including the dot.
            return pt(-2.46 + 6.04 * (s - 1), 1.90 * y)

        def axes(at):
            lines = VGroup(Line(at(0.42), at(1.58)), Line(at(1, -1.35), at(1, 1.31)))
            ticks = VGroup()
            for x in [0.5, 1, 1.5]:
                ticks.add(Line(at(x) - UP * 0.08, at(x) + UP * 0.08))
            marks = VGroup(
                eq("0.5", scale=0.73).next_to(at(0.5), DOWN, buff=0.20),
                eq("1", scale=0.79).next_to(at(1), DR, buff=0.19),
                eq("1.5", scale=0.73).next_to(at(1.5), DOWN, buff=0.20),
                eq("s", scale=0.83).next_to(at(1.58), RIGHT, buff=0.19),
            )
            lines.set_stroke("#8b949f", 1.75)
            ticks.set_stroke(A_GREY, 2.25)
            return VGroup(lines, ticks, marks)

        def plot(coords, ys, color, a=0, b=1000):
            path = [coords(grid[i], ys[i]) for i in range(a, b + 1, 5)]
            return VMobject().set_points_as_corners(path).set_stroke(color, 4.7)

        def point_on(at, ys, h):
            return at(1 + h, np.interp(1 + h, grid, ys))

        def ring(location, color, radius=0.4):
            hoop = Circle(radius=0.125).move_to(location).set_stroke(color, 3.6)

            def grow(m, a):
                m.set_width(2 * interpolate(0.125, radius, a))
                m.set_stroke(opacity=1 - a)

            return UpdateFromAlphaFunc(hoop, grow, remover=True, rate_func=rush_from)

        axes1 = axes(wide)
        graph1, graph6 = plot(wide, pink, A_PINK), plot(wide, blue, A_AQUA)
        name1 = eq("L(E_1,s)", -4.08, 1.98, 0.94, A_PINK)
        name6 = eq("L(E_6,s)", -4.08, -0.85, 0.94, A_AQUA)
        to(3.03, FadeIn(axes1))
        to(4.64, ShowCreation(graph1), FadeIn(name1))
        to(6.32, ShowCreation(graph6), FadeIn(name6))
        to(7.06)
        pink_center, center = wide(1, pink[500]), wide(1)
        one = Dot(wide(0.5, pink[0]), color=A_PINK, radius=0.11)
        to(7.56, GrowFromCenter(one))
        to(8.97, MoveAlongPath(one, plot(wide, pink, A_PINK, 0, 500)))
        height = Line(center, pink_center).set_stroke(A_PINK, 4.6)
        pink_value = eq(r"L(E_1,1)\approx 0.656", 2.95, 2.77, 0.97, A_PINK)
        to(9.6, ShowCreation(height), ring(pink_center, A_PINK))
        to(11.44, Write(pink_value))
        to(12.25)
        to(13.4, height.animate.set_stroke(width=8), rate_func=there_and_back)
        to(14.47, *(FadeOut(m) for m in [height, pink_value, graph1, name1, one]))

        # Bring the point to 1. A secant approaches its tangent as h shrinks.
        crossing = Dot(wide(0.5, blue[0]), color=A_AQUA, radius=0.116)
        to(14.88, GrowFromCenter(crossing))
        to(15.90, MoveAlongPath(crossing, plot(wide, blue, A_AQUA, 0, 500)))
        h0 = 0.425
        foot = wide(1 + h0)
        peak = point_on(wide, blue, h0)
        run = Line(center, foot).set_stroke(WHITE, 3.6)
        rise = Line(foot, peak).set_stroke(A_AQUA, 4.3)
        h_mark = eq("h", scale=0.86).next_to(run, DOWN, buff=0.14)
        sample = Dot(peak, color=A_YELLOW, radius=0.107)
        to(16.54, ShowCreation(run), FadeIn(h_mark), ring(center, A_AQUA))
        to(17.18, ShowCreation(rise), GrowFromCenter(sample))

        def endpoints(v):
            slope = np.interp(1 + v, grid, blue) / v
            return [wide(1 + t, t * slope) for t in (-0.255, 0.49)]

        secant = Line(*endpoints(h0)).set_stroke(A_YELLOW, 3.3)
        quotient = eq(r"\lim_{h\to 0}\frac{L(E_6,1+h)}{h}", 3.36, -1.90, 1.07)
        self.add(secant, crossing, sample)
        to(18.09, ShowCreation(secant))
        to(19.4, Write(quotient))
        to(20.17)
        assembly = VGroup(secant, run, rise, h_mark, sample, crossing)

        def shrink(g, alpha):
            h = interpolate(h0, 0.001, alpha)
            endpoint = point_on(wide, blue, h)
            base = wide(1 + h)
            g[0].set_points_as_corners(endpoints(h))
            g[1].set_points_as_corners([center, base])
            g[2].set_points_as_corners([base, endpoint])
            g[3].set_x((base[0] + center[0]) / 2).set_opacity(np.clip((h - 0.08) * 16, 0, 1))
            g[4].move_to(endpoint).set_opacity(np.clip(h * 32, 0, 1))

        to(22.12, UpdateFromAlphaFunc(assembly, shrink))
        self.remove(assembly)
        self.add(secant, crossing)
        derivative = eq(r"L'(E_6,1)=", scale=0.99, color=A_YELLOW)
        formula = VGroup(derivative, quotient.copy()).arrange(RIGHT, buff=0.17)
        formula.move_to(pt(3.34, -1.9))
        to(23.39, quotient.animate.move_to(formula[1]), FadeIn(derivative, shift=0.17 * RIGHT))
        to(23.89)
        slope = eq(r"L'(E_6,1)\approx 1.902", 3.22, -1.75, 1.07, A_YELLOW)
        to(25.11, FadeOut(derivative), FadeOut(quotient), FadeIn(slope))
        to(25.68)
        # A second colored trace detaches the tangent visually from the curve.
        to(26.83, ShowPassingFlash(secant.copy().set_stroke(WHITE, 6), time_width=0.32))
        to(28.69)

        # A finite drawing cannot settle the central value. Mask just that
        # neighborhood while we look at the functional equation.
        blind = Dot(center, radius=0.214, color=BLACK)
        rim = Circle(radius=0.215).move_to(center).set_stroke(WHITE, 2.7)
        to(29.91, FadeOut(secant), FadeOut(slope), FadeOut(crossing))
        to(30.89, ring(center, A_AQUA, 0.70), GrowFromCenter(blind), FadeIn(rim))
        to(31.34)
        # Keep the 1 tick readable while masking the tiny neighborhood.
        to(
            32.65,
            blind.animate.scale(2.25),
            rim.animate.scale(2.25),
            axes1[2][1].animate.shift(0.25 * DR),
        )
        query = eq("?", center[0], center[1], 0.97)
        to(33.23, FadeIn(query))
        to(34.77)

        # Unequal absolute heights at matching distances from 1.
        axes2 = axes(small)
        axes2[2][1].shift(0.165 * DR)
        small_origin = small(1)
        small_graph = plot(small, blue, A_AQUA)
        function = VGroup(
            eq("F(s)=", scale=0.96, color=A_AQUA),
            eq("c(s)", scale=0.96, color=A_YELLOW),
            eq("L(E_6,s)", scale=0.96, color=A_AQUA),
        )
        function.arrange(RIGHT, buff=0.10).move_to(pt(4.05, 1.44))
        mask = VGroup(blind, rim, query)
        self.add(mask)
        to(35.48, FadeOut(name6))
        to(
            36.84,
            Transform(axes1, axes2),
            Transform(graph6, small_graph),
            mask.animate.scale(0.68).move_to(small_origin),
            FadeIn(function[2]),
        )
        distance = 0.45

        def gauge(at, h):
            base, top = small(1 + h), point_on(small, at, h)
            return VGroup(
                Line(base, top).set_stroke(A_YELLOW, 3.8),
                Dot(top, radius=0.108, color=A_YELLOW),
            )

        right, left = gauge(blue, distance), gauge(blue, -distance)
        to(37.67, ShowCreation(right[0]), GrowFromCenter(right[1]))
        to(38.71, ShowCreation(left[0]), GrowFromCenter(left[1]))
        to(39.46)
        to(40.18, FadeIn(function[1], shift=LEFT * 0.13))
        norm = eq("c(1)=1", 4.05, 0.47, 0.86, A_YELLOW)
        to(41.20, Write(norm))
        to(41.53)
        # Only the completed curve has the half-turn symmetry.
        self.add(graph6, right, left, mask)
        to(
            43.00,
            Transform(graph6, plot(small, completed, A_AQUA)),
            Transform(right, gauge(completed, distance)),
            Transform(left, gauge(completed, -distance)),
            FadeIn(function[0]),
        )
        to(43.48, graph6.animate.set_stroke(opacity=0.49), left.animate.set_opacity(0.41))
        turning = VGroup(plot(small, completed, A_AQUA, 500, 1000), right.copy())
        self.add(turning, mask)
        to(45.74, Rotate(turning, PI, about_point=small_origin))
        to(
            46.35,
            FadeOut(turning),
            graph6.animate.set_stroke(opacity=1),
            left.animate.set_opacity(1),
        )
        relation = eq("F(1+h)=-F(1-h)", 4.05, -0.98, 0.94, A_AQUA)
        to(47.27, FadeIn(relation))
        pair = VGroup(left, right)

        def converge(g, alpha):
            h = interpolate(distance, 0.078, alpha)
            for measurement, dx in zip(g, [-h, h]):
                end = point_on(small, completed, dx)
                measurement[0].set_points_as_corners([small(1 + dx), end])
                measurement[1].move_to(end)

        self.add(pair, mask)
        to(49.51, UpdateFromAlphaFunc(pair, converge))
        to(50.65)
        self.remove(pair)
        self.add(left, right, mask)
        to(
            51.32,
            FadeOut(mask),
            FadeOut(left[0]),
            FadeOut(right[0]),
            left[1].animate.move_to(small_origin),
            right[1].animate.move_to(small_origin),
        )
        to(51.40)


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
    CONFIG = {"n": 3, "title": "A proof sketch", "title_color": A_ORANGE}

    def construct(self):
        self.play(Write(words(f"Part {self.n}", y=2, scale=1.5)))
        # The shorter title would otherwise write in only one second.
        self.play(Write(words(self.title, scale=1.5, color=self.title_color)), run_time=2)
        self.wait()


class SharedValues(Scene):
    """Tip the coordinate plane. Two proposed heights must sit on one surface."""

    def construct(self):
        # Collapse the actual seven points and O into a count. There is no
        # canonical way of recovering P simply by undoing this animation.
        grid, cell = residue_grid(5, pt(2.64, 0), 4.8)
        dots = finite_points(6, 5, cell, A_AQUA, 0.13)
        extra = Dot(cell(4, 4) + RIGHT * 0.9, radius=0.12, color=A_YELLOW)
        infinity = eq(r"\mathcal O", scale=0.84, color=A_YELLOW).next_to(extra, UP)
        initial = eq("(12,36)", -3.5, 1.15, 1.57, A_AQUA)
        reduced = eq("(2,1)", -3.5, -1.15, 1.57, A_AQUA)
        down = Arrow(initial.get_bottom(), reduced.get_top(), buff=0.19, color=A_YELLOW)
        arrow = Arrow(reduced.get_right(), cell(2, 1), buff=0.22, color=A_AQUA)
        ring = Circle(radius=0.23, color=A_YELLOW).move_to(cell(2, 1))
        self.play(Write(initial), FadeIn(grid), run_time=1)
        self.play(GrowArrow(down), TransformFromCopy(initial, reduced), run_time=1.2)
        self.play(GrowArrow(arrow), GrowFromCenter(dots[2]), ShowCreation(ring), run_time=1)
        self.play(
            LaggedStartMap(GrowFromCenter, VGroup(*[d for j, d in enumerate(dots) if j != 2]),
                            lag_ratio=0.26),
            FadeIn(extra), FadeIn(infinity), run_time=1.3,
        )
        self.play(FadeOut(VGroup(grid, down, initial, reduced, ring, arrow, infinity)), run_time=0.65)
        row = VGroup(*[d.copy() for d in dots], extra.copy()).arrange(RIGHT, buff=0.44)
        self.play(ReplacementTransform(VGroup(*dots, extra), row), run_time=1.25)
        count = eq("8", 0, 0, 2.55, A_YELLOW)
        self.play(ReplacementTransform(row, count), run_time=1)
        self.wait(0.45)
        self.play(FadeOut(count), run_time=0.45)

        # World coordinates are (x, y, value). Orthographic projection keeps
        # the two heights directly above their common point even as we tilt.
        def project(x, y, z, t=1):
            a, b = 65 * DEGREES * t, 12 * DEGREES * t
            u = x * np.cos(b) - y * np.sin(b)
            v = x * np.sin(b) + y * np.cos(b)
            return 1.55 * np.array([u, v * np.cos(a) + 0.33 * (z - 3) * np.sin(a),
                                    np.zeros_like(u)]).T

        def height(x, y):
            return 4 + 0.5*x + (0.42 - 0.12*x)*(y - 0.12*x) - 0.26*np.sin(PI*x/2)

        def lattice(t, lift=0):
            mesh = VGroup()
            xs = np.linspace(-3.2, 3.2, 65)
            ys = np.linspace(-2.15, 2.15, 41)
            for x, y in [(xs, v) for v in ys[::4]] + [(u, ys) for u in xs[::4]]:
                path = project(x, y, lift*height(x, y), t)
                mesh.add(VMobject().set_points_as_corners(path))
            return mesh.set_stroke("#596979", 1.3, 0.6)

        def trace(pink, t, left=5, right=-3, shadow=False):
            x = np.linspace(-2.9, 2.9, 233)
            y = 0.12*x + (0.365*(x*x-4) if pink else 0)
            z = height(x, y)
            if pink:
                u = np.clip(x/4 + 0.5, 0, 1)
                z += left + (right-left)*u*u*(3-2*u)
            path = project(x, y, 0 if shadow else z, t)
            return VMobject().set_points_as_corners(path).set_stroke(
                A_PINK if pink else A_AQUA, 2.8 if shadow else 5.5, 0.37 if shadow else 1
            )

        def loc(x, z, t=1):
            return project(x, 0.12*x, z, t)

        def pivot(t):
            return VGroup(
                lattice(t), trace(False, t, shadow=True), trace(True, t, shadow=True),
                trace(False, t), trace(True, t),
                *(Dot(loc(x, 0, t), radius=0.084, color=A_YELLOW) for x in (-2, 2))
            )

        world = pivot(0)
        self.play(FadeIn(world[0]), run_time=0.7)
        self.play(ShowCreation(world[3]), ShowCreation(world[4]), run_time=1.65)
        self.play(*[GrowFromCenter(d) for d in world[5:]], run_time=0.55)
        self.add(world)
        self.play(UpdateFromAlphaFunc(world, lambda m, t: m.become(pivot(t))), run_time=2.6)

        def pin(x, z, color):
            return Dot(loc(x, z), radius=0.109, color=color, stroke_width=1.3, stroke_color=BLACK)

        def number(x, z, color, offset):
            return eq(str(z), scale=1.3, color=color).move_to(loc(x, z) + offset)

        stems = VGroup(*(DashedLine(loc(x, 0), loc(x, 3 if x < 0 else 5),
                                    dash_length=0.082, color=A_GREY, stroke_width=2)
                         for x in (-2, 2)))
        markers = VGroup()
        for i, (x, actual, proposed, offset) in enumerate([
            (-2, 3, 8, 0.61*UP + 0.36*RIGHT),
            (2, 5, 2, 0.53*UP + 0.39*LEFT),
        ]):
            delta = proposed - actual
            a = pin(x, actual, A_AQUA)
            b = pin(x, proposed, A_PINK)
            first = number(x, actual, A_AQUA, offset)
            second = number(x, proposed, A_PINK, -offset if i else offset)
            gap = Line(loc(x, actual), loc(x, proposed), color=A_YELLOW, stroke_width=3)
            self.play(ShowCreation(stems[i]), GrowFromCenter(a), Write(first), run_time=0.8)
            self.play(ShowCreation(gap), GrowFromCenter(b), Write(second), run_time=0.8)
            self.wait(0.6)
            self.play(FadeOut(second), run_time=0.4)

            def close(group, alpha):
                curve, b, gap = group
                diff = delta*(1-alpha)
                curve.become(trace(True, 1, 0 if i else diff, diff if i else -3))
                p = loc(x, actual + diff)
                b.move_to(p)
                gap.set_points_as_corners([loc(x, actual), loc(x, actual + diff)])

            self.play(UpdateFromAlphaFunc(VGroup(world[4], b, gap), close), run_time=1.65)
            agreed = pin(x, actual, A_YELLOW)
            self.remove(a, b, gap)
            self.add(agreed)
            self.play(Flash(agreed.get_center(), color=A_YELLOW, flash_radius=0.34,
                            line_length=0.18), first.animate.set_color(A_YELLOW), run_time=0.74)
            markers.add(agreed, first)
            self.wait(0.45)
        surface = lattice(1)
        self.add(surface, world[3], world[4], markers)
        self.play(UpdateFromAlphaFunc(surface, lambda m, t: m.become(lattice(1, t))),
                  run_time=2.25)
        self.wait(1.2)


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
        self.play(FadeIn(inputs), run_time=1.15)
        self.play(
            FadeIn(outputs), LaggedStartMap(GrowArrow, links, lag_ratio=0.23), run_time=1.92
        )
        self.wait(0.88)

        # Stand the second row on end; encode an arrow by the dot at its elbow.
        grid, loc = residue_grid(6, pt(-3.26, 0.18), 4.58)
        self.play(
            FadeOut(links),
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
    """The mean of two rank-one Gram matrices can have rank two."""

    def construct(self):
        # A unit disk keeps the lengths fixed. Within each trial the arrows
        # rotate together. The parallel arrows are offset slightly for clarity.
        x, y, r = 4.36, 1.91, 1.39

        def disk(center):
            return Circle(radius=r, color="#53616B", stroke_width=2.3).move_to(center)

        def vector(origin, direction, color):
            return Arrow(origin, origin + r*direction, color=color, buff=0,
                         stroke_width=7.3, tip_width_ratio=4.1)

        def marker(center):
            return Dot(center, radius=0.07, color=WHITE)

        def matrix(center, sign, shade):
            bracket = eq(
                r"\left(\begin{matrix}\phantom{-1}&\phantom{-1}\\"
                r"\phantom{-1}&\phantom{-1}\end{matrix}\right)",
                center, -0.65, 1.21,
            )
            return VGroup(
                bracket, eq("1", center-0.53, -0.27, 1.06, A_GREY),
                eq("1", center+0.53, -1.03, 1.06, A_GREY),
                eq(sign, center+0.53, -0.27, 1.23, shade),
                eq(sign, center-0.53, -1.03, 1.23, shade),
            )

        anti, same, mean = [pt(k, y) for k in (-x, x, 0)]
        center_grid = disk(mean)
        middle = VGroup(vector(mean, RIGHT, A_AQUA), vector(mean, UP, A_PINK), marker(mean))
        elbow = VMobject().set_points_as_corners(
            [mean + s*0.34 for s in (RIGHT, UR, UP)]
        ).set_stroke(A_YELLOW, 3)
        ghost = matrix(0, "0", A_YELLOW)
        self.play(ShowCreation(center_grid), GrowArrow(middle[0]), GrowArrow(middle[1]),
                  FadeIn(middle[2]), ShowCreation(elbow), FadeIn(ghost), run_time=1.45)
        self.wait(0.5)
        grids = VGroup(disk(anti), disk(same))
        self.play(
            ReplacementTransform(center_grid, grids[0]),
            ReplacementTransform(center_grid.copy(), grids[1]),
            FadeOut(VGroup(middle, elbow, ghost)), run_time=1,
        )

        left = VGroup(vector(anti, RIGHT, A_AQUA), vector(anti, LEFT, A_PINK), marker(anti))
        right = VGroup(vector(same-0.135*UP, RIGHT, A_AQUA),
                       vector(same+0.135*UP, RIGHT, A_PINK), marker(same))
        minus, plus = matrix(-x, "-1", A_ORANGE), matrix(x, "+1", A_GREEN)
        self.play(GrowArrow(left[0]), GrowArrow(left[1]), FadeIn(left[2]),
                  FadeIn(minus, 0.17*UP), run_time=0.95)
        self.play(GrowArrow(right[0]), GrowArrow(right[1]), FadeIn(right[2]),
                  FadeIn(plus, 0.17*UP), run_time=0.95)
        self.play(Rotate(left, 0.85*PI, about_point=anti),
                  Rotate(right, 0.85*PI, about_point=same), run_time=2.4)
        self.wait(0.7)

        # Copy the two signed entries onto the number line before finding
        # their midpoint. The two ones on each diagonal never change.
        h = 2.18
        base = pt(0, -2.32)
        axis = VGroup(Line(base-3.38*RIGHT, base+3.38*RIGHT, color=A_GREY, stroke_width=1.7))
        axis.add(*(Line(base + k*h*RIGHT - 0.115*UP, base + k*h*RIGHT + 0.115*UP,
                        color=A_GREY, stroke_width=2) for k in (-1, 0, 1)))
        ends = VGroup()
        signs = VGroup()
        for i, sign, shade in [(-1, "-1", A_ORANGE), (1, "+1", A_GREEN)]:
            p = base + i*h*RIGHT
            ends.add(Dot(p, radius=0.107, color=shade))
            signs.add(eq(sign, p[0], p[1]-0.47, 1.15, shade))
        zero = eq("0", 0, base[1]-0.47, 1.14, A_YELLOW)
        mid = Dot(base, radius=0.112, color=A_YELLOW)
        self.play(ShowCreation(axis), run_time=0.8)
        self.play(
            TransformFromCopy(minus[3], signs[0], path_arc=0.5),
            TransformFromCopy(plus[4], signs[1], path_arc=-0.5),
            GrowFromCenter(ends[0]), GrowFromCenter(ends[1]), run_time=1.15,
        )
        other_mid = mid.copy()
        self.play(TransformFromCopy(ends[0], mid), TransformFromCopy(ends[1], other_mid),
                  Write(zero), run_time=1.2)
        self.remove(other_mid)
        target = matrix(0, "0", A_YELLOW)
        other_diagonal = target[:3].copy()
        self.play(
            TransformFromCopy(minus[:3], target[:3]),
            TransformFromCopy(plus[:3], other_diagonal),
            TransformFromCopy(zero, target[3]), TransformFromCopy(zero, target[4]),
            run_time=1.18,
        )
        self.remove(other_diagonal)
        result = VGroup(vector(mean, RIGHT, A_AQUA), vector(mean, UP, A_PINK), marker(mean))
        angle = elbow.copy().set_opacity(1)
        ghost_grid = disk(mean)
        self.play(ShowCreation(ghost_grid), GrowArrow(result[0]), GrowArrow(result[1]),
                  FadeIn(result[2]), run_time=1.15)
        self.play(ShowCreation(angle), run_time=0.5)
        self.wait(1)

        # Signed errors can average to zero. Convert the very same lengths
        # to areas and the apparent right angle disappears.
        lengths = VGroup(*(Line(base, d.get_center(), color=c, stroke_width=6)
                          for d, c in zip(ends, [A_ORANGE, A_GREEN])))
        self.play(ShowCreation(lengths[0]), ShowCreation(lengths[1]), run_time=1.15)
        self.wait(0.68)
        self.play(FadeOut(result), FadeOut(angle), FadeOut(ghost_grid),
                  FadeOut(target), run_time=0.8)
        self.play(FadeOut(zero), FadeOut(mid), run_time=0.45)
        areas, values = VGroup(), VGroup()
        for direction, shade in [(-1, A_ORANGE), (1, A_GREEN)]:
            center = base + h/2*(direction*RIGHT + UP)
            areas.add(Square(side_length=h, stroke_width=3, color=shade,
                             fill_color=shade, fill_opacity=0.28).move_to(center))
            values.add(eq("1", scale=1.42, color=shade).move_to(center))
        self.play(
            *(ReplacementTransform(s.copy().stretch(1e-4, 1, about_edge=DOWN), s)
              for s in areas), run_time=1.42,
        )
        self.play(Write(values), run_time=0.65)
        self.wait(0.5)
        self.play(FadeOut(VGroup(signs, axis, lengths, ends)),
                  VGroup(areas, values).animate.shift(UP*0.45), run_time=0.7)
        answer = eq(r"\frac{(-1)^2+(+1)^2}{2}=1", 0, -2.89, 1.2)
        self.play(Write(answer), run_time=1.55)
        self.wait(1.6)


class HiddenPoint(Scene):
    """The first line meets E at three real points, the next line singles out P."""

    def construct(self):
        def loc(x, y):
            return pt(-4.38 + 0.27 * x, -0.35 + 0.043 * y)

        oval = ParametricCurve(
            lambda t: loc(-3 - 3 * np.cos(t), 3 * np.sin(t) * np.sqrt(9 + 3 * np.cos(t))),
            (0, TAU, 0.03),
            color=A_AQUA,
            stroke_width=4.4,
        )
        tail = ParametricCurve(
            lambda t: loc(6 + t * t, t * np.sqrt((6 + t * t) * (12 + t * t))),
            (-2.91, 2.91, 0.03),
            color=A_AQUA,
            stroke_width=4.4,
        )
        curve = eq("y^2=x^3-36x", -4.32, -1.95, 1, A_AQUA)
        self.play(Write(curve), ShowCreation(oval), ShowCreation(tail), run_time=1.65)
        p = loc(12, 36)
        # In these coordinates the line y=3x cuts at (-3,-9), (0,0) and (12,36).
        first = Line(loc(-8, -24), loc(17, 51), color=A_YELLOW, stroke_width=3)
        self.play(ShowCreation(first), run_time=1.3)
        choices = VGroup(
            *(
                Circle(radius=0.155, stroke_width=3, color=A_PINK).move_to(loc(x, 3 * x))
                for x in [-3, 0, 12]
            )
        )
        self.play(LaggedStartMap(ShowCreation, choices, lag_ratio=0.48), run_time=1.22)
        self.wait(1)
        second = Line(
            p + pt(-4.7, 1.1), p + pt(1.61, -1.61 * 1.1 / 4.7), color=A_YELLOW, stroke_width=3
        )
        self.play(ShowCreation(second), run_time=1.4)
        self.wait(0.7)
        self.play(FadeOut(choices[:2]), FadeOut(curve), run_time=0.66)
        bundle = VGroup()
        for m in [-0.04, 0.13, 0.29, 0.72, 1.05, 1.6, 2.7, 5.8]:
            a = min(5.05, 3.92 / abs(m))
            b = min(1.52, 1.86 / abs(m))
            bundle.add(
                Line(
                    p - a * pt(1, m),
                    p + b * pt(1, m),
                    stroke_width=2,
                    stroke_opacity=0.68,
                    color=A_YELLOW,
                )
            )
        self.play(LaggedStartMap(ShowCreation, bundle, lag_ratio=0.2), run_time=1.64)
        dot = Dot(p, radius=0.113, color=A_RED)
        self.play(
            ReplacementTransform(choices[2], dot), Flash(p, color=A_RED, flash_radius=0.34)
        )
        form = eq(r"ax+by+c=0", 3.52, 1.68, 1.1)
        data = eq(r"12a+36b+c=0", 3.52, 0.39, 1.1, A_YELLOW)
        self.play(Write(form))
        self.play(TransformFromCopy(form, data), run_time=1.4)
        self.wait(1.5)
        answer = eq("P=(12,36)", 3.52, -1.14, 1.24, A_RED)
        self.play(Write(answer))
        self.wait(0.9)
        tri = triangle(2.67, -0.94, 2.22, 1.665, A_AQUA)
        self.play(
            FadeOut(form),
            FadeOut(data),
            answer.animate.shift(1.10 * DOWN),
            TransformFromCopy(dot, tri),
            run_time=1.18,
        )
        sides = lengths(tri, ("4", "3", "5"), 0.78)
        self.play(Write(sides))
        self.wait(1.2)
        self.play(FadeOut(tri), FadeOut(sides), FadeOut(answer))
        a = eq(r"m\le r", 3.54, 0.92, 1.36, A_AQUA)
        b = eq(r"r\le m", 3.54, -0.52, 1.36, A_PINK)
        self.play(Write(a))
        self.play(Write(b))
        self.play(ReplacementTransform(VGroup(a, b), eq("m=r", 3.54, 0.25, 1.69, A_YELLOW)))
        self.wait(1.4)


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


class RationalCoordinates(Scene):
    """The map (x,y) -> (x/6, y/(6 sqrt(6))) preserves the picture."""

    @staticmethod
    def panel(center, pink=False):
        # Coordinates here are screen coordinates in units of the smaller curve.
        def loc(u, v=0):
            return pt(center - 0.82 + 1.56 * u, 0.90 * v)

        def oval(t):
            x = -0.5 - 0.5 * np.cos(t)
            return loc(x, 0.5 * np.sin(t) * np.sqrt(1 - x))

        def tail(t):
            x = 1 + t * t
            return loc(x, t * np.sqrt(x * (x + 1)))

        hue = A_PINK if pink else A_AQUA
        title = eq("y^2=x^3-x" if pink else "y^2=x^3-36x", center, 3.16, 1.16, hue)
        axes = VGroup(
            Line(loc(-1.40), loc(2.46)), Line(loc(0, -2.65), loc(0, 2.65))
        ).set_stroke("#707884", 1.8)
        shape = VGroup(
            *(
                VMobject().set_points_as_corners([fn(t) for t in ts])
                for fn, ts in (
                    (oval, np.linspace(0, TAU, 251)),
                    (tail, np.linspace(-1.055, 1.055, 211)),
                )
            )
        )
        shape.set_stroke(hue, 4.35)
        y = np.sqrt(6)
        ticks = VGroup(
            *(Line(loc(i) - 0.092 * UP, loc(i) + 0.092 * UP) for i in [-1, 0, 1, 2]),
            Line(loc(0, y) - 0.092 * RIGHT, loc(0, y) + 0.092 * RIGHT),
        )
        ticks.set_stroke("#c4cbd3", 2.45)
        xlabels = VGroup()
        for i, shift in zip((-1, 0, 1, 2), (-0.40, 0.30, -0.25, 0)):
            lab = eq(
                str(i if pink else i * 6), scale=0.82, color=A_YELLOW if i == 2 else A_GREY
            )
            xlabels.add(lab.next_to(loc(i), DOWN, buff=0.26).shift(shift * RIGHT))
        ordinate = eq(r"\sqrt{6}" if pink else "36", scale=0.83, color=A_YELLOW)
        ordinate.next_to(loc(0, y), LEFT, buff=0.21)
        marker = Dot(loc(2, y), radius=0.119, color=A_YELLOW)
        guides = VGroup(
            *(
                DashedLine(loc(2, y), end, dash_length=0.085, positive_space_ratio=0.55)
                for end in (loc(2), loc(0, y))
            )
        ).set_stroke(A_YELLOW, 2.30, opacity=0.78)
        pair = eq(r"(2,\sqrt{6})" if pink else "(12,36)", center + 0.62, 1.48, 0.95, A_YELLOW)
        on_axis = VGroup(*(Dot(loc(i), radius=0.102, color=A_YELLOW) for i in (-1, 0, 1)))
        return VGroup(
            axes, shape, ticks, guides, marker, xlabels, ordinate, pair, title, on_axis
        )

    def construct(self):
        to = play_until(self, 0)
        right = self.panel(0)
        left = self.panel(-3.52, True)
        ax, curve, ticks, guides, p, xs, ys, pair, title, _ = right
        self.add(ax, curve, ticks, xs, title, p)
        to(0.93)
        to(2.10, ShowCreation(guides[0]))
        to(3.19, ShowCreation(guides[1]))
        to(3.72, FadeIn(ys))
        to(4.49, FadeIn(pair, shift=0.09 * UP))
        to(5.39)
        to(5.82, FadeOut(xs), FadeOut(ys), FadeOut(pair))

        # A duplicate of exactly the same geometric objects peels off to the left.
        chart = VGroup(*right[:5], title)
        self.clear()
        self.add(chart)
        to(8.09, chart.animate.shift(3.52 * RIGHT), FadeIn(left[:5], shift=3.52 * LEFT))
        right = self.panel(3.52)
        old_x, old_y = self.panel(-3.52)[5:7]
        self.clear()
        self.add(right[:5], right[8], left[:5])
        to(8.91, FadeIn(old_x), FadeIn(old_y), FadeIn(right[5:8]))
        to(9.39)

        def calculation(first, fraction, last):
            lines = VGroup(
                eq(first, scale=0.94, color=A_YELLOW),
                eq(r"\longmapsto", scale=0.83),
                eq(fraction, scale=0.86),
                eq("=", scale=0.90),
                eq(last, scale=0.94, color=A_YELLOW),
            )
            return lines.arrange(RIGHT, buff=0.17).move_to(pt(-3.52, 3.17))

        # Only recalibrate the labels. The yellow marker never moves.
        first = calculation("12", r"\frac{12}{6}", "2")
        to(10.31, TransformFromCopy(old_x[3], first[0], path_arc=-0.87))
        to(11.32, Write(first[1:3]))
        to(12.32, FadeIn(first[3:]))
        to(
            13.47,
            ReplacementTransform(old_x[:3], left[5][:3]),
            FadeOut(old_x[3]),
            TransformFromCopy(first[-1], left[5][-1], path_arc=-1.22),
        )
        to(14.09)
        to(14.68, FadeOut(first))

        second = calculation("36", r"\frac{36}{6\sqrt{6}}", r"\sqrt{6}")
        to(15.52, TransformFromCopy(old_y, second[0], path_arc=-0.36))
        to(16.76, Write(second[1:3]))
        to(17.51)
        to(18.35, FadeIn(second[3:]))
        to(19.38, FadeOut(old_y), TransformFromCopy(second[-1], left[6], path_arc=0.34))
        to(20.15)
        to(20.73, FadeOut(second))
        to(21.92, Write(left[8]))
        to(22.75, FadeIn(left[7], shift=0.09 * UP))
        to(23.88)

        # Compare the same part of each ordered pair before returning to the axes.
        lines = VGroup()
        for label, length in ((left[7], 0.68), (right[7], 0.50)):
            end = label.get_corner(DR) + 0.085 * DOWN + 0.18 * LEFT
            lines.add(Line(end - length * RIGHT, end).set_stroke(A_YELLOW, 2.75))
        to(24.64, *(ShowCreation(l) for l in lines))
        to(25.85)
        to(26.51, FadeOut(lines))
        for i, end in enumerate((27.19, 27.86, 28.55)):
            to(end, GrowFromCenter(left[9][i]), GrowFromCenter(right[9][i]))
        self.clear()
        self.add(left, right)
        to(30)


class CountingSolutions(Scene):
    """An overview of the same equation over the first four good primes."""

    def construct(self):
        to = play_until(self, 94.0)
        center = pt(-3.72, -0.12)
        side = 4.12
        g, pos = residue_grid(5, center, side)
        to(95.61, ShowCreation(g[0]), FadeIn(g[1]))
        equation = eq(r"y^2=x^3-36x", y=3.13, scale=1.19, color=A_AQUA)
        to(96.75, Write(equation))
        lo, hi = pos(0, 0), pos(4, 0)
        measure = VGroup(
            Line(lo + DOWN * 0.29, hi + DOWN * 0.29),
            *[Line(v + DOWN * 0.19, v + DOWN * 0.39) for v in (lo, hi)],
        )
        measure.set_stroke("#b9c3c8", 2)
        prime = eq("5", center[0], -2.98, 1.12)
        to(97.15)
        to(98.19, ShowCreation(measure), FadeIn(prime))
        to(98.96)

        # The sweep leaves exactly the affine points behind. O lives off the grid.
        def solutions(p, at):
            coords = [
                (x, y)
                for x in range(p)
                for y in range(p)
                if (y * y - x * x * x + 36 * x) % p == 0
            ]
            assert len(coords) + 1 == {5: 8, 7: 8, 11: 12, 13: 20}[p]
            return VGroup(
                *(Dot(at(x, y), radius=min(0.135, 1.28 / p), color=A_AQUA) for x, y in coords)
            ), coords

        def scan(p, at, end):
            selected, coords = solutions(p, at)
            bar = Line(at(0, 0) + 0.16 * DOWN, at(0, p - 1) + 0.16 * UP).set_stroke(A_AQUA, 2)
            ghosts = VGroup(bar, selected)

            def reveal(mob, progress):
                x = interpolate(-0.46, p - 0.54, progress)
                mob[0].set_x(at(x, 0)[0])
                mob[0].set_stroke(opacity=min(0.76, 13 * progress, 13 * (1 - progress)))
                for d, (i, j) in zip(mob[1], coords):
                    k = np.clip((x - i + 0.13) / 0.55, 0, 1)
                    d.set_width(2 * min(0.135, 1.28 / p) * (0.02 + 0.98 * k))
                    d.set_opacity(k)

            to(end, UpdateFromAlphaFunc(ghosts, reveal), rate_func=linear)
            self.remove(ghosts)
            self.add(selected)
            return selected

        affine = scan(5, pos, 102.06)
        extra = Dot(pt(-0.96, 1.94), radius=0.116, color=A_YELLOW)
        extra_label = eq(r"\mathcal O", -0.96, 2.36, 0.74, A_YELLOW)
        to(102.42)
        to(103.29, GrowFromCenter(extra), FadeIn(extra_label))
        to(104.18)
        centers = [0.54, 2.13, 3.72, 5.31]
        rule = Line(pt(-0.19, 0.69), pt(6.04, 0.69)).set_stroke("#bec7d0", 1.9)
        to(
            105.49,
            Transform(prime, eq("5", centers[0], 1.29, 1.05), path_arc=PI / 2),
            ShowCreation(rule),
            FadeOut(measure),
        )

        def count_into(i, dots, finish, print_at):
            # Each little bead is the image of exactly one point.
            source = [*dots, extra]
            flights = []
            for j, dot in enumerate(source):
                u, v = j % 4, j // 4
                dest = Dot(
                    pt(centers[i] + (u - 1.5) * 0.267, -0.64 - 0.29 * v),
                    radius=0.092,
                    color=dot.get_color(),
                )
                flights.append(TransformFromCopy(dot, dest, path_arc=-PI / 6))
            to(finish, LaggedStart(*flights, lag_ratio=0.55 / len(source)))
            total = eq(str(len(source)), centers[i], 0.13, 1.12, A_AQUA)
            to(print_at, FadeIn(total, shift=0.1 * UP))

        count_into(0, affine, 106.91, 107.44)
        for i, p, change, scanned, stacked, printed in [
            (1, 7, 108.15, 109.34, 110.37, 110.86),
            (2, 11, 112.04, 112.88, 113.69, 114.03),
            (3, 13, 114.64, 115.46, 116.36, 116.76),
        ]:
            new, pos = residue_grid(p, center, side)
            heading = eq(str(p), centers[i], 1.29, 1.05)
            to(change, FadeOut(affine), FadeOut(g), FadeIn(new), FadeIn(heading))
            g = new
            affine = scan(p, pos, scanned)
            count_into(i, affine, stacked, printed)
            if i == 1:
                to(111.42)
        to(118.20)


class SmoothCubic(Scene):
    """A double root makes the graph intersect itself."""

    def construct(self):
        def loc(x, y):
            return pt(-2.23 + 1.78 * x, 1.1 * y)

        axes = VGroup(
            Line(loc(-2.53, 0), loc(2.68, 0)), Line(loc(0, -3.16), loc(0, 3.16))
        ).set_stroke("#666D79", 1.5)
        curve, _ = real_example(1, loc)
        general = eq(r"y^2=x^3+ax+b", scale=1.36)
        self.play(Write(general), run_time=1.8)
        self.wait(0.8)
        self.play(
            general.animate.scale(0.76).move_to(pt(4.6, 2.37)),
            FadeIn(axes),
            ShowCreation(curve),
            run_time=1.6,
        )
        formula = eq("y^2=x^3-3x+b", 4.6, 2.37, 1.03)
        self.play(ReplacementTransform(general, formula))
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


class GeneratingPoints(Scene):
    """A single line finds a third point. Reflection unlocks the next line."""

    def construct(self):
        frame = 0

        def to(t, *moves, **kw):
            nonlocal frame
            end = round(t * 30)
            assert end > frame
            dt = (end - frame - 1e-6) / 30
            frame = end
            if moves:
                self.play(*moves, run_time=dt, **kw)
            else:
                self.wait(dt)

        def loc(x, y=0):
            return pt(-1.14 + 0.495 * x, -0.04 + 0.076 * y)

        def pulse(v, color, r=0.39):
            focus = Circle(radius=0.125).set_stroke(color, 3.6).move_to(v)

            def grow(m, a):
                m.set_width(2 * interpolate(0.125, r, a)).set_stroke(opacity=1 - a)

            return UpdateFromAlphaFunc(focus, grow, rate_func=rush_from, remover=True)

        # Use the same parameter values as the small graph during the zoom.
        # Beyond P extend the upper and lower branches a little farther.
        def oval(t):
            u = -0.5 - 0.5 * np.cos(t)
            return loc(6 * u, 3 * np.sqrt(6 * (1 - u)) * np.sin(t))

        def tail(t):
            if abs(t) > 1:
                t = np.sign(t) * (1 + (abs(t) - 1) * (np.sqrt(1.30) - 1) / 0.055)
            x = 6 * (1 + t * t)
            return loc(x, t * np.sqrt(6 * x * (x + 6)))

        axes = VGroup(Line(loc(-9.5), loc(14.5)), Line(loc(0, -43), loc(0, 43))).set_stroke(
            "#707884", 1.8
        )
        shape = VGroup(
            *(
                VMobject().set_points_as_corners([fn(t) for t in ts])
                for fn, ts in [
                    (oval, np.linspace(0, TAU, 251)),
                    (tail, np.linspace(-1.055, 1.055, 211)),
                ]
            )
        )
        shape.set_stroke(A_AQUA, 4.35)
        title = eq("y^2=x^3-36x", -3.95, 2.97, 1.12, A_AQUA)
        P, Q, R = loc(12, 36), loc(0), loc(-3, -9)
        reflected = loc(-3, 9)
        p = Dot(P, radius=0.119, color=A_YELLOW)
        q = Dot(Q, radius=0.111, color=A_PINK)
        pl = eq("P=(12,36)", 3.35, 3.11, 0.96, A_YELLOW)
        ql = eq("(0,0)", scale=0.91, color=A_PINK).next_to(Q, DR, buff=0.21)
        left, small = RationalCoordinates.panel(-3.52, True), RationalCoordinates.panel(3.52)
        self.add(left, small)
        extras = VGroup(*[small[i] for i in (2, 3, 5, 6, 7)], small[9][0], small[9][2])
        to(0.67, FadeOut(left), FadeOut(extras))
        to(
            2.38,
            ReplacementTransform(small[0], axes),
            ReplacementTransform(small[1], shape),
            ReplacementTransform(small[8], title),
            ReplacementTransform(small[4], p),
            ReplacementTransform(small[9][1], q),
        )
        self.clear()
        self.add(axes, shape, title, p, q)
        to(3.01, FadeIn(pl), pulse(P, A_YELLOW))
        to(3.72, FadeIn(ql), pulse(Q, A_PINK))

        # Follow the actual line through both points, then account for all roots.
        def chord(m):
            return Line(*(loc(x, 36 + m * (x - 12)) for x in (13.12, -8.10))).set_stroke(
                A_YELLOW, 3.0
            )

        line = chord(3)
        slope = eq("y=3x", -3.95, 1.90, 1.04, A_YELLOW)
        self.add(line, p, q)
        to(5.70, ShowCreation(line))
        to(6.55, FadeIn(slope, shift=0.12 * UP))
        r = Dot(R, color=WHITE, radius=0.105)
        to(7.17, GrowFromCenter(r), pulse(R, WHITE))
        to(7.63)

        sub = VGroup(eq("(3x)^2", scale=0.96, color=A_YELLOW), eq("=x^3-36x", scale=0.96))
        sub.arrange(RIGHT, buff=0.10).move_to(pt(-3.95, 1.90))
        to(8.89, ReplacementTransform(slope, sub[0]), TransformFromCopy(title, sub[1]))
        to(9.48)
        factors = VGroup(
            *(
                eq(t, scale=0.92, color=c)
                for t, c in [
                    ("x", A_PINK),
                    ("(x-12)", A_YELLOW),
                    ("(x+3)", WHITE),
                    ("=0", WHITE),
                ]
            )
        )
        factors.arrange(RIGHT, buff=0.05).move_to(pt(-3.95, 1.90))
        to(10.79, ReplacementTransform(sub, factors))
        for j, v, hue, end in [
            (0, Q, A_PINK, 11.68),
            (1, P, A_YELLOW, 12.63),
            (2, R, WHITE, 13.58),
        ]:
            # Follow one factor at a time, without stretching adjacent parentheses.
            under = Underline(factors[j], buff=0.085, color=hue, stroke_width=3.5)
            to(end, ShowPassingFlash(under, time_width=0.90), pulse(v, hue))
        rl = eq("(-3,-9)", scale=0.92).next_to(R, DOWN, buff=0.55)
        to(14.17, FadeIn(rl, shift=0.1 * DOWN))
        to(14.79)

        # With P and the white intersection as the inputs, the missing point
        # on their line is simply the same pink point.
        to(
            15.59,
            FadeOut(factors),
            line.animate.set_stroke(opacity=0.24),
            q.animate.set_opacity(0.22),
            ql.animate.set_opacity(0.22),
        )
        to(16.23, pulse(P, A_YELLOW), pulse(R, WHITE))
        second = Line(R, P).set_stroke(A_YELLOW, 3.2)
        self.add(second, p, r, q)
        to(17.68, ShowCreation(second))
        trace = Line(P, Q, stroke_width=6.5, color=WHITE)
        to(18.51, ShowPassingFlash(trace, time_width=0.40))
        to(19.17, q.animate.set_opacity(1), ql.animate.set_opacity(1), pulse(Q, A_PINK))
        to(19.81)

        # Reflection changes the sign of the height, preserving x.
        to(20.61, FadeOut(second), axes[0].animate.set_stroke("#c8d0d8", 2.65))
        mirror = Line(R, reflected).set_stroke(A_GREEN, 2.55)
        green = Dot(R, radius=0.116, color=A_GREEN)
        gl = eq("(-3,9)", scale=0.92, color=A_GREEN).next_to(reflected, UP, buff=0.26)
        self.add(mirror, r, green)
        to(21.87, ShowCreation(mirror), green.animate.move_to(reflected))
        ticks = VGroup()
        for f in (0.25, 0.75):
            mid = interpolate(R, reflected, f)
            d = 0.099 * RIGHT + 0.045 * UP
            ticks.add(Line(mid - d, mid + d).set_stroke(A_GREEN, 3.6))
        to(22.63, FadeIn(gl, shift=0.10 * UP), FadeIn(ticks), pulse(reflected, A_GREEN))
        to(23.61)
        to(
            24.61,
            *(FadeOut(m) for m in [ticks, mirror, rl, gl, r, ql]),
            axes[0].animate.set_stroke("#707884", 1.8),
            line.animate.set_stroke(opacity=1),
        )

        # Change the slope while keeping P fixed. The next intersection is
        # (-144/25, 504/125), and the sum has the negative y coordinate.
        m = (36 - 9) / (12 - (-3))
        u = m * m - 12 - (-3)
        v = 36 + m * (u - 12)
        assert abs(u + 144 / 25) < 1e-12 and abs(v - 504 / 125) < 1e-12
        assert abs(v * v - (u**3 - 36 * u)) < 1e-10
        hit, answer = loc(u, v), loc(u, -v)
        old = line.copy().set_stroke(opacity=0.24)
        self.add(old, line, p, q, green)
        to(25.34, pulse(P, A_YELLOW), pulse(reflected, A_GREEN))
        to(27.26, Transform(line, chord(m)))
        to(27.93, FadeOut(old))
        white = Dot(hit, radius=0.101, color=WHITE)
        to(28.55, GrowFromCenter(white), pulse(hit, WHITE, 0.30))
        to(29.08)
        connector = Line(hit, answer).set_stroke(A_LAVENDER, 2.6)
        added = Dot(hit, radius=0.117, color=A_LAVENDER)
        self.add(connector, white, added)
        to(29.99, ShowCreation(connector), added.animate.move_to(answer))
        to(30.67, pulse(answer, A_LAVENDER, 0.31))
        to(31.44)
        to(32.46, FadeOut(line), FadeOut(connector), FadeOut(white))
        to(34)


class VerticalLine(Scene):
    """Inverses on E6, the three points fixed by reflection, and E(Q)."""

    def construct(self):
        frame = 0

        def to(stop, *moves, **kw):
            nonlocal frame
            assert stop > frame
            duration = (stop - frame - 1e-6) / 30
            frame = stop
            if moves:
                self.play(*moves, run_time=duration, **kw)
            else:
                self.wait(duration)

        axes, branches, loc = cubic()
        # The vertical line will go straight through the 12 tick label.
        axes.remove(axes[-1])
        header = eq(r"E_6:\ y^2=x^3-36x", -4.25, 3.05, 1.05, A_AQUA)
        self.add(axes, branches, header)
        P, Q = loc(12, 36), loc(12, -36)
        a = Dot(P, radius=0.114, color=A_YELLOW)
        b = Dot(Q, radius=0.114, color=A_PINK)
        lp = eq("P=(12,36)", 1.88, 2.71, 1.01, A_YELLOW)
        lq = eq("-P=(12,-36)", 1.64, -2.71, 1.01, A_PINK)

        def ring(x, color, size=0.40):
            shell = Circle(radius=0.13).move_to(x).set_stroke(color, 4)

            def pulse(m, alpha):
                m.set_width(2 * interpolate(0.13, size, alpha))
                m.set_stroke(opacity=1 - alpha)

            return UpdateFromAlphaFunc(shell, pulse, rate_func=rush_from, remover=True)

        to(18, GrowFromCenter(a), FadeIn(lp))
        to(32, ring(P, A_YELLOW))
        guide = DashedLine(P, Q, dash_length=0.10).set_stroke(A_GREY, 2.4)
        self.add(guide, a)
        to(67, ShowCreation(guide), TransformFromCopy(a, b))
        to(86, FadeIn(lq), ring(Q, A_PINK))
        to(96)

        # The chord continues beyond both ends of the picture. There is
        # deliberately no finite dot pretending to be the point at infinity.
        chord = Line(P, Q).set_stroke(WHITE, 2.7)
        self.add(chord, a, b)
        to(113, FadeIn(chord), FadeOut(guide))
        upper = Line(P, pt(P[0], 4.25)).set_stroke(WHITE, 2.7)
        lower = Line(Q, pt(Q[0], -4.25)).set_stroke(WHITE, 2.7)
        self.add(upper, lower, a, b)
        to(135, ShowCreation(upper), ShowCreation(lower))
        whole = VGroup(upper, lower, chord)
        to(150)
        to(
            177,
            *(
                ShowPassingFlash(edge.copy().set_stroke(A_YELLOW, 7), time_width=0.72)
                for edge in [upper, lower]
            ),
        )
        to(189)

        def formula(pieces, y):
            group = VGroup(*(eq(tex, scale=1.14, color=c) for tex, c in pieces))
            return group.arrange(RIGHT, buff=0.11).move_to(pt(-4.18, y))

        zero = formula(
            [
                ("P", A_YELLOW),
                ("+", WHITE),
                ("(-P)", A_PINK),
                ("=", WHITE),
                (r"\mathcal O", WHITE),
            ],
            1.76,
        )
        identity = formula(
            [
                ("P", A_YELLOW),
                ("+", WHITE),
                (r"\mathcal O", WHITE),
                ("=", WHITE),
                ("P", A_YELLOW),
            ],
            -1.76,
        )
        to(214, Write(zero[:-1]))
        to(231, FadeIn(zero[-1], shift=0.14 * LEFT))
        to(246)
        # With P and O fixed, the same line first gives -P. Reflect it
        # back onto P to see the identity law on this very picture.
        to(
            270,
            Write(identity[:-1]),
            a.animate.set_opacity(0.30),
            lp.animate.set_opacity(0.35),
        )
        back = b.copy()
        self.add(back)
        to(300, back.animate.move_to(P).set_color(A_YELLOW))
        self.remove(back)
        a.set_opacity(1)
        to(317, FadeIn(identity[-1]), lp.animate.set_opacity(1), ring(P, A_YELLOW))
        to(334)
        to(352, *(FadeOut(obj) for obj in [zero, identity, lp, lq, a, b, whole]))

        # Approach each intercept along the actual branches. Reflection
        # fixes these points individually, so each is its own inverse.
        fixed = formula([("T", A_GREEN), ("=", WHITE), ("-T", A_GREEN)], 1.76)
        twice = formula([("2T", A_GREEN), ("=", WHITE), (r"\mathcal O", WHITE)], -1.76)
        origin = eq("0", *loc(0, -7.2)[:2], 0.68).shift(0.30 * RIGHT)
        to(366, FadeIn(origin))
        torsion = VGroup()
        for i, (root, offset, start, stop) in enumerate(
            [(-6, 1.55, 376, 407), (0, -1.55, 429, 453), (6, 1.12, 474, 498)]
        ):

            def pair(t):
                x = root + offset * (1 - t) ** 2
                y = np.sqrt(max(0, x**3 - 36 * x))
                return loc(x, y), loc(x, -y)

            top, bottom = pair(0)
            twins = VGroup(
                Line(top, bottom).set_stroke(WHITE, 2.1),
                Dot(top, radius=0.102, color=A_YELLOW),
                Dot(bottom, radius=0.102, color=A_PINK),
            )

            def meet(g, alpha):
                u, v = pair(alpha)
                g[0].set_points_as_corners([u, v + 1e-7 * DOWN])
                g[1].move_to(u)
                g[2].move_to(v)

            to(start, FadeIn(twins))
            to(stop, UpdateFromAlphaFunc(twins, meet))
            self.remove(twins)
            x = loc(root, 0)
            marker = Dot(x, radius=0.117, color=A_GREEN)
            self.add(marker)
            torsion.add(marker)
            cues = [ring(x, A_GREEN, 0.37)]
            if not i:
                cues.append(FadeIn(fixed))
            to(stop + 12, *cues)
        to(534, Write(twice))
        to(552, *(dot.animate.scale(1.29) for dot in torsion), rate_func=there_and_back)
        to(567)

        # The set below the picture gets a copy of each marked rational
        # point. Leave the ellipsis visible, then add the one extra point.
        self.add(a, b)
        to(584, GrowFromCenter(a), GrowFromCenter(b), FadeOut(fixed), FadeOut(twice))
        plot = VGroup(axes, branches, header, origin, torsion, a, b)
        to(613, plot.animate.scale(0.79).shift(UP * 0.81))
        src = [*torsion, a, b]
        slots = VGroup(
            *(
                Dot(pt(-1.02 + 0.48 * i, -2.70), radius=0.107, color=d.get_color())
                for i, d in enumerate(src)
            )
        )
        dots = eq(r"\ldots", 1.64, -2.70, 1.07)
        left = eq(r"\{", -1.56, -2.70, 1.22)
        right = eq(r"\}", 3.03, -2.70, 1.22)
        point = eq(r"\mathcal O", 2.47, -2.70, 1.12)
        tag = eq(r"E(\mathbb Q)=", -3.31, -2.70, 1.16, A_AQUA)
        to(
            649,
            LaggedStart(
                *(TransformFromCopy(p, d, path_arc=0.23) for p, d in zip(src, slots)),
                lag_ratio=0.145,
            ),
            FadeIn(left),
            FadeIn(right),
        )
        to(663, FadeIn(dots))
        to(680, FadeIn(point, shift=0.13 * UP))
        to(702, Write(tag))
        to(720)


class RecoveringAPoint(Scene):
    """The first line meets E at three real points, the next line singles out P."""

    def construct(self):
        def loc(x, y):
            return pt(-4.38 + 0.27 * x, -0.35 + 0.043 * y)

        oval = ParametricCurve(
            lambda t: loc(-3 - 3 * np.cos(t), 3 * np.sin(t) * np.sqrt(9 + 3 * np.cos(t))),
            (0, TAU, 0.03),
            color=A_AQUA,
            stroke_width=4.4,
        )
        tail = ParametricCurve(
            lambda t: loc(6 + t * t, t * np.sqrt((6 + t * t) * (12 + t * t))),
            (-2.91, 2.91, 0.03),
            color=A_AQUA,
            stroke_width=4.4,
        )
        curve = eq("y^2=x^3-36x", -4.32, -1.95, 1, A_AQUA)
        self.play(Write(curve), ShowCreation(oval), ShowCreation(tail), run_time=1.65)
        p = loc(12, 36)
        # In these coordinates the line y=3x cuts at (-3,-9), (0,0) and (12,36).
        first = Line(loc(-8, -24), loc(17, 51), color=A_YELLOW, stroke_width=3)
        self.play(ShowCreation(first), run_time=1.3)
        choices = VGroup(
            *(
                Circle(radius=0.155, stroke_width=3, color=A_PINK).move_to(loc(x, 3 * x))
                for x in [-3, 0, 12]
            )
        )
        self.play(LaggedStartMap(ShowCreation, choices, lag_ratio=0.48), run_time=1.22)
        self.wait(1)
        second = Line(
            p + pt(-4.7, 1.1), p + pt(1.61, -1.61 * 1.1 / 4.7), color=A_YELLOW, stroke_width=3
        )
        self.play(ShowCreation(second), run_time=1.4)
        self.wait(0.7)
        self.play(FadeOut(choices[:2]), FadeOut(curve), run_time=0.66)
        bundle = VGroup()
        for m in [-0.04, 0.13, 0.29, 0.72, 1.05, 1.6, 2.7, 5.8]:
            a = min(5.05, 3.92 / abs(m))
            b = min(1.52, 1.86 / abs(m))
            bundle.add(
                Line(
                    p - a * pt(1, m),
                    p + b * pt(1, m),
                    stroke_width=2,
                    stroke_opacity=0.68,
                    color=A_YELLOW,
                )
            )
        self.play(LaggedStartMap(ShowCreation, bundle, lag_ratio=0.2), run_time=1.64)
        dot = Dot(p, radius=0.113, color=A_RED)
        self.play(
            ReplacementTransform(choices[2], dot), Flash(p, color=A_RED, flash_radius=0.34)
        )
        form = eq(r"ax+by+c=0", 3.52, 1.68, 1.1)
        data = eq(r"12a+36b+c=0", 3.52, 0.39, 1.1, A_YELLOW)
        self.play(Write(form))
        self.play(TransformFromCopy(form, data), run_time=1.4)
        self.wait(1.5)
        answer = eq("P=(12,36)", 3.52, -1.14, 1.24, A_RED)
        self.play(Write(answer))
        self.wait(0.9)
        self.play(FadeOut(form), FadeOut(data), FadeOut(answer), run_time=1.4)
        a = eq(r"m\le r", 3.54, 0.92, 1.36, A_AQUA)
        b = eq(r"r\le m", 3.54, -0.52, 1.36, A_PINK)
        self.play(Write(a))
        self.play(Write(b))
        self.play(ReplacementTransform(VGroup(a, b), eq("m=r", 3.54, 0.25, 1.69, A_YELLOW)))
        self.wait(1.4)


class TheSamePicture(Scene):
    """Return to the exact two plots that began the argument."""

    def construct(self):
        left = RationalCoordinates.panel(-3.52, True)
        right = RationalCoordinates.panel(3.52)
        graphs = VGroup(left[:9], right[:9])
        self.play(FadeIn(graphs), run_time=1.1)
        self.play(Indicate(left[7]), Indicate(right[7]), run_time=1.5)
        self.wait(0.5)
        self.play(
            *[FadeOut(panel[i]) for panel in (left, right) for i in (2, 3, 4, 5, 6, 7)],
            run_time=1.05,
        )
        self.play(
            *[
                LaggedStartMap(GrowFromCenter, panel[9], lag_ratio=0.35)
                for panel in (left, right)
            ],
            run_time=1.3,
        )
        # Rescaling has hidden the distinction between the two curves. Put it
        # back by exhibiting an entire family of rational points on the right.
        right[4].set_color(A_AQUA)
        self.play(GrowFromCenter(right[4]), run_time=0.7)

        def point(x, y):
            return pt(3.52 - 0.82 + 1.56 * x / 6, 0.9 * y / (6 * np.sqrt(6)))

        group = VGroup()
        for x, y in [
            (12, -36),
            (-3, 9),
            (-3, -9),
            (25 / 4, -35 / 8),
            (25 / 4, 35 / 8),
            (-144 / 25, 504 / 125),
            (-144 / 25, -504 / 125),
        ]:
            assert np.isclose(y * y, x**3 - 36 * x)
            group.add(Dot(point(x, y), radius=0.074, color=A_AQUA))
        self.play(LaggedStartMap(GrowFromCenter, group, lag_ratio=0.44), run_time=2.3)
        self.wait(0.6)
        a = eq(r"L(E_1,1)\ne 0", -3.52, -3.1, 1.08, A_PINK)
        b = eq(r"L(E_6,1)=0", 3.52, -3.1, 1.08, A_AQUA)
        self.play(Write(a), Write(b), run_time=1.8)
        self.wait(0.7)
        self.play(
            ReplacementTransform(
                a, eq(r"\operatorname{rank} E_1(\mathbb Q)=0", -3.52, -3.1, 1.02, A_PINK)
            ),
            ReplacementTransform(
                b, eq(r"\operatorname{rank} E_6(\mathbb Q)=1", 3.52, -3.1, 1.02, A_AQUA)
            ),
            run_time=1.45,
        )
        self.wait(2.4)
        self.play(FadeOut(Group(*self.mobjects)), run_time=1.6)


# The triangle construction and the extended proof scenes remain available
# by class name. This cut follows (12, 36) from the real plot to the prime counts.
SCENES_IN_ORDER = [
    RationalCoordinates,
    CountingSolutions,
    PartOne,
    SmoothCubic,
    GeneratingPoints,
    Tangent,
    VerticalLine,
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
    RecoveringAPoint,
    TheSamePicture,
]
