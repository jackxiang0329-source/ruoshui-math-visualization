# EP050 首轮全长工程预览及构图复验 · 2026-12-15

基线 main 82b823e14300cdf5e7f083de0a16561b2d6084ff。实际运行于会话Linux容器，不是用户电脑。使用既有 NumPy/SciPy/VTK 9.6.2/EGL、pdfLaTeX、FFmpeg；X显示警告后离屏渲染成功。没有本集Sculta、Blender或Manim运行。

| 检查 | 结果 | 证据 |
|---|---|---|
| 数学推导与离散频率 | PASS（本轮审阅） | math.md |
| DFT直接求和、逆FFT、Parseval | PASS | 32系数对照9.04e-16；逆变换1.20e-15；能量差4.44e-16 |
| 1/5/20/64项误差、遗漏能量及闭合 | PASS | RMS 0.328945923/0.169453660/0.028600730/0.002109279 |
| 已知纯频率测试 | PASS | k=3系数为1，常数为0，容差1e-12 |
| LaTeX | PASS | 四条真实pdfLaTeX编译，无Missing character |
| 构图修复 | PASS（工程范围） | 首版主体偏小，开场轮廓不完整；相机放大比例.67→.90并在开场显示完整轮廓，重新渲染 |
| 渲染期几何Alpha范围 | PASS | 全1350帧零越界；包围盒跨帧最小[71,357,341,597]、最大[117,385,362,618] |
| 视频解码及限定亮像素带 | PASS | qa_story实际全1350帧，横向0越界；限定区域含RMS标签，不等于全部图层审计 |
| 音频 | PASS | -15.05 LUFS-I、-2.66 dBTP |
| 关键帧 | PASS（可辨识，非艺术终审） | 13张修正版截图，开场轮廓完整；主体仍偏平面、细小频率圆难辨、对照线几乎重合、固定镜头硬切 |
| 正式工具链、4K60、真机、90分评分及发布 | NOT_RUN | 540p工程预览，不计正式完成 |

实际修正版540×960/30fps、1350帧/45.000秒，H264/yuv420p、AAC 48kHz双声道。程序报告20.90秒（含计算、编译、编码）。视频2,689,468字节，SHA256 88b809548ae981bb9c152ecfc7ebe82532e6a8f7527fc5d847f30e1a2a5318db。原始系数NPZ 33,683字节，SHA256 41f2a4c5b9c0867d16cfd2642c4ff77110cb2f0df6aab912e000638c00736a24。首版视频已被修正版替换，首版SHA256 e09ebb844741b8bfc03306d47dd7172b0cd01d0b7575499ee60f16285d1e9dbe（历史运行记录，不作为当前产物）。
源码回读与本地blob一致：engine/fourier.py 6d109a86e3a0533dbda52615149d64ffc7aaec55；engine/fourier_preview.py 48afdb8faf7b002e9bf1e07aedba9616606c8afe；formulas.tex 489d25c62c28450840fc818a3c9ad83d6346cf4e。
复现：已有 requirements/lorenz.txt 环境（含SciPy，未验证从零安装）；python -m engine.fourier；OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 LP_NUM_THREADS=2 python -m engine.fourier_preview；python -m engine.qa_story --path renders/EP050_fourier/preview.mp4 --width 540。生成原始系数、TeX/PDF/PNG/log、report.json、预览与关键帧，本地交付；不提交普通Git媒体大文件。
