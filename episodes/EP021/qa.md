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


## M2.33 续渲染3–5秒与前5秒连续音轨拼接

基线 main 87eacd5277464fa7977604a65ffaf5f3c6cf17cd。复用已验证的 lorenz_preview.py（Git blob b2236037b31bcec8dafebc4342c84d8c2b0162ff，本地与远端一致），不更改原有数学、镜头或色彩代码，避免重绘旧片段；本地辅助函数仍沿用M2.32摘录，非全仓克隆。原lorenz.py、latex.py、formulas.tex及join_preview.py本地blob分别为1241aef8a889531e1250a43d321196cba076cddc、9308bb7f05e198f45447bd9b345660e0e3d025ff、99d768421ec33c313eb361a0498c2e1877e884d3、bcbb59375ebffc3b26931f69abf30097c96da02f。复核上一轮0–3秒原件与凭据ZIP散列匹配，未重绘。

新3–5秒实际原生2160×3840/60fps、120帧，58.71秒，H264/AAC 48kHz双声道，BT.709标签齐全；1261007字节，SHA256 b46868c4df529c7b2f3e3e4e03b99623555aa789f3788e6799d7bec919e98708。7001时刻×2条RK4轨迹数学回归通过，四步长DOP853短程误差0.029066727701391754、0.0009573357668688412、4.948803922315022e-5、3.072963750940337e-6，轨迹NPZ散列与历史一致；三条真实pdfLaTeX standalone编译无Missing character/LaTeX Error。120帧透明几何轮廓断言通过，跨帧包围盒最小[487,1394,1376,2416]、最大[505,1418,1389,2429]；qa_story严格解码及限定亮像素横向越界0帧，-15.94 LUFS-I、-5.65 dBTP。实际360×640截图抽检：三行方程完整可见，双翼可辨，仍偏暗、留白多、图表与标记偏小，尚未进行艺术精修或物理真机验收。

复用join_preview位置参数模式实际拼接0–5秒两个相邻片段，旧180帧与新120帧全部解码YUV像素序列一致，逐帧PTS严格60fps，源音轨[0,240000)样本一次AAC编码，音轨start_pts=0、duration_ts=240000、time_base=1/48000。全长5秒300帧严格解码及限定亮像素横向越界0帧；-15.10 LUFS-I、-3.87 dBTP，输出3115475字节SHA256 9627d10b42eb17fce6314a0e275118a61dbe61706ae49cee1d0891e1abf6adbe，解码序列SHA256 98e50498bd59d473239262784102fcf85b1a21ac26193bca395bb906ba3177de。拼接不重复计为新增渲染，未用完整45秒归档门禁放行部分素材。凭据包39项ZIP完整性检查通过，12457957字节SHA256 cd49c45a4629f29cd28eb18951d618ed1215d21ce7feb7a53178f90bc334eec6，会话交付不进入普通Git。

复现：`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 LP_NUM_THREADS=2 python -m engine.lorenz_preview --width 2160 --fps 60 --start 3 --end 5 --out renders/EP021_M233/4k03-05`；复用 `python -m engine.join_preview --score /path/to/score.wav --out renders/EP021_M233/4k00-05 /path/to/4k00-03 /path/to/4k03-05`。累计原生4K记录300/2700帧，剩余2400帧。未执行本集正式Blender/Manim/Sculta、校准色彩、全仓测试、真机或90分质量门，状态PREVIEW_RENDERED，正式0/5、0/100。


## M2.34 续渲染5–9秒、真实色彩/接缝复验与连续9秒归档

基线 main 4af3e5f54f265e64ccecaf9c44aad585c0985087。沿用现有 lorenz_preview.py（blob b2236037b31bcec8dafebc4342c84d8c2b0162ff）及数学、公式、音轨、拼接源码，不重绘旧300帧。核对0–3、3–5秒原始视频、0–5秒拼接视频及两份历史凭据ZIP散列与清单一致。当前容器本地 VTK 9.6.2、NumPy 2.3.5、SciPy 1.17.0、FFmpeg 7.1.5、pdfTeX 1.40.26；Blender/Manim/Sculta CLI未安装或未检测到。渲染器、数学内核、latex.py、score.py、formulas.tex、join_preview.py、qa_story.py与主分支blob一致；VTK/timeline等仍为本地辅助摘录，非完整克隆。新增检查复用原qa_color.py（725522df4f089be28f87718a2b03884cfe4f0dd2）、qa_seams.py（606a28df4210da866259c838deeed4c8bf48b82a），完整color_pipeline.py（b5447ae9478c6119da993a363a9d5e4fce144d24）用于参考帧复验。

