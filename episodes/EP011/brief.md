# EP011 · 一条公式，藏着无限宇宙
Mandelbrot Set / 数学视觉奇观 · 三千弱水杂谈

主题：分形与复动力系统。观众：普通数学爱好者。核心问题：为何同一条二次迭代能产生复杂边界？
核心结论：从零开始迭代，参数决定轨道是否有界；有限迭代只能证实已检测到的逃逸，不能以未逃逸证明集合成员资格。
正式目标40秒，原生2160×3840/60fps；兼容发布1080×1920。当前 PREVIEW_RENDERED：40秒、540×960/30fps，包含真实三维浮雕素材、三组轨道与540帧连续数值缩放的有声工程预览，不是正式成片。
实际后端：NumPy 2.3.5 + VTK 9.6.2 三角网格和真实三维灯光，Numba 0.65.1 逐帧平面计算、mpmath 1.3.0 精度抽检，复用 engine/latex.py、engine/score.py。Sculta 对二维迭代不适用，当前开放高度场未经过 Sculta，未执行本集 Blender/Manim。
设计依据：[总纲](../../docs/master-plan.md)、[制作标准](../../docs/production-standard.md)。数学证明为本集独立推导，见 math.md。
关联：math.md、formulas.tex、storyboard.md、qa.md、manifest.json、publish.md。
