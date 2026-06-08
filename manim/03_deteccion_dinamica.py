"""
Animación 3: Bucle de detección dinámica
Muestra cómo el robot detecta que un punto del globalmap ya no aparece en el
scan LiDAR, incrementa dynamic_count y finalmente lo marca para eliminación.
Render: manim -qh 03_deteccion_dinamica.py DeteccionDinamicaScene
"""
from manim import *
import numpy as np


def counter_bar(label: str, value: int, max_val: int, color, width=2.4, height=0.28):
    """Devuelve un VGroup con etiqueta + barra de progreso."""
    bg   = Rectangle(width=width, height=height, color=GREY, stroke_width=1, fill_opacity=0)
    fill_w = width * (value / max_val)
    fill = Rectangle(width=fill_w, height=height, color=color,
                     fill_color=color, fill_opacity=0.85, stroke_width=0)
    fill.align_to(bg, LEFT)
    lbl  = Text(f"{label}: {value}/{max_val}", font_size=15, color=color)
    bar  = VGroup(bg, fill)
    return VGroup(lbl, bar).arrange(DOWN, buff=0.08, aligned_edge=LEFT)


class DeteccionDinamicaScene(Scene):
    def construct(self):
        # ── Título ─────────────────────────────────────────────────────────
        title = Text("Bucle de detección dinámica", font_size=28, color=BLUE)
        self.play(Write(title))
        self.play(title.animate.scale(0.55).to_edge(UP, buff=0.2))

        # ── Escena: robot + mapa ──────────────────────────────────────────────
        #   Robot: triángulo en el lado izquierdo
        robot = Triangle(color=GREEN_C, fill_color=GREEN_D, fill_opacity=0.9).scale(0.25)
        robot.rotate(-PI / 2)
        robot.move_to(LEFT * 4.5)
        robot_lbl = Text("Robot", font_size=14, color=GREEN_C).next_to(robot, DOWN, buff=0.12)
        self.play(FadeIn(robot), Write(robot_lbl))

        # Puntos del globalmap
        map_positions = [
            RIGHT * 0.5 + UP   * 1.2,
            RIGHT * 1.2 + DOWN * 0.4,
            RIGHT * 2.2 + UP   * 0.2,   # ← este es el punto "dinámico"
            RIGHT * 1.8 + DOWN * 1.1,
            RIGHT * 0.1 + DOWN * 1.3,
        ]
        map_dots = VGroup(*[
            Dot(pos, radius=0.13, color=BLUE_C, fill_opacity=0.9)
            for pos in map_positions
        ])
        map_lbl = Text("Globalmap", font_size=14, color=BLUE_C).to_corner(UR, buff=0.5)
        self.play(FadeIn(map_dots), Write(map_lbl))

        # KD-tree label
        kd_lbl = Text("1. KD-tree sobre scan", font_size=15, color=GREY).to_edge(DOWN, buff=1.1)
        self.play(Write(kd_lbl), run_time=0.4)

        # ── Scan LiDAR (abanico de rayos) ────────────────────────────────────
        n_rays = 18
        robot_pos = robot.get_center()
        scan_radius = 3.8
        rays = VGroup()
        for i in range(n_rays):
            angle = -PI / 3 + i * (2 * PI / 3) / (n_rays - 1)
            end = robot_pos + scan_radius * np.array([np.cos(angle), np.sin(angle), 0])
            rays.add(Line(robot_pos, end, stroke_color=YELLOW, stroke_width=0.8, stroke_opacity=0.5))

        scan_lbl = Text("Scan LiDAR", font_size=14, color=YELLOW).next_to(rays, UP, buff=0.1)
        self.play(Create(rays), Write(scan_lbl), FadeOut(kd_lbl), run_time=0.6)
        self.wait(0.3)

        # ── Puntos con vecino en el scan → static_count++ ────────────────────
        static_indices = [0, 1, 3, 4]
        for idx in static_indices:
            dot = map_dots[idx]
            ring = Circle(radius=0.25, color=GREEN_C, stroke_width=2).move_to(dot.get_center())
            self.play(Create(ring), run_time=0.2)
            self.play(dot.animate.set_color(GREEN_C), FadeOut(ring), run_time=0.2)

        static_lbl = Text("static_count++  (vecino encontrado)", font_size=15, color=GREEN_C).to_edge(DOWN, buff=1.3)
        self.play(Write(static_lbl), run_time=0.3)
        self.wait(0.3)
        self.play(FadeOut(static_lbl), run_time=0.2)

        # ── El punto dinámico: sin vecino en el scan ─────────────────────────
        dyn_dot = map_dots[2]
        dyn_pos = map_positions[2]

        # Resaltar el punto
        highlight = Circle(radius=0.3, color=RED_C, stroke_width=2).move_to(dyn_pos)
        self.play(Create(highlight), dyn_dot.animate.set_color(WHITE), run_time=0.4)

        # Cruz: "sin vecino"
        cross = Cross(scale_factor=0.2, stroke_color=RED_C, stroke_width=3).move_to(dyn_pos)
        no_match_lbl = Text("Sin vecino en el scan", font_size=15, color=RED_C).next_to(dyn_dot, UP, buff=0.25)
        self.play(Write(no_match_lbl), Create(cross), run_time=0.4)
        self.wait(0.4)

        # ── Barra de dynamic_count progresando ───────────────────────────────
        max_obs = 5
        bar_group = counter_bar("dynamic_count", 0, max_obs, RED_C).to_corner(DR, buff=0.7)
        self.play(FadeIn(bar_group), FadeOut(no_match_lbl, cross, highlight), run_time=0.4)

        for i in range(1, max_obs + 1):
            new_bar = counter_bar("dynamic_count", i, max_obs, RED_C).to_corner(DR, buff=0.7)
            self.play(Transform(bar_group, new_bar), run_time=0.35)

        # ── Umbral superado → marcado para eliminación ───────────────────────
        self.wait(0.2)
        delete_lbl = Text("Umbral superado → marcado para eliminación", font_size=17, color=RED_C)
        delete_lbl.to_edge(DOWN, buff=0.6)

        explosion = Circle(radius=0.4, color=RED_C, fill_color=RED_C, fill_opacity=0.4).move_to(dyn_pos)
        self.play(
            dyn_dot.animate.set_color(RED_C).scale(1.5),
            FadeIn(explosion),
            Write(delete_lbl),
            run_time=0.6,
        )
        self.play(
            FadeOut(explosion),
            dyn_dot.animate.set_opacity(0.15),
            run_time=0.5,
        )

        pending_lbl = Text("Vóxel en pending_dynamic_voxels_", font_size=14, color=ORANGE)
        pending_lbl.next_to(delete_lbl, UP, buff=0.12)
        self.play(Write(pending_lbl), run_time=0.4)
        self.wait(2)