真实本地5–9秒原生2160×3840/60fps、240帧，118.38秒含计算编译渲染编码；H264/yuv420p、BT.709标签、AAC 48kHz双声道。输出2138148字节，SHA256 33b0ebe7cc2dd1c668c0f81e4b4d6be0c2386d66a21a94ecdc393c686dee265a。数学7001时刻×2条轨迹，四步长DOP853短程最大误差0.029066727701391754、0.0009573357668688412、4.948803922315022e-5、3.072963750940337e-6；轨迹NPZ SHA256 ed3ec7e1a6982ff1a0a136c32d133d7a57a43dcffead9f0b071e720bad833437与历史一致。三条真实standalone pdfLaTeX编译通过，无Missing character/LaTeX Error。240帧透明几何边界断言通过，跨帧最小[462,1418,1385,2412]、最大[487,1439,1389,2416]；qa_story严格解码及限定亮像素横向零越界，-14.87 LUFS-I、-3.63 dBTP。2张实际RGB参考帧（全局300、539）解码YCbCr比对最大MAE 0.174423225308642码值、P95 1码值，10色块自检通过，非校准显示或线性色彩终审。3张实际360×640压缩画面截图已生成，人工查看1.9秒截图：方程、水印完整，双翼可辨但轨迹偏暗、图表与标记偏小、留白大，未通过艺术终审。5秒边界RGB代理MAE 0.14396267361111112码值，邻近四步0.0701–0.1024；分段音轨边界PCM跳变0.002707049250602722，邻域P95 0.005913645029067993，分别256/512尾部填充；仅诊断，不保证无缝播放。

复用join_preview位置参数模式拼接全部三个原件0–9秒540帧，严格解码YUV像素序列逐帧一致，PTS严格60fps、连续原PCM一次AAC编码，源样本[0,432000)，音轨start_pts=0、duration_ts=432000、time_base=1/48000。严格解码、限定亮像素横向零越界；-14.98 LUFS-I、-3.70 dBTP。输出5252089字节，SHA256 ba2ddee66e17ca88fc55e46efb6bc9b484c881741da2dc564bd795e43e7c44b5；解码序列SHA256 0533a9427cb0f20a854be02f2c751dc233072b8a27d852440c9a92d50dedc056。原三组归档测试20/20通过（五个测试/实现源码blob已与main核对，非全仓测试），日志SHA256 b78ca9f694733160ee16f68c18960f3c74d05fec71b0389e9cd2e9c4dadb5b69。

凭据ZIP 55项完整性测试通过，17530531字节，SHA256 c7ef488c2195a7b84da332473e579d577aa778429beda4152c5c419589e6e855；此次包含三个原始视频及对应报告、9秒合并片段、当轮完整TeX及日志、NPZ、连续音轨、截图、实际运行源码和回归测试。会话交付，普通Git仅记录收据与源码，不存媒体原件。累计540/2700帧，剩2160帧；正式全长、Blender/Manim/Sculta生产链、物理真机、艺术90分及发布均未验收，仍PREVIEW_RENDERED、正式0/5、0/100。

复现：`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 LP_NUM_THREADS=2 python -m engine.lorenz_preview --width 2160 --fps 60 --start 5 --end 9 --out renders/EP021_M234/4k05-09`；按时间顺序用join_preview提供三个原始目录与完整score.wav。新增渲染240帧，拼接不重复计数。


## M2.35 续渲染9–15秒、双轨迹数学复验及连续15秒合并

