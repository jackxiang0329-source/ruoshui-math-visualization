# EP011 本地首轮三维预览质检 · 2026-12-15

基线 main 6992bcdfff0710764538e73fcac27c6d0f9a51fb。实测在本会话 Linux 容器，非用户电脑。VTK 9.6.2 / NumPy 2.3.5 / OpenCV 4.13.0 / Pillow 12.3.0，实际 pdfLaTeX 和 FFmpeg。无 Blender、Sculta、Manim 本地运行。

| 检查 | 结果 | 证据 |
|---|---|---|
| 数学定义、逃逸判据 | PASS（本轮审阅） | math.md 独立证明，严格>2 |
| 数值回归 | PASS | 9已知轨道，500标量对照，共轭、上限一致性、有限网格 |
| 三维网格 | PASS（有限采样） | 3组193×193顶点，分别73,728三角面，全部坐标有限 |
| Sculta | N/A（本次预览） | 开放数值高度场用VTK；不是Sculta建模；正式适用资产仍待评估 |
| LaTeX | PASS | 3条 pdfLaTeX 真实编译，无 Missing character；高分辨率透明图层 |
| 画幅 | PASS（渲染期几何及文字图层） | 360帧非零Alpha几何轮廓 x=43–432、y=278–655 内；三组文字/公式图层bbox通过 |
| 媒体 | PASS | ffprobe: 540×960, 30fps, 360帧, 12.000秒, H264/yuv420p, AAC 48kHz 双声道；ffmpeg -xerror 全片解码成功 |
| 声音 | PASS（工程指标） | -14.89 LUFS-I，-3.70 dBTP |
| 画面抽检 | PASS（可辨识、非艺术终审） | 9张真实首/中/末帧检查；方形地形框明显，镜头硬切，局部高亮偏强，需精修 |
| 正式40秒/4K60/Manim同步/Blender | NOT_RUN | 当前12秒VTK预览，非正式母版 |
| 真机与发布 | NOT_RUN | 尚未物理手机实测，也未发布 |

实际网格：各37249顶点、73728三角面，三个窗口已逃逸样本31894/20559/31140，有限未逃逸5355/16690/6109。合计111747样本、221184三角面（不同窗口各自独立）。渲染期完整Alpha包围盒跨帧最小[59,402,326,610]、最大[72,415,368,652]，不是对压缩后每像素或真实平台的保证。渲染耗时19.82秒（实际程序报告，含编译/编码）。原始视频2,692,949字节，SHA256 5b3eb3cf49856dcc85489587c4567fdb5a0dacc0abc0ed22ba835ba0667d902e。
源码blob与本地实测一致：engine/fractal.py 1f1a8d9bde66893386c4b13de2f54a3ba78f3d9d；engine/fractal_preview.py b3829c203792cc73ec9e349919bb9a660d4b6e2c；formulas.tex ca217c9342188ca9a696cf854d5dbc38f5f7a115。
复现：python -m engine.fractal；OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 python -m engine.fractal_preview；ffmpeg -v error -xerror -i renders/EP011_relief/preview.mp4 -f null -。运行产物report.json、TeX/PDF/PNG/log、视频及关键帧均本地生成；视频不提交普通Git。
下一步：40秒连续缩放、复平面与3条轨迹、迭代精度收敛、正式渲染工具链和真机；不计入正式验收集数。
