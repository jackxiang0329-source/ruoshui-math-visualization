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


## M2.21 原生1080p60全长预览及实际色彩复验

基线 main 7c916ddc0aebdcfd361d6c8f7af3d903413fcd91。复用数学内核、公共VTK场景、真实Sculta节点GLB与pdfLaTeX，新增可选原生尺寸/帧率、连续相位标记、严格帧数及音轨时长检查、pending文件原子替换、公共BT.709输出。实际源码hopf_preview.py blob 783cc4f3ddd89c7d9adfbded4e57b086a970e46b，与本地运行代码匹配。实际45秒1080×1920/60fps，2700帧原生渲染，耗时182.03秒（含数学计算、公式编译、渲染与编码）；5,656,935字节，SHA256 276f277226cd5fc8bc865fdb958cf4ef6a1c633a22dae8089859478c3958cb62。真实Sculta网格沿用此前已验证的资产，SHA256 ab27c5dc1c487249b2827723bb8d1b5e35657cdce0afb44f879beb327f42ef99，482顶点、960三角面，半径0.055。并非本集重新运行Sculta导出或Blender/Manim全长视频。9×256采样与36对Gauss积分复验通过，2700个动画时刻的公共相位映射误差最大4.385380947269368e-15。独立计算同步标记中心最小距离0.16016382174630633；以立体投影速度上界和最近采样相位距离得到连续中心线间距保守估计0.10112002574042112，大于两管半径和0.076（binary64估计，非区间算术）。5条公式实际编译无缺字，32组文字边界，2700帧透明轮廓安全区通过。独立qa_story全片解码2700帧、限定亮像素带横向零越界，-15.05 LUFS-I、-2.66 dBTP。BT.709矩阵、原色、传递与有限范围标记齐备，10块色卡转换最大误差1个代码值，9张实际编码参考帧YCbCr最大分量MAE 0.26123263888888887、P95=2。仅显示参考RGB输出转换及采样检验，不声称上游线性光工作空间或校准屏幕实测。最终MP4九个时间点实际解码360×640画面抽查，公式完整，仍有留白、球面背侧遮挡及硬切，物理手机、正式4K60与90分艺术终审均未执行。无新增OOM。渲染、公式、源码、数学、色彩及媒体验收包SHA256 ed1f1291cc30a3082ec9b51de62800c5e30dfc5bf2280863ffead888bff5fef5，3,326,201字节；实际散列见manifest。保留旧540p预览记录，正式不计数。

复现：`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 LP_NUM_THREADS=2 python -m engine.hopf_preview --width 1080 --fps 60 --glb /path/to/verified-sphere.glb --out renders/EP008_hd`；`python -m engine.qa_story --path renders/EP008_hd/preview.mp4 --width 1080 --fps 60`；`python -m engine.qa_color renders/EP008_hd/preview.mp4 renders/EP008_hd --frames 42 222 582 942 1302 1662 2082 2562 2699`。