基线 main c4a4c69fda0bd248e1b268228c9bab12014671b0。重读百集总纲、制作标准、单集模板及本集分镜，复用 lorenz_preview.py blob b2236037b31bcec8dafebc4342c84d8c2b0162ff、数学内核、TeX、音轨、媒体及拼接工具，本地核心源码blob均与远端一致；VTK/timeline辅助仍沿用以前的摘录，非完整克隆。核对上一轮三个原件、9秒拼接视频及55项凭据ZIP的SHA256均与清单一致，不重绘旧540帧。当前容器可用VTK 9.6.2、NumPy 2.3.5、SciPy 1.17.0、pdfLaTeX、FFmpeg；未检测到Blender/Manim/Sculta CLI，仍为后备渲染。

新9–15秒真实原生2160×3840/60fps、360帧，169.99秒（含计算、编译、渲染与编码），H264/yuv420p、BT.709标签、AAC 48kHz双声道。文件2518450字节，SHA256 b273b0d7709a4e3db92436ffc33dc02fe10cce5bcd56380d6d8249620838758a。7001时刻×2轨迹数学回归通过，原始轨迹NPZ散列 ed3ec7e1a6982ff1a0a136c32d133d7a57a43dcffead9f0b071e720bad833437 与历史一致，完整原创PCM音轨SHA256 5cb0526c4a78e9542399b48cdc9c75d64cee100461e6543bdec9b8e615556c89 与历史一致。三条真实standalone pdfLaTeX编译无Missing character/LaTeX Error。360帧透明几何边界断言通过，跨帧最小[458,1432,1389,2412]、最大[469,1443,1389,2412]；qa_story严格解码、限定亮像素横向越界0帧，-14.92 LUFS-I/-4.61 dBTP。三张真实RGB参考帧（全局540、582、899）解码YCbCr比对最大MAE 0.1594458912037037码值、P95 1，色块自检通过，非校准显示或线性色彩终审。四张360×640实际压缩视频截图已生成，人工查看2.9秒截图，参数公式、水印及双翼完整，轨迹偏暗、图表标记偏小、留白较多。9秒为分镜规定的标题及公式换镜，RGB代理边界MAE 2.076697048611111，邻近四步0.0246–0.0422；分段音轨边界PCM跳变0.006464879494160414，邻域P95 0.007470671366900205，分别512/768尾部填充；仅诊断，非物理手机无缝播放保证。

新增 tests/test_lorenz.py（blob 5e07e21290a20eeaafe8113d1a4c42b90fd67d5f，远端与本地一致），实际独立求解两组DOP853参考路径，验证生产步长两路径网格误差及图表log10距离的收敛。前8个模型时间单位，两路径最大误差4.948803922315022e-5、4.9488017070097144e-5；四步长log10距离最大误差0.0009731747167229798、2.4777424145305815e-5、1.0435051933654904e-6、5.9311040523368774e-8。新增2/2通过，日志SHA256 4d7231125bf8190a45b3aff8be77cecd557f835af0b39bac2c024ed6c53490da；原三组归档20/20通过，日志SHA256 98c17de434e2e2448036433525ccdfaab9eb1ae0f52b700a9c5cca9c0960efb4。合计22项，非全仓测试，不证明全程误差或李雅普诺夫指数。

复用join_preview位置参数模式实际拼接四个原件0–15秒900帧，解码YUV逐帧序列完全一致，PTS严格60fps，原PCM源样本[0,720000)一次AAC编码，音轨start_pts=0、duration_ts=720000、time_base=1/48000；严格完整解码、限定亮像素横向越界0帧，-14.92 LUFS-I/-3.70 dBTP。输出7768932字节，SHA256 d34b84f5a3bd13eca38398525f8d6f3eb23b1daf259cedd95f39ca41d9f05e05；解码序列SHA256 c0f79a81610bfd6a58846ca2179b2f8277092f87b8154f6aec597cdb370fbd92。

凭据ZIP62项完整性通过，23577721字节SHA256 3d79a03061648762e3cd7185eb6bc4487e8bea951bc87285f7a3bca013f27b9a，包括四个原件和报告、15秒合并片段、新片段真实TeX/PDF/日志、NPZ、完整原创音轨、截图、实际运行源码、回归日志。会话交付，普通Git保存源码和收据，未发布。累计900/2700帧（33.33%），剩1800帧；正式全长、Blender/Manim/Sculta生产链、校准色彩、物理真机、艺术90分质量门及发布仍未验收。PREVIEW_RENDERED，正式0/5、0/100。

