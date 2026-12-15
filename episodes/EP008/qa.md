# EP008 首轮全长本地工程预览 · 2026-12-15

基线 main 188770b28d58bcab3e132c3ba483379138bb732f。本会话Linux容器实际执行（非用户电脑），NumPy 2.3.5、VTK 9.6.2/EGL、pdfLaTeX、FFmpeg；X显示警告后实际渲染成功。

| 项目 | 结果 | 证据 |
|---|---|---|
| 定义与拓扑证明 | PASS（本轮数学审阅） | math.md |
| 单位范数与映射不变 | PASS | 9×256=2304采样，误差5.55e-16/9.44e-16 |
| 投影圆拟合及分母 | PASS | 半径极差≤1.56e-15，最小分母0.3368645573 |
| 链接数数值复验 | PASS | 36对，128/256点最大误差6.535e-4/1.633e-4；非链接对照5.53e-19 |
| 公式编译 | PASS | 5条真实TeX，无Missing character |
| 渲染期完整Alpha几何 | PASS | 1350帧，指定范围内零越界 |
| 媒体解码 | PASS | qa_story 实际全片解码；540×960/30fps/1350帧/45.000秒，H264/yuv420p，AAC 48kHz双声道 |
| 最终画面亮像素横向 | PASS（限定区域） | 0帧越界；不等于全图层或真机验收 |
| 音频 | PASS | -15.05 LUFS-I，-2.66 dBTP |
| 关键帧 | PASS（可辨识，非终审） | 9张；完整圆环可见，公式及文字未明显裁切；仍有留白、部分球面点遮挡、硬切、色彩重合和层次不足 |
| 本集Sculta、Blender、Manim | NOT_RUN | 复用实际VTK管线，未运行本集正式工具链 |
| 正式4K60、物理手机、90分、发布 | NOT_RUN | 工程预览 |

实际渲染期Alpha包围盒 [xmin,xmax,ymin,ymax] 跨帧最小[68,323,347,546]、最大[151,406,413,612]。qa_story最终MP4限定亮像素带跨帧最小[68,323,278,546]、最大[151,406,413,612]；音频及解码均通过。5条公式、8组文字图层边界断言通过。实际运行28.72秒（含数学计算、编译及编码），视频3,094,654字节，SHA256 992669a49e53cac7236cb52a10908643f6fd1808dc3aaa1ed9c19ec4a6f235e1；fibers.npz 33,948字节，SHA256 9edb854c221eb3b45c2e7883e65a018cf54d155f3a0ab4a5c49f327a22332d4a（保存投影圆与目标基点，四维样本由源码复现）。
源码Git blob实测与回读一致：engine/hopf.py 29a0931e506105bbf1a4bd052abaa0372fff4d7d；engine/hopf_preview.py 2f194c35c6ff8fcb32c26f8868c56ae57af1bd4d；formulas.tex ea70a5318e8a01723117317c6c34518545d65f55。
复现：使用既有 requirements/lorenz.txt 环境（复用其中管线函数，未验证新安装）；python -m engine.hopf；OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 python -m engine.hopf_preview；python -m engine.qa_story --path renders/EP008_hopf/preview.mp4 --width 540。媒体及公式日志本地生成，Git保存源码与记录。正式样片不计数。
