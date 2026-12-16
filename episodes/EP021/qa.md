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


## M2.32 原生4K60开场分段实测

基线 main 883f94682534f4a308c0479fccb27ebbdc306dcf。复用原数学内核、TeX编译和原创音轨，engine/lorenz_preview.py 更新至 blob b2236037b31bcec8dafebc4342c84d8c2b0162ff（远程与本地实测完全一致）。新增原生分辨率、30/60fps及半开时间区间入口，距离公式双行重排、青圆/金方辨识、对数距离刻度与共享BT.709转换。原lorenz.py、latex.py、score.py、formulas.tex的Git blob实际与main一致；本地仅摘录vtk_preview、timeline、color_pipeline所需辅助，未完整克隆仓库。未安装或执行本集Sculta、Blender、Manim，不降低正式母版标准。

数学复验7001个时刻×2轨迹，RK4四步长对DOP853短程误差0.029066727701391754、0.0009573357668688412、4.948803922315022e-5、3.072963750940337e-6；首次距离>1时刻21.56，数值轨迹NPZ SHA256 ed3ec7e1a6982ff1a0a136c32d133d7a57a43dcffead9f0b071e720bad833437，与首轮历史记录一致。3条真实standalone pdfLaTeX编译，无Missing character或LaTeX Error；F03两行布局合成尺寸1307×332（4K整体公式图层，不等于单字高度）。540p30预检30帧（初版单行布局，不计入4K成果）通过；三个非法参数负例拒绝。

本地0–3秒实际原生2160×3840、60fps、180帧，105.26秒含计算、编译、渲染和编码；H264/yuv420p、BT.709标签齐全、AAC 48kHz双声道，音视频各3.000秒。180帧非零Alpha几何安全区断言通过，包围盒跨帧最小[505,1363,1389,2412]、最大[538,1394,1389,2412]；qa_story严格完整解码，限定亮像素带横向越界0帧，-14.89 LUFS-I、-3.87 dBTP，视频PTS逐帧严格i/60（time_base 1/15360）。输出1855654字节SHA256 7681c15b85fb93a48109efad3abcac1a683e1d33837fd43b2cab56f31db97425。3张真实解码360×640截图人工检查：双行公式完整，水印可辨，轨迹仍偏暗、构图留白较大、距离图及形状标记偏小；物理真机未执行，不作电影级艺术终审。未做校准显示器或全长色彩终审。

凭据包EP021_M232_evidence.zip（37项，ZIP完整性通过），10019497字节SHA256 7af3dbced3a3b68e760bab590f8fce51a6dc8676cfc0d189d1dbb3ed442a5b93，包含实际MP4、原始3条TeX/PDF/日志、NPZ、连续PCM音轨、真实关键帧、媒体QA及本地源码快照；会话交付，不进普通Git。新增4K记录180/2700帧（剩余2520），非全长正式成片，状态保持PREVIEW_RENDERED。

复现：`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 LP_NUM_THREADS=2 python -m engine.lorenz_preview --width 2160 --fps 60 --start 0 --end 3 --out renders/EP021_M232/4k00-03`；`python -m engine.qa_story --path renders/EP021_M232/4k00-03/preview.mp4 --width 2160 --fps 60 --start 0 --end 3`。未执行全仓测试，正式标杆仍0/5、百集0/100。