复现：`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 LP_NUM_THREADS=2 python -m engine.lorenz_preview --width 2160 --fps 60 --start 9 --end 15 --out renders/EP021_M235/4k09-15`；按时间顺序用join_preview提供四个原始目录及完整score.wav；`python -m unittest discover -s tests -p test_lorenz.py -v`。仅新增360帧，拼接不重复计数。


## M2.36 核心混沌演化15–18秒、有限区间增长诊断及连续18秒合并

基线 main 93109d2360b5f1825a11aae2488c14677a9e4687。核验百集总纲、制作验收标准、单集模板版本与上一轮一致，复用 lorenz_preview.py blob b2236037b31bcec8dafebc4342c84d8c2b0162ff；数学、公式、音轨、质检及拼接核心源码本地Git blob与远端一致，VTK/timeline辅助仍为此前摘录，非完整仓库克隆。旧四段900帧原件、15秒合并视频及62项历史凭据ZIP的SHA256均与清单一致。首次本地渲染执行超时，临时文件丢弃，未计入新增帧；独立重试成功，未重绘旧900帧。当前容器实际可用VTK 9.6.2、NumPy 2.3.5、SciPy 1.17.0、pdfLaTeX、FFmpeg；未检测到Blender/bpy、Manim、Sculta CLI，仍为后备渲染。

15–18秒真实原生2160×3840/60fps、180帧，成功重试91.14秒（含计算、编译、渲染与编码）；H264/yuv420p、BT.709标签、AAC 48kHz双声道。文件2054890字节，SHA256 83690f9582d144fc494b91b005966aefaf0009148fc2e8c03f774c696170564f。7001时刻×2轨迹数学回归通过，NPZ SHA256 ed3ec7e1a6982ff1a0a136c32d133d7a57a43dcffead9f0b071e720bad833437，完整原创PCM音轨SHA256 5cb0526c4a78e9542399b48cdc9c75d64cee100461e6543bdec9b8e615556c89，均与历史一致。三条真实standalone pdfLaTeX编译无Missing character/LaTeX Error。180帧透明几何边界断言通过，跨帧最小[469,1408,1389,2412]、最大[491,1432,1389,2412]；qa_story严格解码、限定亮像素横向零越界，-15.84 LUFS-I/-3.64 dBTP。三张实际RGB参考帧（全局900、942、1079）解码YCbCr比对最大MAE 0.18837770061728396码值、P95 1，色块自检通过；非校准显示或线性色彩终审。三张360×640真实压缩画面截图生成，人工查看2.9秒截图，双行距离公式、水印及双翼完整，轨迹偏暗、图表标记偏小、留白较多。15秒计划标题与公式换镜RGB代理边界MAE 2.675902777777778，分段音轨边界PCM跳变0.002207256853580475，邻域P95 0.008674001414328813，分别768/384尾部填充；仅诊断，非手机无缝播放保证。

原三组归档测试20/20、双轨迹测试2/2通过，合计22项，非全仓测试。日志SHA256分别87a2d42801ce6a59163be1ccb91d41601d29c1ef5b7086ff0a9a2640178f48f0、5aed73dfc424a0d71753765c180d4133da4dee3673b802e61e3a8ad78363f279。生产步长两轨迹短程最大误差4.948803922315022e-5、4.9488017070097144e-5；log10距离最大偏差1.0435051933654904e-6，参考仅模型时间0–8。额外对模型时间10–28九个固定2单位区间计算端点平均对数增长率，六段净增长、三段净收缩，完整数值见math.md及growth-qa.json（SHA256 f29ae81db366157d5e0493772f22afd651c067f1675355babde4197abbb3eed8）。不是指数增长定律或李雅普诺夫指数，未将增长率写入画面。

