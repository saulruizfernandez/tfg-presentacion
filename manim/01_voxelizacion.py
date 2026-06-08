"""
Animación 1: Discretización del espacio en vóxeles
Muestra cómo los puntos LiDAR se mapean a una cuadrícula y qué guarda VoxelInfo.
Render: manim -qh 01_voxelizacion.py VoxelizacionScene
"""
from manim import *
import numpy as np


class VoxelizacionScene(Scene):
    def construct(self):
        np.random.seed(7)

        # ── Título ──────────────────────────────────────────────────────────
        title = Text("Discretización del espacio: Vóxeles", font_size=30, color=BLUE)
        self.play(Write(title))
        self.play(title.animate.scale(0.55).to_edge(UP, buff=0.2))

        # ── Ejes ────────────────────────────────────────────────────────────
        axes = Axes(
            x_range=[-3, 3, 1], y_range=[-2, 2, 1],
            x_length=9, y_length=6,
            axis_config={"stroke_color": GREY, "stroke_width": 1, "include_tip": False},
        ).shift(DOWN * 0.3)
        self.play(Create(axes), run_time=0.5)

        # ── Nube de puntos LiDAR ─────────────────────────────────────────────
        raw = np.random.uniform(-2.6, 2.6, (30, 2))
        dots = VGroup(*[
            Dot(axes.c2p(x, y), radius=0.07, color=WHITE)
            for x, y in raw
        ])
        lbl_pts = Text("Nube de puntos LiDAR", font_size=18, color=GREY).next_to(axes, DOWN, buff=0.1)
        self.play(FadeIn(dots, shift=UP * 0.08), Write(lbl_pts), run_time=0.8)
        self.wait(0.4)

        # ── Cuadrícula de vóxeles ───────────────────────────────────────────
        grid = VGroup()
        for x in np.arange(-3, 3.1, 1):
            grid.add(Line(axes.c2p(x, -2), axes.c2p(x, 2),
                         stroke_color=YELLOW, stroke_width=1.2, stroke_opacity=0.7))
        for y in np.arange(-2, 2.1, 1):
            grid.add(Line(axes.c2p(-3, y), axes.c2p(3, y),
                         stroke_color=YELLOW, stroke_width=1.2, stroke_opacity=0.7))

        self.play(Create(grid), FadeOut(lbl_pts), run_time=0.8)

        # ── Fórmula ─────────────────────────────────────────────────────────
        formula = MathTex(
            r"v_i = \left\lfloor \frac{p_i}{s} \right\rfloor",
            font_size=30,
        ).to_corner(DR, buff=0.5)
        self.play(Write(formula))
        self.wait(0.3)

        # ── Colorear puntos por vóxel ────────────────────────────────────────
        palette = [RED, BLUE_C, GREEN_C, GOLD, PURPLE_B, TEAL_C, PINK, ORANGE]
        anims = []
        for dot, (x, y) in zip(dots, raw):
            vx = int(np.floor(x))
            vy = int(np.floor(y))
            color = palette[((vx + 3) * 2 + (vy + 2)) % len(palette)]
            anims.append(dot.animate.set_color(color).scale(1.35))
        self.play(*anims, run_time=1.4)
        self.wait(0.4)

        # ── VoxelInfo sobre un vóxel concreto ────────────────────────────────
        # Escoger el vóxel (0,0)  → celda x∈[0,1), y∈[0,1)
        vox_rect = Rectangle(
            width=axes.c2p(1, 0)[0] - axes.c2p(0, 0)[0],
            height=axes.c2p(0, 1)[1] - axes.c2p(0, 0)[1],
            color=YELLOW, fill_color=YELLOW, fill_opacity=0.15, stroke_width=2,
        ).move_to(axes.c2p(0.5, 0.5))

        info_bg = RoundedRectangle(
            width=3.4, height=1.9, corner_radius=0.15,
            fill_color="#1a1a2e", fill_opacity=0.95,
            stroke_color=YELLOW, stroke_width=1.5,
        ).shift(RIGHT * 3.5 + DOWN * 0.3)

        info_title = Text("VoxelInfo", font_size=18, color=YELLOW, weight=BOLD).move_to(info_bg.get_top() + DOWN * 0.22)
        info_lines = VGroup(
            Text("static_count:  3", font_size=14, color=GREEN_C),
            Text("dynamic_count: 0", font_size=14, color=RED_C),
            Text("hidden_count:  0", font_size=14, color=BLUE_C),
            Text("centroid: (0.52, 0.48)", font_size=14, color=GREY),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).next_to(info_title, DOWN, buff=0.12)

        arrow = Arrow(
            axes.c2p(0.5, 0.5), info_bg.get_left() + LEFT * 0.05,
            color=YELLOW, buff=0.05, stroke_width=2, tip_length=0.15,
        )

        self.play(FadeIn(vox_rect), Create(arrow), FadeIn(info_bg), run_time=0.6)
        self.play(Write(info_title), Write(info_lines), run_time=0.8)
        self.wait(2)
