"""
Animación 4: Descubrimiento de obstáculos ocultos
Muestra cómo un punto que estaba detrás de un obstáculo dinámico aparece en el
scan cuando el robot se acerca, se incrementan los contadores y se añade al mapa.
Render: manim -qh 04_ocultos.py OcultosScene
"""
from manim import *
import numpy as np


class OcultosScene(Scene):
    def construct(self):
        # ── Título ─────────────────────────────────────────────────────────
        title = Text("Descubrimiento de obstáculos ocultos", font_size=27, color=BLUE)
        self.play(Write(title))
        self.play(title.animate.scale(0.55).to_edge(UP, buff=0.2))

        # ── Escena inicial ───────────────────────────────────────────────────
        robot_start = LEFT * 5.0

        robot = Triangle(color=GREEN_C, fill_color=GREEN_D, fill_opacity=0.9).scale(0.25)
        robot.rotate(-PI / 2).move_to(robot_start)
        robot_lbl = Text("Robot", font_size=13, color=GREEN_C).next_to(robot, DOWN, buff=0.1)

        # Obstáculo dinámico en el globalmap (cuadrado rojo semitransparente)
        obstacle = Rectangle(
            width=0.8, height=1.6,
            color=RED_C, fill_color=RED_D, fill_opacity=0.8, stroke_width=2,
        ).move_to(RIGHT * 0.5)
        obs_lbl = Text("Obstáculo dinámico\n(en globalmap)", font_size=13, color=RED_C, line_spacing=0.7)
        obs_lbl.next_to(obstacle, UP, buff=0.15)

        # Punto oculto detrás del obstáculo
        hidden_dot = Dot(RIGHT * 2.2 + UP * 0.1, radius=0.14, color=BLUE_C, fill_opacity=0.9)
        hidden_lbl = Text("Obstáculo oculto", font_size=13, color=BLUE_C).next_to(hidden_dot, RIGHT, buff=0.15)
        hidden_qmark = Text("?", font_size=28, color=BLUE_C, weight=BOLD).move_to(hidden_dot.get_center())

        self.play(FadeIn(robot), Write(robot_lbl), FadeIn(obstacle), Write(obs_lbl))
        self.play(FadeIn(hidden_qmark))
        self.wait(0.4)

        # ── Rayos LiDAR bloqueados por el obstáculo ──────────────────────────
        blocked_rays = VGroup()
        for angle in np.linspace(-PI/5, PI/5, 10):
            end = robot_start + 3.2 * np.array([np.cos(angle), np.sin(angle), 0])
            # Recortar el rayo en el obstáculo
            ray_end = np.clip(end, [-6, -3, 0], [obstacle.get_left()[0] - 0.02, 3, 0])
            blocked_rays.add(
                Line(robot_start, ray_end,
                     stroke_color=YELLOW, stroke_width=1.0, stroke_opacity=0.6)
            )
        blocked_lbl = Text("LiDAR bloqueado por el obstáculo", font_size=14, color=YELLOW)
        blocked_lbl.to_edge(DOWN, buff=0.9)
        self.play(Create(blocked_rays), Write(blocked_lbl), run_time=0.6)
        self.wait(0.5)

        # ── Depth map: el obstáculo crea la "sombra" ─────────────────────────
        shadow = Rectangle(
            width=2.8, height=1.7,
            color=RED_C, fill_color=RED_C, fill_opacity=0.08,
            stroke_width=1, stroke_opacity=0.4,
        ).move_to(RIGHT * 1.6)
        shadow_lbl = Text("Depth map — zona oculta", font_size=13, color=RED_C).next_to(shadow, DOWN, buff=0.1)
        self.play(
            FadeIn(shadow), Write(shadow_lbl),
            FadeOut(blocked_lbl), FadeOut(blocked_rays),
            run_time=0.6,
        )
        self.wait(0.4)

        # ── Robot se acerca ──────────────────────────────────────────────────
        robot_near = LEFT * 1.8
        approach_lbl = Text("Robot se acerca (< confirmation_radius)", font_size=14, color=GREEN_C)
        approach_lbl.to_edge(DOWN, buff=0.9)
        self.play(
            robot.animate.move_to(robot_near),
            robot_lbl.animate.move_to(robot_near + DOWN * 0.38),
            Write(approach_lbl),
            run_time=1.0,
        )
        self.wait(0.3)

        # ── El punto oculto aparece en el nuevo scan ─────────────────────────
        self.play(
            FadeOut(hidden_qmark),
            FadeIn(hidden_dot),
            Write(hidden_lbl),
            run_time=0.5,
        )

        # Rayo que alcanza el punto oculto
        ray_to_hidden = Line(
            robot_near, hidden_dot.get_center(),
            stroke_color=YELLOW, stroke_width=2, stroke_opacity=0.9,
        )
        self.play(Create(ray_to_hidden), run_time=0.4)
        self.wait(0.2)

        # ── Contadores: hidden_count y close_hidden_count ────────────────────
        self.play(FadeOut(approach_lbl, shadow_lbl, shadow), run_time=0.3)

        def make_bar(label, val, max_v, color, width=2.3, height=0.26):
            bg   = Rectangle(width=width, height=height, color=GREY, stroke_width=1, fill_opacity=0)
            fw   = width * (val / max_v)
            fill = Rectangle(width=fw, height=height, color=color,
                             fill_color=color, fill_opacity=0.85, stroke_width=0)
            fill.align_to(bg, LEFT)
            lbl  = Text(f"{label}: {val}/{max_v}", font_size=14, color=color)
            return VGroup(lbl, VGroup(bg, fill)).arrange(DOWN, buff=0.07, aligned_edge=LEFT)

        max_v = 4
        bar_hidden = make_bar("hidden_count", 0, max_v, BLUE_C)
        bar_close  = make_bar("close_hidden_count", 0, max_v, TEAL_C)
        bars = VGroup(bar_hidden, bar_close).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        bars.to_corner(DR, buff=0.6)
        self.play(FadeIn(bars), run_time=0.4)

        for i in range(1, max_v + 1):
            new_h = make_bar("hidden_count",       i, max_v, BLUE_C)
            new_c = make_bar("close_hidden_count", i, max_v, TEAL_C)
            new_bars = VGroup(new_h, new_c).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
            new_bars.to_corner(DR, buff=0.6)
            self.play(Transform(bars, new_bars), run_time=0.38)

        # ── Umbral superado → punto añadido al mapa ───────────────────────────
        self.wait(0.2)
        added_lbl = Text("Umbral superado → punto añadido al globalmap", font_size=16, color=GREEN_C)
        added_lbl.to_edge(DOWN, buff=0.7)

        glow = Circle(radius=0.35, color=GREEN_C, fill_color=GREEN_C, fill_opacity=0.35)
        glow.move_to(hidden_dot.get_center())

        self.play(
            hidden_dot.animate.set_color(GREEN_C).scale(1.4),
            FadeIn(glow),
            Write(added_lbl),
            run_time=0.6,
        )
        self.play(FadeOut(glow), run_time=0.4)

        centroid_eq = MathTex(
            r"\mathbf{C}_{\text{nuevo}} = \frac{n\,\mathbf{C}_{\text{ant}} + \mathbf{P}}{n+1}",
            font_size=24,
        ).next_to(added_lbl, UP, buff=0.2)
        self.play(Write(centroid_eq), run_time=0.6)
        self.wait(2)