复用join_preview位置参数模式实际拼接五个原件0–18秒1080帧，逐帧YUV解码像素序列完全一致，PTS严格60fps，原PCM源样本[0,864000)一次AAC编码，音轨start_pts=0、duration_ts=864000、time_base=1/48000；严格完整解码、限定亮像素横向零越界；-15.08 LUFS-I/-3.56 dBTP。输出9822315字节，SHA256 e8b6524870d2ddddeada57850b0fed10e88e7f773a7cfd63be1e8236c4fa96f1；解码序列SHA256 aa70c01cb8781f9761a71f6f3db09db601101e6e2e826905d74e655758381538。

凭据ZIP66项完整性通过，27689495字节，SHA256 9b0b2fdcb7561a47b74e98af2856a804fdc34d60ddcbcb5934efc7a5c98c7767；含五个原始视频及报告、18秒合并片段、真实TeX/PDF/日志、NPZ、完整PCM、截图、源码快照、回归日志、增长诊断及首次超时日志。会话交付，普通Git保存源码及收据。累计1080/2700帧（40%），剩1620帧；正式全长、Blender/Manim/Sculta、校准色彩、物理真机、艺术90分及发布未验收，仍PREVIEW_RENDERED，正式0/5、0/100。

复现：`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 LP_NUM_THREADS=2 python -m engine.lorenz_preview --width 2160 --fps 60 --start 15 --end 18 --out renders/EP021_M236/4k15-18`；按时间顺序给join_preview五个原始目录与完整score.wav。仅新增180帧，拼接不重复计数。


## M2.37 18–21秒原生渲染、共享时间轴与连续21秒拼接

基线 main 2ca64748938228852b3e8d7138d2c7a1b94019bb。核对总纲、制作标准、单集模板版本及核心数学、渲染、公式、音轨、色彩和拼接源码blob；复验旧五段1080帧原件、18秒合并视频及M2.36凭据ZIP散列一致。不重绘旧原件。容器VTK、NumPy、SciPy、pdfLaTeX、FFmpeg可用，未检测到Blender/bpy、Manim、Sculta CLI；辅助VTK/timeline及部分拼接辅助沿用以前本地摘录，非完整仓库克隆。

实际18–21秒原生2160×3840/60fps 180帧，146.2秒，H264/yuv420p、BT.709、AAC 48kHz双声道，2028432字节，SHA256 19f25f2b28ad19e25b8547c2b615730c9cd47a6292d81d9d6c0227a1dbe9b052；由锁定旧渲染器blob b2236037b31bcec8dafebc4342c84d8c2b0162ff生成。数学7001时刻×2轨迹，NPZ SHA256 ed3ec7e1a6982ff1a0a136c32d133d7a57a43dcffead9f0b071e720bad833437；完整PCM音轨SHA256 5cb0526c4a78e9542399b48cdc9c75d64cee100461e6543bdec9b8e615556c89，均与历史一致。3条真实standalone pdfLaTeX编译，无Missing character或LaTeX Error。几何边界跨帧最小[491,1379,1389,2412]、最大[520,1408,1389,2412]，180帧断言通过；严格解码、限定亮像素横向零越界，-15.09 LUFS-I/-4.14 dBTP。两张RGB参考帧（全局1080、1259）编码色彩比对最大YCbCr MAE 0.18046489197530866、P95 1码值；非校准显示或线性色彩终审。三张360×640实际解码截图生成，人工查看2.9秒截图，双行公式及水印完整，轨迹偏暗、图表偏小、留白较多；艺术终审未通过。18秒同镜头接缝RGB代理MAE 0.16220775462962964，音轨PCM边界跳变0.0013981214724481106、邻域P95 0.00528993085026741，非手机无缝播放保证。

