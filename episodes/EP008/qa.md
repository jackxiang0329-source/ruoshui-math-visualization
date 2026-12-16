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

## M2.26 原生4K续渲染12–18秒与可复用接缝质检

基线 main e1bfc1b142f6cd229c8f9c101f14dc7eb29ba8f5。本地实际复核M2.25媒体、凭据ZIP及Sculta GLB SHA256均匹配清单，其他历史四段媒体未取得，未重绘。保持hopf_preview.py blob 5d2820b53b77e92d3bffae8a0fd1ca0ece302242及数学、公式、音频、资产、QA模块，复用M2.25实际运行的VTK辅助与timeline摘录及color_pipeline空白变体；未修改正式渲染器，实际运行源码留于凭据包。

实际两段原生2160×3840/60fps、H264/AAC 48kHz双声道：12–15秒180帧53.19秒/295504字节/SHA256 d5cb4ccc0fa586699412988f9eb9674ec38284b57b90ce3a147cd2a72e6f82bc；15–18秒180帧51.01秒/413572字节/SHA256 a7f9119eeb1e1d1dab1bea26d7a223220a47a8c0038a1360c508bf02f02f7e1d。每段真实编译5条公式并通过2304点数学采样、36组链接积分回归，细网格积分误差0.0001633145970643124、相位映射误差最大2.3869795029440866e-15。360帧实际透明几何轮廓、限定亮像素横向安全区与完整解码通过；响度分别-15.16/-15.84 LUFS-I、真峰值-4.44/-3.64 dBTP。BT.709标签齐全，3张实际RGB参考帧色彩核验最大YCbCr MAE 0.09134982638888889、P95 1码值，色卡自检通过。四张实际360×640解码截图目检，公式完整、品牌清晰，球面偏小、后侧节点遮挡、圆环较清晰但构图留白大、15秒硬切；未做电影级艺术终审。截图提取一次因FFmpeg时间参数 .7 格式无效，改为0.7后成功，无视频重绘、无新增OOM。

新增共享 engine/qa_seams.py（本地实测Git blob 606a28df4210da866259c838deeed4c8bf48b82a），FFmpeg解码相邻段边缘各3帧及浮点PCM，对分辨率、fps、像素格式、编解码、音频规格与采样网格作检查，输出接缝和邻域RGB差、PCM幅度变化；实际两组相邻段正例及不兼容视频规格、非法音频窗口两个负例通过。12秒接缝RGB MAE 0.028835358796296295码值、PCM跳变0.010375164449214935（邻域P95 0.006910222768783569，最大0.0277148075401783）；15秒原计划镜头硬切RGB MAE 6.065730613425926码值，PCM跳变0.0017844662070274353。各段解码144384采样/声道，目标144000，诊断按视频时长去除384个尾部采样。未宣称无缝拼接；建议全长使用连续源音轨一次编码，不直接拼接分段AAC，再验收同步与响度。该工具仅为边缘诊断，未检验全长PTS连续性或实际真机播放。

凭据ZIP SHA256 20e5aa343ef87c680e652a76969cbec94d1ea4c09c5c2f826150c1ac8856871a，3184377字节，ZIP完整性通过；含真实MP4、公式编译日志、参考帧、截图、实测报告及源码。本轮新360帧/6秒，累计记录1200帧/20秒（0–18、27–29秒），余1500帧/25秒（18–27、29–45秒）。历史原件仅复验M2.25段，不宣称所有历史文件已恢复；正式Blender/Manim、全长拼接、手机真机与90分艺术门未执行，正式仍0/5、0/100。

续渲染清单：`python -m engine.qa_segments episodes/EP008/manifest.json --groups native_4k_samples native_4k_production native_4k_m225 native_4k_m226 --chunk-seconds 3`。接缝检查：`python -m engine.qa_seams /path/to/left.mp4 /path/to/right.mp4`；先用清单校验源区间相邻，工具本身不推断全局时间轴。

## M2.27 续渲染18–21秒及连续音轨无视频重编码拼接

