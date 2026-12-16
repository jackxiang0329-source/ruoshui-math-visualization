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


## M2.22 原生4K区间实测与移动端公式精修

基线 main 9c429b8ce6b2886e17a461807ffcef1e2834161d；既有45秒1080p60视频SHA256 276f277226cd5fc8bc865fdb958cf4ef6a1c633a22dae8089859478c3958cb62 本轮实际核对通过，不重绘。复用Hopf数学、真实Sculta节点GLB、VTK及共享色彩/媒体检查，扩展现有hopf_preview.py为原生2160宽及全局时间轴半开区间；音轨按原时间截取，单线程4K编码、广播网格减少内存。新增F01按唯一TeX真源冒号切成两行gathered，数学集合定义不变，真实pdfLaTeX编译五条公式；F01原1080p整式736×50，当前原生4K1164×364（1080p等效582×182，非逐字字形高度），两次编译同一显示PNG SHA256 064fa682286fcfbcdb9de8c505e57dd491057b039f9ff3120a01fdb84b90f1b2。初次3–4秒使用blob 6dad27160f557d0e6b331e1bfe228ddad2dc988f，第二段27–29秒改为从唯一公式真源直接派生同样显示TeX，blob 5d2820b53b77e92d3bffae8a0fd1ca0ece302242，实际通过。两段各60、120帧，原生2160×3840/60fps、H264/AAC 48kHz双声道，真实Sculta资产SHA256 ab27c5dc1c487249b2827723bb8d1b5e35657cdce0afb44f879beb327f42ef99；实际渲染时间19.37、30.92秒（含编译编码），新OOM 0。每次实际2304数学采样与36对链接积分检验通过，运动相位映射误差最大2.443e-15；五纤维同屏实际渲染120帧。透明几何轮廓及最终限定亮像素横向零越界，全180帧严格解码通过；片段响度分别-15.26、-15.08 LUFS-I，真峰值-5.65、-2.94 dBTP。两份MP4分别135185、706223字节，SHA256 916bafb599d96453c811b096a7d3f3143983618a7396907f1544275599c904e6、cbdd77ce62f966f46b887d19b9720c2dff0037bb5879efd71bf5b366778b1ba7。实际BT709限幅、矩阵、传递及原色标签通过；两张真实参考帧比较解码YCbCr，最大MAE 0.1408613、P95 1码值，色块测试通过；非校准显示或线性工作空间终审。两张最终MP4解码360×640截图实际目检，两行公式可辨，纤维清晰，但仍偏教学式构图，球体偏小、留白多、水印字号小，非电影级终审。凭据包924525字节SHA256 37ee57863994728f6a673d736e056a44dd3654908703f5b97cd80b07c0310491，ZIP完整性通过。实际4K覆盖3秒、180帧，两个非连续区间，非完整有声4K母版；既有45秒高清版保留。Blender/Manim本集正式链路、真机、许可与90分艺术门未完成。


## M2.23 原生4K开场及定义镜头补齐

基线 main 0e44fbc7f808149060042afa6db17e768627b890，沿用 hopf_preview.py blob 5d2820b53b77e92d3bffae8a0fd1ca0ece302242、真实Sculta GLB SHA256 ab27c5dc1c487249b2827723bb8d1b5e35657cdce0afb44f879beb327f42ef99。两份既有4K媒体实测SHA256匹配，不重复渲染。新增0–3秒180帧（九条纤维开场）、4–9秒300帧（S²目标球面示意及S³定义），实际原生2160×3840/60fps、H264/AAC双声道；每段五条公式重新真实编译、2304数学样本及36对积分测试通过，运动标记映射误差最大1.222e-15。渲染/编译/编码耗时49.22、67.24秒；全部480帧完整解码及几何安全区检查通过，无新增OOM。文件分别1,443,878、488,934字节，SHA256 26ab7ce416c3863411edc7a81dca00236559b4ee5d91dad478fc154a6701e180、3c1384155a17974d4e6719d204ced8f0f8204c658267a8aa8902a346d934d59a；片段响度-14.89、-14.99 LUFS-I，真峰值-3.87、-3.77 dBTP。3张实际RGB参考帧BT709编码色彩核验最大YCbCr MAE 0.1839333、P95 1码值，非校准显示/线性渲染终审。4秒接缝实际解码6帧，360×640 RGB平均绝对差在接缝0.0318403码值，邻近四个步进0.0005483–0.0080281；绝对差小但高于邻域，不能判定完全无缝，未做音轨接缝检验。2张手机尺寸实际截图抽检公式可辨，九环仍有局部遮挡、球面偏小及留白，物理手机未执行。独立解析圆心半径复核2304点，最大平面残差6.6941e-16、半径误差8.8818e-16；36对连续中心线距离解析下界的浮点估计最小0.1601638217463063，证明见math.md，非认证区间运算。凭据包2,964,420字节SHA256 02474280b5dfd5d083b1e00d3bfd580897d939e41055eaac36400ef69a018b6c，ZIP完整性通过。累计4K区间0–9、27–29秒，660帧/11秒；剩余9–27、29–45秒2040帧。未做全长拼接、完整Blender/Manim、真机、艺术90分或发布验收。原渲染器未改动以保持既有镜头兼容，正式0/5、0/100。