新增共享 engine/lorenz_timeline.py（blob 15b2f558dfdd126f3f7f5374d236ebb1c13e9f80），提取六镜头分镜和全局frame_state，不依赖渲染或数值库；VTK入口接入（新版blob 4642989f171ee234058142bf77a39d913e1063d2），测试 tests/test_lorenz_timeline.py（blob 34290850849f8f5e89a6c94f1240beb507c37074）。30/60fps合计4050个采样状态逐项相等，4项新增测试通过；原20项归档和2项数学测试通过，共26项局部测试（五个测试模块，不是全仓测试）。归档、数学、时间轴+数学日志SHA256分别 f7e9a3bc9629d4c2af57ee768390ed1b395bfadf1b6d20e36d634cd6473e7898、bc2f3b9a7b2c56b5c41c549acb34b9b85e0e6b5f59a4525132d604e1c57d49fd、6259a7b159543d3b60bdda6fbb3c318a1051bc31ba490083bda593341fa430b6。旧/新版分别实际渲染18–18.1秒540×960/60fps六帧，解码像素序列完全相同SHA256 d7435b2b006435c204dd2f1f63dd929acc1de591c04c72bd37765b010d50d0ff；小样不计入生产新增帧，新版未执行4K生产片段，Blender/Manim尚未实际接入。

复用join_preview位置参数模式实际拼接六段0–21秒1260帧，逐帧解码YUV像素一致，PTS严格60fps，完整PCM源[0,1008000)样本一次AAC编码，start_pts=0、duration_ts=1008000、time_base=1/48000；严格解码、限定亮像素横向零越界，-14.98 LUFS-I/-3.56 dBTP。11848953字节，SHA256 5bf04aec7bdc628fd0229c2a35f6e88337d8144759bc53050c6bcf99a4ea1fbd，解码序列SHA256 fb1c8628acfced9ba32b81be3e13b7db8ad25225e9409709228deb85b952fa80。凭据ZIP77项完整性通过，30637308字节，SHA256 4b99a7eb8a5003bd6a7bb3bd5d34bd02819b4b134826ccbd3932d87bfc527c30，含六段原件及报告、21秒合并片段、TeX/PDF/日志、NPZ、PCM、截图、旧版源码和重构版源码、回归小样与日志。会话交付，普通Git保存源码和收据。累计1260/2700帧（46.67%），剩1440帧。正式Blender/Manim/Sculta、全长、线性色彩、物理真机、艺术90分及发布未验收，PREVIEW_RENDERED，正式0/5、0/100。

复现：旧渲染器锁定blob下运行 `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 LP_NUM_THREADS=2 python -m engine.lorenz_preview --width 2160 --fps 60 --start 18 --end 21 --out renders/EP021_M237/4k18-21`；新版使用相同命令但须记录新blob。按时间顺序使用join_preview拼接六个原件与完整score.wav；`python -m unittest discover -s tests -p test_lorenz_timeline.py -v`。仅新增180帧。


## M2.38 Blender Cycles 本地实测接入与21–24秒低分辨率原生有声段

基线 main 338e8feec027457986b3bb7f5c02d84a8b8f3065。复验 M2.37 ZIP SHA256 4b99a7eb8a5003bd6a7bb3bd5d34bd02819b4b134826ccbd3932d87bfc527c30 及六个原段和21秒拼接散列，未重绘旧4K。此次为会话Linux容器、非用户电脑。本地 Blender 4.3.2 可执行；EP001 既有非Sculta场景540×960静帧真实Cycles渲染成功（16 samples）。VTK 9.3.1 无此前9.6.2 EGL入口，xvfb-run 不存在，Xorg dummy socket 创建失败；未产生本轮VTK连续4K视频。本集Sculta CLI、Manim未安装，未声称二者已集成。

新增 engine/blender_lorenz.py：使用已验证NPZ和既有 lorenz_timeline.frame_state；真实Blender曲线路径、青圆/金方、Cycles/AgX、透明PNG、保守相机投影断言、逐帧数学采样点及PNG散列收据。engine/compose_lorenz_blender.py：重新求解和核对NPZ、校验收据/逐帧PNG、实际Alpha范围、共用公式图层、音轨与BT.709编码；只允许连续原生帧进入MP4。提取 engine/lorenz_graphics.py 供 VTK 和 Blender 共用，公式与文字/时间图层表达式不变；7个全局帧状态覆盖6个分镜，以同一实际透明PNG为几何输入，旧/新RGBA逐像素一致；未重新运行VTK三维画面A/B。新增验证NPZ命令，导出与历史NPZ byte-for-byte一致。将共享色彩LUT/亮像素bbox由cv2改为等价NumPy，实际补丁测试和本段媒体检查通过；其他历史视频未重渲染。