基线 main 0b099140ccba42495a8343ebbd722047d056b1ab。本地实测复核M2.25/M2.26凭据ZIP与9–18秒三段视频的SHA256以及真实Sculta GLB散列均与清单一致；其他四段历史媒体仍未取得，未重绘。原渲染器blob 5d2820b53b77e92d3bffae8a0fd1ca0ece302242、数学及公式模块保持不变；继续使用先前本地VTK/timeline辅助摘录与color_pipeline空白变体。18–21秒真实原生2160×3840/60fps、180帧、44.10秒渲染编码、426669字节、SHA256 5e7eb9dd646c41aece6ea9c8861b67be4ec63464d08981c201421f5208ec1d3f。实际5条pdfLaTeX公式编译、2304数学采样及36组链接积分验证通过；相位映射误差2.4424906541753444e-15。完整180帧解码、安全区检查零越界，-15.09 LUFS-I、-4.14 dBTP；BT.709参考帧最大MAE 0.09118344907407408、P95 1码值，色卡自检通过。18秒接缝RGB MAE 0.059344618055555555码值、PCM跳变0.0013981214724481106，独立分段AAC仍各有384尾部解码采样。两张360×640实际解码截图目检：公式完整、水印清晰，单环主体及留白仍偏教学预览，不作艺术终审。无新增OOM；本地VTK报告X server警告但离屏渲染成功。

新增 engine/join_preview.py，实测源码Git blob 4af2c693b4148d1fd94c360a5b8f4b8bff8d8212，复用现有join_alpha.py的digest/frame_hashes/sequence_digest和qa_story、color_pipeline，不重复写解码哈希逻辑；本地测试使用这三个辅助函数的摘录。验证源文件散列、相邻半开区间、规格、BT.709和逐帧精确PTS；剥离分段音轨后视频流直接复制拼接，使用原始45秒PCM配乐的全局采样区间一次AAC编码，避免拼接各段AAC尾部填充。重复输入、缺口、逆序三项负例实际拒绝。实际拼接9–21秒四段共720帧，全部解码YUV像素散列逐帧相等，输出每帧PTS精确对应60fps网格，音视频起点0、时长均12.000秒，48kHz双声道；原始PCM采样区间[432000,1008000)，-15.02 LUFS-I、-3.56 dBTP，限定亮像素横向零越界，输出1397758字节SHA256 992547b7b00ac961fbd84e1815abd47337750269c7f21ec7e059a25f10779d8e，解码序列SHA256 9b75e19ec3bf5c44a433a2824f3bda83a9abcf75bdec92a1e8c90c2c9d9d5bcd。不宣称无任何AAC编码边界填充、校准显示或物理手机无缝播放。现有四段720帧拼接不新增渲染计数。

本轮新180帧，累计记录1380帧/23秒（0–21、27–29秒），余1320帧/22秒（21–27、29–45秒）。凭据ZIP SHA256 bcf3bacba4bfe1e497d758f1f5ae163c1866900ca92df04e0a9a3a3d28ef8c51，2611748字节，ZIP完整性通过，含本轮实际视频、拼接预览、公式编译日志、截图、源码及实测报告（不含大WAV，复用原score.py生成）。正式全长Blender/Manim、45秒拼接、真机和90分艺术门未执行，正式仍0/5、0/100。

续渲染清单：`python -m engine.qa_segments episodes/EP008/manifest.json --groups native_4k_samples native_4k_production native_4k_m225 native_4k_m226 native_4k_m227 --chunk-seconds 3`。拼接：`python -m engine.join_preview --score /path/to/full-score.wav --out renders/join09-21 /path/to/4k09-12 /path/to/4k12-15 /path/to/4k15-18 /path/to/4k18-21`。实际路径需含各段report.json及preview.mp4。

## M2.28 补齐21–27秒并扩展18秒连续音轨拼接

