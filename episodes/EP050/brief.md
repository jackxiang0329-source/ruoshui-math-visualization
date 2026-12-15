# EP050 · 旋转的圆，画出一只水獭
Fourier Series / 数学视觉奇观 · 三千弱水杂谈

- 分类：傅里叶分析、复数与信号重构；受众：普通数学爱好者。
- 核心问题：一组旋转向量怎样逼近闭合轮廓？
- 核心结论：周期离散样本可用DFT精确重构；按模长保留嵌套频率集合，样本网格上的均方误差单调不增。有限项不等于任意连续点精确重构。
- 目标45秒、原生2160×3840/60fps、1080×1920发布版。
- 当前 PREVIEW_RENDERED：45秒540×960/30fps有声工程预览；平面数学对象嵌入VTK三维场景，不冒充体积模型。
- 后端：NumPy、SciPy周期三次样条、VTK/EGL、pdfLaTeX、FFmpeg；本集Sculta、Blender、Manim未运行。
- 原创资产：engine/fourier.py 内36个手工设计轮廓控制点，不使用已有角色轮廓；音乐复用项目原创程序。
- 依据：[总纲](../../docs/master-plan.md)、[标准](../../docs/production-standard.md)；独立数学推导见 math.md。
