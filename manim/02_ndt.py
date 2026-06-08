"""
Animación 2: NDT Scan Matching
Muestra cómo la nube source (scan LiDAR) se alinea iterativamente con la nube
target (mapa global) maximizando la similitud con las gaussianas de cada vóxel.
Render: manim -qh 02_ndt.py NDTScene
"""
from manim import *
import numpy as np


# Forma base de la nube (L rotada suavemente)
def make_cloud_pts(seed=42):
    rng = np.random.default_rng(seed)
    pts = []
    # Rama horizontal
    for _ in range(14):
        pts.append([rng.uniform(-2.2, 0.8), rng.uniform(-0.3, 0.3)])
    # Rama vertical
    for _ in range(10):
        pts.append([rng.uniform(-0.3, 0.3), rng.uniform(-1.5, 0.8)])
    return np.array(pts)


class NDTScene(Scene):
    def construct(self):
        # ── Título ─────────────────────────────────────────────────────────
        title = Text("NDT Scan Matching", font_size=30, color=BLUE)
        self.play(Write(title))
        self.play(title.animate.scale(0.55).to_edge(UP, buff=0.2))

        # ── Nube TARGET (mapa global, azul) ──────────────────────────────────
        target_pts = make_cloud_pts(seed=42)
        target_dots = VGroup(*[
            Dot(np.append(p, 0), radius=0.09, color=BLUE_C, fill_opacity=0.85)
            for p in target_pts
        ])
        lbl_target = Text("Target — globalmap", font_size=17, color=BLUE_C).to_edge(DL, buff=0.4)
        self.play(FadeIn(target_dots), Write(lbl_target), run_time=0.7)
        self.wait(0.3)

        # ── Nube SOURCE desplazada y rotada (scan LiDAR, roja) ───────────────
        angle_off = 28 * DEGREES
        R_off = np.array([[np.cos(angle_off), -np.sin(angle_off)],
                          [np.sin(angle_off),  np.cos(angle_off)]])
        source_pts_0 = (R_off @ target_pts.T).T + np.array([1.6, -0.9])

        source_group = VGroup(*[
            Dot(np.append(p, 0), radius=0.09, color=RED_C, fill_opacity=0.85)
            for p in source_pts_0
        ])
        lbl_source = Text("Source — scan LiDAR", font_size=17, color=RED_C).to_edge(DR, buff=0.4)
        self.play(FadeIn(source_group), Write(lbl_source), run_time=0.7)
        self.wait(0.4)

        # ── Cuadrícula de vóxeles ─────────────────────────────────────────────
        grid = VGroup()
        for x in np.arange(-3, 3.1, 1.0):
            grid.add(Line(np.array([x, -2.5, 0]), np.array([x, 2.5, 0]),
                         stroke_color=GREY, stroke_width=0.8, stroke_opacity=0.45))
        for y in np.arange(-2.5, 2.6, 1.0):
            grid.add(Line(np.array([-3.5, y, 0]), np.array([3.5, y, 0]),
                         stroke_color=GREY, stroke_width=0.8, stroke_opacity=0.45))
        grid_lbl = Text("Cuadrícula de vóxeles", font_size=15, color=GREY).to_corner(UR, buff=0.5)
        self.play(Create(grid), Write(grid_lbl), run_time=0.7)
        self.wait(0.2)

        # ── Gaussianas sobre vóxeles del target ──────────────────────────────
        voxels: dict[tuple, list] = {}
        for p in target_pts:
            key = (int(np.floor(p[0])), int(np.floor(p[1])))
            voxels.setdefault(key, []).append(p)

        gaussians = VGroup()
        for (vx, vy), pts_in in voxels.items():
            arr = np.array(pts_in)
            cx, cy = arr.mean(axis=0)
            if len(arr) > 1:
                cov = np.cov(arr.T)
                sx = max(np.sqrt(abs(cov[0, 0])), 0.15) * 2.2
                sy = max(np.sqrt(abs(cov[1, 1])), 0.15) * 2.2
            else:
                sx, sy = 0.35, 0.35
            blob = Ellipse(width=sx, height=sy,
                          color=BLUE_B, fill_color=BLUE_D,
                          fill_opacity=0.25, stroke_width=1.2)
            blob.move_to(np.array([cx, cy, 0]))
            gaussians.add(blob)

        gauss_lbl = Text("Gaussianas por vóxel", font_size=15, color=BLUE_B).next_to(grid_lbl, DOWN, buff=0.1)
        self.play(FadeIn(gaussians), Write(gauss_lbl), run_time=0.8)
        self.wait(0.4)

        # ── Score ─────────────────────────────────────────────────────────────
        score_lbl = Text("Score:", font_size=18, color=YELLOW).to_corner(UL, buff=0.5)
        score_val = Text("0.11", font_size=22, color=YELLOW, weight=BOLD).next_to(score_lbl, RIGHT, buff=0.2)
        self.play(Write(score_lbl), Write(score_val))

        # ── Alineación iterativa ─────────────────────────────────────────────
        # Deshacemos el desplazamiento y la rotación en 3 pasos
        steps = [
            (np.array([-0.55, 0.32, 0]), -9.5 * DEGREES, "0.42"),
            (np.array([-0.55, 0.30, 0]), -9.5 * DEGREES, "0.74"),
            (np.array([-0.50, 0.28, 0]), -9.0 * DEGREES, "0.96"),
        ]
        iter_lbl = Text("Iteración →", font_size=16, color=GREY)

        for shift_v, rot_a, score_str in steps:
            new_score = Text(score_str, font_size=22, color=YELLOW, weight=BOLD).next_to(score_lbl, RIGHT, buff=0.2)
            iter_lbl.to_corner(UL, buff=0.5).shift(DOWN * 0.55)
            self.play(
                source_group.animate.shift(shift_v).rotate(rot_a, about_point=ORIGIN),
                Transform(score_val, new_score),
                FadeIn(iter_lbl, shift=RIGHT * 0.1),
                run_time=0.75,
            )
            self.play(FadeOut(iter_lbl), run_time=0.2)
            self.wait(0.2)

        # ── Convergencia ──────────────────────────────────────────────────────
        conv = Text("¡Convergencia! — pose corregida", font_size=22, color=GREEN_C).to_edge(DOWN, buff=0.4)
        self.play(Write(conv))
        self.wait(1.8)
