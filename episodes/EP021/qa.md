# EP021 首轮实际全长工程预览 · 2026-12-15

基线 main 46bdcc41bb66bd83e39fd66d71b8b90da59871a7。会话 Linux 容器本地执行，非用户电脑。NumPy 2.3.5、SciPy 1.17.0、VTK 9.6.2、pdfLaTeX、FFmpeg；X显示警告后实际离屏渲染成功。

| 项目 | 结果 | 证据 |
|---|---|---|
| 数学定义、平衡点、对称性 | PASS（本轮审阅/数值断言） | math.md、engine/lorenz.py |
| RK4短程收敛 | PASS | 四步长与DOP853独立对照，8个模型时间单位，h=.005误差4.9488039223e-5 |
| 有限状态及距离 | PASS | 7001时刻×2轨迹，首距1e-5，首次距离>1在21.56 |
| LaTeX | PASS | 三条公式真实pdfLaTeX编译，无Missing character |
| 几何与图层 | PASS（渲染期范围） | 1350帧实际非零Alpha几何轮廓边界检查；6组文字公式图层bbox断言 |
| 完整媒体 | PASS | 45.000秒、540×960/30fps、1350帧，H264/yuv420p，AAC 48kHz双声道；ffmpeg -xerror完整解码 |
| 音频 | PASS（工程目标） | -15.05 LUFS-I，-2.66 dBTP |
| 画面抽检 | PASS（可辨识，非艺术终审） | 7张关键帧；双翼可见，留白较多，图表无数值刻度、标注偏小、色彩区分需增加形状标记 |
| Sculta管材/Blender/Manim同轴 | NOT_RUN | 当前本地VTK管线和直接TeX；本集未使用Sculta或Blender/Manim |
| 正式母版、真机、评分、发布 | NOT_RUN | 工程预览，不计正式完成 |

实际几何包围盒 [xmin,xmax,ymin,ymax] 跨帧最小[114,322,344,602]、最大[152,360,347,606]；范围断言全部通过，几何未出指定安全区。图表为实际距离序列及时间指针；未作完整最终压缩画面逐图层审计。实际运行47.49秒（含求解、编译与编码），输出4,344,060字节，SHA256 ad9ce29cbcb25327acc4177c23f5018a66d3d8502d6460f141c3dff429605d31；trajectory.npz SHA256 ed3ec7e1a6982ff1a0a136c32d133d7a57a43dcffead9f0b071e720bad833437。
源码Git blob回读与本地测试一致：engine/lorenz.py 1241aef8a889531e1250a43d321196cba076cddc；engine/lorenz_preview.py d5633fb031399cdc5f5093844d6c03de5b397dd0；formulas.tex 99d768421ec33c313eb361a0498c2e1877e884d3。
复现：已有 requirements/vtk.txt 环境，增加 SciPy 1.17.0（requirements/lorenz.txt，未验证从零安装）；python -m engine.lorenz；OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 python -m engine.lorenz_preview；ffmpeg -v error -xerror -i renders/EP021_lorenz/preview.mp4 -f null -。原始公式日志、图层、轨迹、report.json及视频本地生成；Git保存源码与记录。下一步：更丰富运镜、图表定量标尺、逐项着色、局部指数增长分析、正式4K60、真机。正式标杆仍0/5。