基线 main f95e66f9de2431a10e309d99a388e3beed510f37。本轮复核M2.25/M2.26/M2.27三个凭据ZIP及Sculta GLB散列一致；9–21秒四个既有原件在拼接中复核SHA256和解码像素，其他四段历史视频（M2.22/M2.23）未检索到原件，不将其标为本轮复验。原hopf_preview.py blob 5d2820b53b77e92d3bffae8a0fd1ca0ece302242不变，继续复用此前本地辅助摘录。21–27秒真实原生2160×3840/60fps H264/AAC，360帧、115.84秒渲染编码、1304100字节、SHA256 b113b96a7fa87da30a2bdcf22be02c617bb8aedc194d3796f988e6ab24c56916。实际5条pdfLaTeX公式编译、2304数学采样及36组链接积分回归通过，相位映射最大误差2.4424906541753444e-15。完整360帧解码、透明几何轮廓和限定亮像素横向零越界，-15.30 LUFS-I、-4.35 dBTP；2张RGB参考帧BT.709编码色彩核验最大YCbCr MAE 0.11332224151234568、P95 1码值，色卡通过。21秒预设硬切RGB MAE 6.491592881944444码值、PCM跳变0.003989968448877335（邻域P95 0.004499235004186629），独立AAC解码存在384/768尾部采样。三张360×640实际截图目检公式、水印、两环和运动标记可辨，留白及材质仍需艺术精修。第一次0.7秒截图提取出现Invalid NAL/partial file报错，后续严格-xerror单线程重新提取成功，视频散列一致，全片严格解码通过，无重绘或新增OOM；X server警告未阻断离屏渲染。

复用并强化 engine/join_preview.py（本地实测与Git对象blob bc4657d07f903ba5741767724fa2646cc9498c18完全一致）：新增输出恰有一个AAC音轨及一个视频轨、48kHz双声道、音轨零起点与duration_ts精确等于源PCM采样区间的校验；在上一轮12秒视频实测正确576000采样通过，错误575999采样拒绝。实际拼接9–27秒五段1080帧，视频流复制、解码YUV像素逐帧一致、全帧PTS精确60fps，连续源PCM采样[432000,1296000)一次AAC编码，音轨start_pts=0、duration_ts=864000、time_base=1/48000，即18秒；全片严格解码与限定亮像素安全区扫描通过，-15.13 LUFS-I、-3.56 dBTP，2701647字节、SHA256 367d4600b2c8af23cb070d1cfbd146b522c60293ad098a2144f4cd2669b0ac39，解码序列SHA256 7b96029f071e3c6b407fc3670ce027186c7f56037d4967ed5aa2e30246c34225。此为实际18秒连续4K工程预览，非完整45秒母版；音轨容器时间戳准确不意味着AAC解码无尾部填充或真机无缝播放。

新增360帧/6秒，累计记录1740帧/29秒（0–29秒），余960帧/16秒（29–45秒）；拼接不重复计入渲染成果。凭据ZIP SHA256 f77ae0b328aec36a9ad5f222e463ba27f3eb572e33296bb8336ae14996596ed9，5440862字节，52项ZIP完整性通过；含本轮实际视频、18秒连续预览、TeX/QA日志、源码和截图（WAV不入ZIP，沿用score.py）。未完成完整Blender/Manim正式链路、45秒原件拼接、校准色彩、物理手机和90分艺术门，正式仍0/5、0/100。

续渲染清单：`python -m engine.qa_segments episodes/EP008/manifest.json --groups native_4k_samples native_4k_production native_4k_m225 native_4k_m226 native_4k_m227 native_4k_m228 --chunk-seconds 3`。拼接沿用join_preview模块，按源区间顺序提供含report.json与preview.mp4的五个目录及完整score.wav。

## M2.29A 原生4K续渲染29–34秒、归档恢复清单与回归测试

基线 main ba62c4f3f24fce7d87497fd90362f4af5a1e2311。本地重新核对M2.28凭据ZIP、9–27秒拼接媒体和真实Sculta GLB散列一致；复用既有hopf_preview.py blob 5d2820b53b77e92d3bffae8a0fd1ca0ece302242，保持本地VTK/timeline/join_alpha辅助摘录及color_pipeline空白变体，未修改正式渲染器。实际29–34秒原生2160×3840/60fps有声H264/AAC，300帧、104.17秒渲染及编码、1392075字节、SHA256 3311e124a29283f5039e38f4e252b56ced0faf2e364ab2ba160392149e18df52。2304数学采样与36组链接积分回归通过，细网格积分误差0.0001633145970643124、相位映射最大误差2.4980018054066022e-15。五条pdfLaTeX公式真实编译、日志无缺字；300帧透明轮廓、完整解码与限定亮像素安全区零越界；-15.22 LUFS-I、-2.78 dBTP。实际RGB参考帧BT.709比对最大YCbCr MAE 0.10605034722222222、P95 1码值，色卡自检通过。三张360×640实际解码截图目检，公式和水印完整、五条环可辨，部分环视觉投影遮挡、材质偏简单、留白较多，非艺术终审。无新增OOM；X server警告未阻断离屏渲染。