数学：7001时刻×2条轨迹与历史归档逐元素一致，dt=.005，0–8模型时间的DOP853参考误差4.948803922315022e-5，四步长误差与历史一致，初始距离1e-5，首距>1在模型时间21.56；21–24视频秒对应模型时间16–19，此段不是长期精确轨迹/李雅普诺夫指数证明。7个局部测试模块共实际32项通过（上一轮26，新增6）；仅本地摘录相关源码，非全仓安装/CI测试。实际保存源码SHA见manifest。

| 输出 | 结果 | 验收范围 |
|---|---|---|
| 21–24秒 Blender 540×960/60fps | 180个原生透明PNG，16 samples，100.554秒；实际H.264/AAC视频3.000秒，335750 bytes | 全180帧PNG hash、Alpha bbox并集 [127,318,349,582]（xmin,xmax,ymin,ymax）、数学采样、完整解码、严格PTS及音轨144000样本时间网格，亮像素横向越界0 |
| 原生2160×3840关键帧 | global f1260/1350/1439，32 samples，77.347秒，3个真实独立PNG与3张真实合成PNG | Alpha bbox并集 [510,1274,1360,2326]；并非连续4K视频，不计连续4K进度 |
| LaTeX | 两个输出各三条实际pdfLaTeX编译、无Missing character/LaTeX Error | 本机TeX Live2025格式数据库缺失，通过本地pdfTeX -ini -etex、现有宏包及Latin Modern字库、临时TEXMF/TEXFORMATS修复；没有静默替换。F03两行4K合成1307×332 |
| 音频/色彩 | -14.83 LUFS-I / -4.49 dBTP，实际BT.709标签；三张编码参考帧MAE最大0.406681、p95最大2 | 原创PCM与历史SHA256一致；非显示器标定或线性光学终审 |
| 移动端 | 真实解码360×640首中末截图 + 3张4K缩小截图 | 双行公式/水印完整、双翼辨识度较旧暗色VTK提高；轨迹1/2标记偏小、距离图字细、留白较多；非物理手机人工观看/90分评审 |

3秒MP4 SHA256 c13a6140f97c5cdb91b9819213cd446adc2e621ecfaa10da0cd60aacc7d781bb。因分辨率、后端/视效不同，绝不拼入旧原生4K连续视频。原连续4K仍1260/2700帧、21/45秒（46.67%），差1440帧；正式标杆0/5、百集0/100，状态PREVIEW_RENDERED。后续以本次实际Blender路径进行品质精修、测4K60预算，或在兼容EGL后端继续VTK工程段；主线需统一后端与Manim/Sculta合成、全长渲染、真实手机与正式验收。原始证据包包括180张540p PNG、3张4K PNG、合成结果、三条公式PDF/PNG/日志、实际math/QA/回归结果及源码快照；大文件不进Git。

复现（仓库根目录、正常配置的TeX/FFmpeg/字体与Blender 4.3.2）：
```sh
python -m engine.lorenz --out renders/EP021_M238/trajectory.npz
blender -b -t 5 --python-exit-code 1 -P engine/blender_lorenz.py -- --trajectory renders/EP021_M238/trajectory.npz --out renders/EP021_M238/blender-540 --width 540 --fps 60 --samples 16 --interval 21 24
blender -b -t 3 --python-exit-code 1 -P engine/blender_lorenz.py -- --trajectory renders/EP021_M238/trajectory.npz --out renders/EP021_M238/blender-4k --width 2160 --fps 60 --samples 32 --frames 1260 1350 1439
python -m engine.compose_lorenz_blender --geometry renders/EP021_M238/blender-540 --trajectory renders/EP021_M238/trajectory.npz --out renders/EP021_M238/composite-540 --video
python -m engine.compose_lorenz_blender --geometry renders/EP021_M238/blender-4k --trajectory renders/EP021_M238/trajectory.npz --out renders/EP021_M238/composite-4k
python -m engine.qa_story --path renders/EP021_M238/composite-540/preview.mp4 --width 540 --fps 60 --start 21 --end 24
```


