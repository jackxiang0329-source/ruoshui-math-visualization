"""Standalone vertical formula motion test, not yet the composited episode."""
from pathlib import Path
from manim import Scene, MathTex, FadeIn, FadeOut, config, WHITE

ROOT=Path(__file__).resolve().parents[1]
config.pixel_width=540
config.pixel_height=960
config.frame_rate=30
config.frame_width=9
config.frame_height=16
config.background_color='#101527'


class EP001Formulas(Scene):
    def construct(self):
        formulas=[line.strip() for line in (ROOT/'episodes/EP001/formulas.tex').read_text().splitlines()
                  if line.strip() and not line.lstrip().startswith('%')]
        if len(formulas)!=4:
            raise ValueError('Expected four EP001 formulas')
        for source in formulas:
            expression=MathTex(source,color=WHITE)
            expression.scale_to_fit_width(min(expression.width,6.15))
            expression.move_to([-0.54,4.4,0])
            self.play(FadeIn(expression),run_time=.4)
            self.wait(2.1)
            self.play(FadeOut(expression),run_time=.5)