强化engine/qa_segments.py（blob f2b9aaf7c6af427b91b4e7af54e4e8c3d49f3b22）：新增archive_recovery_required、archive_unverified_recorded_frames，在未指定root时返回null而不是猜测原件状态，恢复清单不混入尚未渲染区间。新增tests/test_qa_segments.py（blob be9206a9b32813c99d1fa0b3bc6f4ebf537199ac），四项实际unittest通过，覆盖清单与归档区分、散列/大小/缺失异常、完整记录不等于完整归档、重叠与路径穿越拒绝。使用main真实旧九段收据及本轮新段做归档预检：累计记录2040帧/34秒（0–34），本地原件散列匹配1380帧/23秒，历史四段660帧/11秒（0–9、27–29）原件缺失，尚未渲染660帧/11秒（34–45）。GitHub Releases为空、文件库检索未找到旧视频，不代表其他存储一定不存在。归档报告SHA256 cb48a156f4d888f89f8cc378108fbf9e2e129520c2c07249dbb7c10936296f2c，测试日志SHA256 f2f8da2298aba7c87beed488f4e0934b806196bb1c7a90cf98bf79fddd60654d。未重新渲染旧段、未做缺失邻段接缝。

凭据ZIP SHA256 249840211408992251154fd9f457f028aef01cd89b453d3e7a97a13849854761，2661888字节、52项ZIP完整性通过，含真实MP4、真实Sculta GLB、公式编译日志、截图、实际源码、归档报告与回归测试。正式全长拼接、Blender/Manim正式链路、真机和90分艺术门未执行，仍0/5、0/100。

复现：`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 LP_NUM_THREADS=2 python -m engine.hopf_preview --width 2160 --fps 60 --glb /path/to/verified-sphere.glb --start 29 --end 34 --out renders/EP008_M229/4k29-34`。回归：`python -m unittest discover -s tests -v`。归档检查：`python -m engine.qa_segments episodes/EP008/manifest.json --groups native_4k_samples native_4k_production native_4k_m225 native_4k_m226 native_4k_m227 native_4k_m228 native_4k_m229a --root /path/to/archive`。缺失原件返回非零，仍输出恢复清单。

## M2.29B 拼接前强制完整性门禁与数学/公式复验

基线 main a175f73210bed229b0c5540b6315655d9f36c1cd。复用 engine/qa_segments.py，新增可选 `--require-complete`；必须同时给出 `--root`，且全部目标帧均有字节数和 SHA-256 匹配的原件时才返回 0。缺段或损坏/缺失原件返回 1；缺少 root 返回参数错误 2。默认阶段性审计语义不变。此门仅检查清单和原件散列，不代替解码、时序、接缝、色彩、音轨和正式质量门。

本地实际复验：原始 qa_segments.py、test_qa_segments.py、hopf.py、formulas.tex 的 Git blob 与基线一致；修改后 engine blob d614a8e025392f0896d71558d676a834c03b7145、tests blob 340dd4452064c97164055396e7d27a32a36bb6d1。仅该测试模块通过5项 unittest（含严格CLI的参数错误、部分覆盖、完整覆盖、坏散列等分支）；非全仓测试。NumPy 2.3.5 执行原版 `python -m engine.hopf`，2304点、36对，单位范数平方误差5.551115123125783e-16，映射误差9.43689570931383e-16，圆半径极差1.5543122344752192e-15，细网格链接误差0.0001633145970643124，非链接对照 -5.53258108042665e-19。pdfTeX 1.40.26 实际逐条编译 F01–F05（article + amsmath, amssymb，独立临时文档），5/5成功，日志未见 Missing character 或 LaTeX Error；不是正式合成图层编译。未访问物理手机，未重新取得历史媒体、未新渲染、未运行完整 Blender/Manim/Sculta；记录覆盖仍2040/2700帧，正式0/5、0/100。

已读取实际 manifest，历史记录完整覆盖 [0,34)，剩余 [34,45) 即660帧。待恢复旧原件和续渲染后，以包含所有实际分段组的严格命令替代阶段性命令用于全片拼接前置条件：

```sh
python -m engine.qa_segments episodes/EP008/manifest.json --groups native_4k_samples native_4k_production native_4k_m225 native_4k_m226 native_4k_m227 native_4k_m228 native_4k_m229a --root /path/to/archive --require-complete
```