## M2.39 原生 Blender 4K60 断点续渲染与同质片段约束

基线 main b4766fc1f505857451f08aaa063fc95583cbc805。未重新生成旧VTK 0–21秒，复验历史M2.37归档六段原件和21秒拼接散列、M2.38归档散列一致。优先复用已验证Lorenz NPZ、数学时间轴、公式及图层。本轮新实渲21–22视频秒（模型时间16–17）：Blender 4.3.2 Cycles CPU、AgX、32 samples、8 threads，2160×3840/60fps透明原生PNG 60张，非升频或插帧。

- 新增单写者原子检查点、严格job身份和输入/源码/逐帧原生RGBA8 PNG散列校验；同job实际先渲2帧停机，再复用2帧并新渲58帧，完整验证后才有最终report。孤立PNG保留供排查，不被静默接受；不保证并发写入或断电事务。
- 保守相机投影+16像素边界的原生不裁切render border，全60张实际Alpha范围距离边界至少46像素，bbox并集 [510,1274,1394,2326]（xyxy右下端点不含）；60张散列均不同。几何渲染总314.578秒，均5.243秒/帧。同一全画幅f1260旧32 samples vs 新32 samples实测Alpha逐像素一致、4个RGB像素有差异，最大1码值；新边界占全幅13.51%，26.367秒(3线程) vs 5.561秒(8线程)。线程数不同，不可将时间差归因于render border单因素，也非对所有镜头的像素等价证明。
- 合成端验证完整收据；新增同质片段join身份约束，拒绝混用异后端/异配置。新混接约束实际单元测试通过，本轮没有执行新的多片段Blender拼接，也没有将1秒Blender片段并入旧21秒VTK。
- QA色彩CLI支持全局参考帧编号偏移；第一次调用未指定偏移时找不到本地frame_0000，修正后3参考帧CLI结果与直接接口输出字节一致。实际BT.709编码标记及抽帧色差最大MAE 0.203489、p95最大1，非显示校准验收。
- 7001时刻×2轨迹重新求解一致，dt=.005，0–8模型时间DOP853参考误差4.948803922315022e-5，初距1e-5，首距>1在模型时间21.56；非长期精确轨迹或李雅普诺夫指数证明。三条公式本地pdfLaTeX真实编译，PDF/PNG/日志齐全，F03为两行1307×332。45项相关局部测试实际通过（新增13），非全仓CI。

| 验收项 | 实际结果 |
|---|---|
| 真实视频 | H.264 yuv420p 2160×3840/60fps、60帧、1.000秒，严格PTS、解码计数通过；AAC立体声48k、mux时间戳48000样本（不声称AAC解码无尾填充） |
| 声音与安全区 | -16.33 LUFS-I/-4.49 dBTP、亮像素横向越界0；1秒片段略低于母版-16至-14 LUFS-I要求，全长响度未验收 |
| 移动端 | 360×640实际解码首中末3截图人工抽看，双行公式、题名、水印完整，亮轨可辨；距离图标注细小、暗线偏暗及较多留白仍需精修；非物理手机或90分艺术验收 |
| 凭据 | 81项主ZIP和60张原生帧分3 ZIP，141项CRC校验通过；清单列文件名/大小/SHA256/区间，四包解压到同一根目录恢复。大文件会话交付，不进Git |

视频SHA256 a63af353a259e51020f3ee6d6ae8270b6707b6430cfc2f9d5621a5d56cbaba9f。旧VTK连续原生4K仍1260/2700帧（21/45秒）；独立Blender段60/2700帧（1秒），两个互不重叠的工程段合计1320/2700（48.89%），但不同后端、构图/材质不能当作连续同质母版。正式标杆0/5，百集0/100。Sculta/Manim、全长同质Blender/正式声音、真机和艺术终审未完成；下一轮优先统一高质量Blender镜头语言和手机图表可读性、真实续渲，不降低标准。复现脚本、源快照、数学NPZ、实际试验日志及收据见凭据包；详见manifest。