## M2.25 恢复真实 Sculta 资产并续渲染9–12秒

基线 main 90ad499a378aa261da29fc9736222ae85c9fa273。从 GitHub Actions artifact [16992845226](https://github.com/jackxiang0329-source/ruoshui-math-visualization/actions/artifacts/16992845226) 实际下载并提取 `sculta_smoke/sphere.glb`，Sculta 0.4.7 导出，18156字节，SHA256 ab27c5dc1c487249b2827723bb8d1b5e35657cdce0afb44f879beb327f42ef99，与历史EP008原件散列一致。实测482顶点、960三角形、闭合正体积网格。既有四段视频原件本轮未取得，不将其标为本轮散列复验；历史Manim公式及Blender工程产物已下载，当前本地无Blender/Manim可执行程序，非其本轮渲染。

沿用 hopf_preview.py blob 5d2820b53b77e92d3bffae8a0fd1ca0ece302242、原公式及数学/音频/资产模块（本地文件Git散列一致）；本地为只读移植，VTK辅助函数、时间轴为源文件所用部分摘录，color_pipeline空白不同，源码凭据包保留本地副本；未修改正式渲染器。实际9–12秒180帧原生2160×3840/60fps H264/AAC 48kHz双声道，51.86秒含编译和编码，268185字节，SHA256 54565385ccafc6993aa329344339335863c5deb5bf9e2086a5e42f466212be34。2304采样、36对链接积分回归通过，细网格最大误差0.0001633145970643124，相位映射误差1.3322676295501878e-15。5条真实pdfLaTeX编译无缺字，32组文字边界及180帧透明几何轮廓通过。独立qa_story全部180帧严格解码、限定亮像素横向零越界，-14.52 LUFS-I、-4.73 dBTP。qa_color两张实际参考帧最大YCbCr MAE 0.08083815586419753、P95 1码值，10块色卡自检通过，BT.709标签齐备。实际360×640解码截图两张，公式完整、品牌清晰，但球体背侧节点遮挡、留白偏多、镜头变化较弱，非电影级终审。无新增OOM。凭据ZIP e32f56e62f37824664ea57c88b4bb8fefecce761e194bc03dd15a5c4bf48e59d，1809034字节，完整性检查通过，包含MP4、真实公式/日志、截图、源码与QA，交付于本地会话，不进入普通Git。

累计历史记录840帧/14秒（0–12、27–29秒），剩1860帧/31秒（12–27、29–45秒）。本轮仅新180帧，不重新核验历史660帧、不做全长拼接、音频接缝、完整Blender/Manim、物理手机或90分正式质量门。正式仍0/5、0/100。

复现：`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 LP_NUM_THREADS=2 python -m engine.hopf_preview --width 2160 --fps 60 --glb /path/to/verified-sphere.glb --start 9 --end 12 --out renders/EP008_M225/4k09-12`。续渲染清单：`python -m engine.qa_segments episodes/EP008/manifest.json --groups native_4k_samples native_4k_production native_4k_m225 --chunk-seconds 3`。归档路径以manifest为准。