当前命令预期失败（尚缺34–45秒及本会话未取得的原件）；后续须纳入新分段组并先通过此门，再做媒体拼接/严格解码及人工验收。不得用此门单独认定成片。

## M2.29C 原生4K续渲染34–45秒与尾段连续音轨

基线 main b72f6ab0cfb00511126b41a31588eb877909424e。恢复真实 [Sculta 资产](https://github.com/jackxiang0329-source/ruoshui-math-visualization/actions/runs/49567395155/artifacts/16895310043)，sphere.glb SHA256 ab27c5dc1c487249b2827723bb8d1b5e35657cdce0afb44f879beb327f42ef99，与历史一致；482顶点、960三角面，封闭且方向一致、正体积。当前容器 GitHub DNS 不可用，通过连接器读取源码及下载资产；本地无 Blender/Manim/Sculta CLI。复用现有 hopf_preview 的计算、镜头、管线、公式模板、字体、音频、BT.709转换与质检逻辑，做尾段本地移植（省去不可见演员、只构建当前镜头图层；非逐字相同的源码），未改仓库正式引擎。hopf.py 与 formulas.tex Git blob 分别29a0931e506105bbf1a4bd052abaa0372fff4d7d、ea70a5318e8a01723117317c6c34518545d65f55，与主分支一致。参数化本地脚本与审计脚本在凭据包，SHA256 见 manifest；34–35秒首次脚本随后参数化，非声称首次文件字节完全一致。

四段真实原生2160×3840、60fps、H264/yuv420p、AAC 48kHz双声道，非放大/插帧。逐段实际运行结果：

| 区间 | 帧数 | 渲染及编码秒 | 字节 | LUFS-I | dBTP |
|---|---:|---:|---:|---:|---:|
| 34–35 | 60 | 17.29 | 365505 | -15.27 | -5.97 |
| 35–38 | 180 | 40.38 | 1196039 | -15.25 | -3.5 |
| 38–42 | 240 | 53.66 | 1769910 | -15.19 | -3.51 |
| 42–45 | 180 | 39.93 | 1395689 | -14.92 | -3.23 |

实际数学复验2304采样、36对Gauss积分，最大细网格误差0.0001633145970643124；逐帧标记映射误差最大4.385380947269368e-15。四段各5条真实pdfLaTeX standalone编译无缺字、输出透明公式；全部660帧透明几何及解码亮像素带横向零越界，严格解码通过。12张实际参考帧编码YCbCr对照最大MAE 0.182235725308642、P95 1码值；不等于校准显示器或线性色彩管理。12张360×640实际解码截图，人工查看4张：公式、字幕、品牌完整，仍有圆环遮挡和较多留白，艺术终审/物理手机未通过或未执行。无新OOM。

尾段四段首次直接concat视频流时，PTS发现固定323/15360秒偏移；改为先纯视频轨remux、显式1/3/4/3秒时长concat，再从统一原创PCM音轨34秒处截取11秒一次AAC编码。最终严格解码通过，660个H264 VCL NAL散列顺序一致（4个容器包散列不同，不冒称所有包字节一致），660帧PTS严格i/60，音频时长11.0秒；未视频重编码。输出 EP008_M229C/EP008_34-45_4k60.mp4，4727990字节，SHA256 0583ba22836b5f9403865ec38598cbd2ec133b04fb2569b1d1c7e642617f27ba。凭据ZIP 25686580字节，SHA256 b993649532ccc8b09093f8a7508d401b682c209123e9969de483fd7400fc6a5c，zip完整性测试通过，含分段视频、合并11秒、参考帧、截图、TeX和日志、计算源码及本地移植。媒体存储于本会话交付，不进入普通Git。

所有清单分段时间轴0–45秒2700帧连续覆盖（无间隙/重叠），不等于已取得全部媒体。当前会话新660帧原件验证，旧2040帧未取得；上一阶段曾验证1380帧，另660帧原件历史待恢复。下一步汇集全长所有原件后用 qa_segments --require-complete 严格验证（新增组 native_4k_m229c），再拼接45秒、检查音频接缝和真实手机。正式全长Blender/Manim、电影级质量门与正式母版未验收，正式0/5、0/100，状态保持PREVIEW_RENDERED。
