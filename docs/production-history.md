# 工程研发与渲染历史

以下保留各里程碑当时的实际验证记录；历史结果不代表正式成片验收。命令均从仓库根目录执行。

## 原首页阶段摘要（历史）

M1.4：EP001 已实际完成原生720×1280/30fps、45秒本地三维工程预览，真实Sculta 0.4.7导出网格用于16个顶点，VTK负责本地三维渲染，四条公式由TeX实际编译，原创合成音轨通过预览检查。Manim 0.19.0 独立公式动画已在云端渲染通过；M1.5 已实际将四条 Manim SVG 公式与本地三维素材合成。Sculta→Blender 导入及尺度检查已通过，Cycles 静帧第三轮实测渲染成功，但左侧裁切，构图未通过，镜头修复待复验。详见 [实际质检](../episodes/EP001/qa.md) 与 [本地复现](../docs/toolchain.md#m14-本地渲染与真实资产复用)。正式4K60母版、完整工具链合成、真机验收及平台发布未完成。先完成工具链，再制作 EP001、EP011、EP021、EP008、EP050 五集标杆。后续每批5集，严格验收。

## M1 预览复现（Linux）

需要 Python 3.13、TeX Live (standalone、amsmath、amssymb、lmodern)、Poppler (pdftoppm)、FFmpeg、Noto Sans CJK 字体（预览脚本目前使用 Debian 路径）。先在虚拟环境安装 requirements/preview.txt；从仓库根目录运行：

```sh
python -m pip install -r requirements/preview.txt
python -m engine.geometry
python -m engine.preview
```

预览输出在 renders/EP001_preview/，不进入普通Git。依赖文件列出实际环境版本，未另行验证全新安装。当前预览为CPU OpenCV合成，不能等同于Sculta/Blender/Manim正式渲染。

## M1.2 三维引擎验证

已实测VTK离屏三维管线、PBR材质与真实TeX合成4秒测试片，修复相机安全区越界，新增共享场景采样和120帧亮像素审计。详见 [工具链入口与状态](../docs/toolchain.md) 及 [EP001质检](../episodes/EP001/qa.md)。新增 Sculta→GLB→Blender 严检入口、Blender候选动态场景与Manim公式场景，均尚未实际执行。正式样片0/5，正式百集0/100；EP001保留 PREVIEW_RENDERED 状态。

## M1.3 完整分镜预览

EP001 已生成45秒三维分镜工程预览（540×960、30fps、真实TeX及原创合成音轨）；1350帧媒体审计、限定亮像素横向安全区和响度检查通过。复现：`python -m engine.story_preview`、`python -m engine.qa_story`；详见 [分镜](../episodes/EP001/storyboard.md)、[质检](../episodes/EP001/qa.md)、[清单](../episodes/EP001/manifest.json)。正式样片仍0/5、百集0/100。新增 [工具链云端工作流](../.github/workflows/toolchain-smoke.yml)，Sculta npm 0.4.7、Manim 0.19.0 为候选固定版本，Blender 由Ubuntu 24.04安装并记录实际版本；云端未取得执行结果，不得视为通过。

## M1.4 真实Sculta资产与本地720p预览

使用云端实际严格导出的球体GLB资产，在本会话本地容器中完成720p/30fps、45秒完整VTK三维预览，1350帧解码、限定几何带横向越界0帧、响度-15.05 LUFS-I、真峰值-2.66 dBTP；11张关键帧已抽检。实际渲染器不是Blender，Manim独立动画尚未合成，正式样片0/5。复现命令及资产来源见 [工具链](../docs/toolchain.md#m14-本地渲染与真实资产复用)，状态和哈希见 [manifest](../episodes/EP001/manifest.json)。

## M1.5 本地视觉与公式合成

已实际完成45秒720×1280/30fps后期合成：复用M1.4真实Sculta/VTK三维素材，使用Manim实际导出的四条SVG公式、淡入淡出、深空背景及柔光。1350帧媒体检查通过，限定亮像素几何带横向越界0，音频符合项目响度目标。仍为工程预览，非新三维渲染、非4K母版，正式标杆0/5。参见 [工具链复现](../docs/toolchain.md#m15-真实公式资产合成复现)、[质检](../episodes/EP001/qa.md) 与 [产物清单](../episodes/EP001/manifest.json)。

## M1.6 本地独立透明几何通道

实际重新渲染 EP001 原时轴3–17秒的14秒测试段（540×960/30fps、420帧），直接导出 FFV1/BGRA 无损透明几何视频，不再从压缩成片抠背景；自适应镜头改善逐维构造可读性，四条公式重新真实编译。全420帧解码后完整Alpha轮廓均在指定安全区。局部无声工程段，不覆盖M1.5完整45秒预览；正式成片0/5、0/100。见 [工具链](../docs/toolchain.md#m16-原生透明几何通道本地实测)、[质检](../episodes/EP001/qa.md)、[清单](../episodes/EP001/manifest.json)。

## M1.7 完整45秒透明几何与同步有声合成

已在本地重新渲染EP001全长45秒无损FFV1/BGRA透明几何通道，540×960/30fps/1350帧，877次不同场景渲染；全1350帧透明轮廓安全区检查通过。新增直接RGBA合成、真实Manim SVG公式与原创音轨同步，完整有声MP4通过解码和响度检查。540p为全链路工程验证规格，保留此前720p预览，非正式4K60成片。复现见 [工具链](../docs/toolchain.md#m17-全长透明通道与有声合成本地实测)、[质检](../episodes/EP001/qa.md) 和 [产物清单](../episodes/EP001/manifest.json)。正式标杆0/5，正式百集0/100，物理手机与艺术质量门尚未验收。

## M2 标杆第二集首轮预览（EP011）

新增可复用有限逃逸时间计算内核，实际本地渲染 EP011 12秒540×960/30fps有声三维浮雕工程预览。3组193×193采样窗口，各73,728三角面；数学回归、3条真实TeX、360帧渲染期完整几何Alpha边界及解码通过。见 [单集说明](../episodes/EP011/brief.md)、[数学推导](../episodes/EP011/math.md)、[质检](../episodes/EP011/qa.md)、[清单](../episodes/EP011/manifest.json)。EP001保留全长工程预览；EP011为局部预览，正式标杆0/5，百集0/100。当前Blender正式渲染未验收，下一步按总纲完成连续缩放及正式40秒分镜。

## M2.2 EP011 全长工程预览及正式工具链突破

EP011 已生成40秒540×960/30fps有声预览，复用9秒三维浮雕、新制13秒参数轨迹与18秒逐帧连续缩放，540个缩放帧、406.25倍、73,128,960参数样本。5,043网格点对照及192高精度轨道抽检通过；已修复中段近黑问题，1200帧完整解码、响度检查通过。见 [EP011质检](../episodes/EP011/qa.md) 与 [清单](../episodes/EP011/manifest.json)。[正式工具链第三轮](https://github.com/jackxiang0329-source/ruoshui-math-visualization/actions/runs/49572399900) 两任务均成功，Blender静帧实际生成但裁切，已提交相机修复待实测。当前EP001、EP011均全长工程预览，正式标杆0/5、百集0/100，原生4K60、真机及艺术质量门仍未完成。

## M2.3 EP021 洛伦兹吸引子完整工程预览

已在本地实际生成第三部标杆45秒540×960/30fps有声三维工程预览：经典Lorenz参数、两组初值差1e-5、RK4步长0.005、7001时刻×2状态，前8个模型时间单位独立DOP853短程收敛检查通过；三条公式真实编译、1350帧完整解码及渲染期Alpha几何范围检查通过。见 [单集说明](../episodes/EP021/brief.md)、[数学推导](../episodes/EP021/math.md)、[质检](../episodes/EP021/qa.md)、[清单](../episodes/EP021/manifest.json)。目前EP001、EP011、EP021具备全长工程预览；EP008、EP050尚待制作；正式标杆0/5、正式百集0/100。原生4K60、完整Blender/Manim合成、真机与艺术质量门未完成。

## M2.4 EP008 霍普夫纤维化全长工程预览

已实际本地生成第四部标杆45秒540×960/30fps有声三维预览。9条真实纤维、2304个四维采样点，36组链接数经128/256点Gauss积分数值复验；五条公式真实编译、1350帧渲染期完整Alpha几何范围及媒体检查通过。见 [单集说明](../episodes/EP008/brief.md)、[数学推导](../episodes/EP008/math.md)、[质检](../episodes/EP008/qa.md)、[清单](../episodes/EP008/manifest.json)。EP001 Blender构图修复[实际复验](https://github.com/jackxiang0329-source/ruoshui-math-visualization/actions/runs/49579358895)成功，静帧不再裁切；正式全长Blender动画仍待验收。当前四部全长工程预览，EP050待制作，正式标杆0/5、正式百集0/100。保持原生4K60、真机及90分质量门。


## M2.5 EP050 傅里叶级数完整工程预览

原创36个控制点、近似等弧长1024样本，离散FFT与32个直接求和对照、逆FFT、Parseval、纯频率、有限和闭合和残差检验通过。1/5/20/64个非零频率加常数项的离散RMS分别0.328945923/0.169453660/0.028600730/0.002109279。四条真实TeX编译、VTK三维场景内平面旋转向量与逐步描线，实际45秒540×960/30fps有声视频。初版主体偏小，修复并重新渲染1350帧，全几何Alpha范围及完整解码通过，13关键帧检查，响度-15.05 LUFS-I、真峰值-2.66dBTP。详见 [EP050质检](../episodes/EP050/qa.md) 及 [清单](../episodes/EP050/manifest.json)。

本地复现（既有 requirements/lorenz.txt 环境）：
```sh
python -m engine.fourier
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 LP_NUM_THREADS=2 python -m engine.fourier_preview
python -m engine.qa_story --path renders/EP050_fourier/preview.mp4 --width 540
```

五部标杆全长工程预览5/5（220秒、合计6600帧；来自各集已有真实清单，不代表本轮重渲染五集），正式0/5，百集正式0/100。云端任务49579358895两项最终状态success，仍只涉及Blender静帧和独立Manim公式。下一阶段继续M2，先将EP001的真实Sculta资产接入完整Blender动态通道并实际验收，逐集建立高质量1080p/4K60母版、同轴公式合成、色彩/许可/物理手机检查与正式90分质量门；五部未验收前不进入M3。不将此计划当作已完成任务。


## M2.6 EP001 原生高分辨率局部测试与 Blender 正式集成

本地真实Sculta GLB + VTK，原时轴25–26秒，实际原生1080p60与4K60各60帧，均完整解码且Alpha轮廓零越界。4K首次并行编码因4GiB容器内存不足被终止，改为临时原始帧分阶段、顺序编码后成功，1秒片段程序耗时36.28秒。仍为无声局部技术证据，非正式母版。详见 [EP001质检](../episodes/EP001/qa.md) 和 [清单](../episodes/EP001/manifest.json)。

实测4K复现（既有requirements/vtk.txt、TeX、FFmpeg及真实GLB）：
```sh
python -m engine.alpha_pass --glb renders/sculta_input/sphere.glb --out renders/EP001_native4k_staged --start 25 --end 26 --width 2160 --fps 60
python -m engine.qa_alpha renders/EP001_native4k_staged
```
1080p试验使用相同区间，宽1080；4K临时空间按两路每帧RGBA计算，磁盘不足时分段执行，禁止直接放大540p。当前尚未实际拼接整集4K通道。

正式Blender入口新增真实GLB共享网格、45秒时轴、可见拓扑及坐标回读检查、透明输出与抽样帧模式。云端[49585974932](https://github.com/jackxiang0329-source/ruoshui-math-visualization/actions/runs/49585974932) 已提交，待取回真实产物复验。以下命令为候选正式工具链入口（本轮未实际运行Blender）：
```sh
blender -b -t 2 --python-exit-code 1 -P engine/blender_scene.py -- --storyboard --glb renders/sculta_smoke/sphere.glb --mode sample --width 1080 --fps 60 --samples 32 --frames 1,181,271,361,451,541,1501,1561,2700 --out renders/EP001_blender_story
```
样本渲染不代表连续动画。正式标杆0/5、百集0/100；五部工程预览保留，仍处于M2。


## M2.7 EP001 全长原生1080p60与Sculta→Blender九帧实际复验

本地真实Sculta GLB + VTK从0至45秒实际输出2700帧，1747次独立场景渲染，其余静态复用。四条真实TeX重新编译，完整透明轮廓2700帧解码审计通过，基础有声版45秒完整媒体解码、响度及真峰值通过。并扩展原有Manim SVG合成器到1080p60；仍非正式4K60全片。详见[EP001质检](../episodes/EP001/qa.md)及[清单](../episodes/EP001/manifest.json)。
复现（既有requirements/composite.txt与真实GLB/Manim ZIP）：
```sh
python -m engine.alpha_pass --glb renders/sculta_input/sphere.glb --out renders/EP001_native1080_full --start 0 --end 45 --width 1080 --fps 60
python -m engine.qa_alpha renders/EP001_native1080_full
python -m engine.alpha_composite --geometry renders/EP001_native1080_full --manim-zip /path/to/manim-formula-smoke.zip --out renders/EP001_native1080_composite
python -m engine.qa_story --path renders/EP001_native1080_composite/preview.mp4 --width 1080 --fps 60
```
基础有声版由同一原生无声MP4复制视频流、配合同一原创score.wav生成：`ffmpeg -i renders/EP001_native1080_full/preview.mp4 -i renders/EP001_native1080_composite/score.wav -map 0:v:0 -map 1:a:0 -c:v copy -af volume=10.4dB -c:a aac -b:a 192k -movflags +faststart renders/EP001_native1080_delivery/preview.mp4`（先创建输出目录）。正式Blender真实Sculta网格九帧[复验](https://github.com/jackxiang0329-source/ruoshui-math-visualization/actions/runs/49585974932)通过，逐张核验PNG及网格证据，未执行完整动画；仍需解决低维镜头占比、采样噪声、完整同轴动画与艺术质量。正式0/5、百集0/100。


## M2.8–M2.9 连续几何构造与可恢复生产

M2.8 全长1080p60移动排版版通过2700帧工程检测；原生4K60两段120帧无损拼接解码像素完全匹配，1080p两段实际断点复用通过。M2.9 下载云端[连续Blender运动产物](https://github.com/jackxiang0329-source/ruoshui-math-visualization/actions/runs/49590951519)，90个连续RGBA帧及FFV1逐帧像素本地复验通过。正式三维工具链已从离散静帧推进到3秒真实连续运动，仍非全长母版。

M2.9 复用统一数学内核，新增四次真实坐标展开（196个数学样本回归），实际原生1080p60全长2700帧几何，1939次独立渲染，完整Alpha审计通过。复现：
```sh
python -m engine.construction
python -m engine.alpha_pass --glb renders/sculta_input/sphere.glb --out renders/EP001_growth_hd --start 0 --end 45 --width 1080 --fps 60 --growth
python -m engine.qa_alpha renders/EP001_growth_hd
python -m engine.alpha_composite --geometry renders/EP001_growth_hd --manim-zip /path/to/manim-formula-smoke.zip --out renders/EP001_growth_composite --mobile-layout
python -m engine.qa_story --path renders/EP001_growth_composite/preview.mp4 --width 1080 --fps 60
```
4K几何任务（仅计划已实测，本轮未全片渲染）：
```sh
python -m engine.render_chunks --glb renders/sculta_input/sphere.glb --out renders/EP001_growth_4k_plan --start 0 --end 45 --width 2160 --fps 60 --growth --plan-only
```
同一环境移除 --plan-only 才会执行；增长模式已纳入任务源码锁和拼接检查，禁止混合旧硬切版本。当前全长4K合成、电影级艺术、真实手机及正式90分仍需验收，不进入M3。证据及产物哈希见 [EP001质检](../episodes/EP001/qa.md) 与 [清单](../episodes/EP001/manifest.json)。


## M2.10 EP001 全长4K任务首批实际生产

原生4K60的3–10秒7个增长分段已全部真实渲染及独立Alpha检查（420帧、199次独立状态），同一任务重复运行7段全部复用、零重新渲染。完整45段尚余38段，不将局部成果标为母版。复现采用全长一致任务锁，分批区间是0基、左闭右开的分段索引（此处每段1秒）：
```sh
python -m engine.render_chunks --glb renders/sculta_input/sphere.glb --out renders/EP001_growth4k_production --start 0 --end 45 --width 2160 --fps 60 --growth --chunk-range 3 10
```
当前任务本地job.json、7个receipt.json及对应实际媒体必须保留，才能断点复用；后续同环境/同源码执行 --chunk-range 0 3、--chunk-range 10 45（也可进一步细分）。全长拼接仅在45段齐备时自动执行。任意改变已锁源文件、工具版本、字体或模型会拒绝当前任务，不可伪造凭据。当前真实资产及各段哈希已写入 [EP001清单](../episodes/EP001/manifest.json)。
独立[Blender增长矩阵](https://github.com/jackxiang0329-source/ruoshui-math-visualization/actions/runs/49595565240) 接入同一数学构造函数、相机投影居中与边界回读，4个增长段各49个原生1080p60连续帧，64样本；本轮尚未取得此新任务产物。完整Blender 4K与真机未执行。五部完整预览、正式0/5，仍处于M2。


## M2.11 正式Blender生长复验与13秒实际合成

四组[Blender生长任务](https://github.com/jackxiang0329-source/ruoshui-math-visualization/actions/runs/49595565240) 全部成功，原196张1080p60/64样本RGBA与原FFV1本地独立复验通过。按共享数学状态复用停留帧，3–16秒780帧由196个真实来源帧和584个精确静态停留组成，扩展公共直通Alpha合成器后实际生成13秒有声1080p60，完整媒体工程质检通过。原7秒4K拼接资产仍可访问，独立7段媒体未恢复；用其终态原生4K帧进行10–16秒360帧精确静态复用，数学与像素检查通过。原4K几何覆盖3–16秒共13秒，未进行13秒4K视频拼接/有声合成。不能冒充原45段任务全部通过。

复现需实际四个GitHub归档及对应manifest中的report/motion/asset哈希。用 engine.audit_growth_archive 分别复验，收集四份audit记录为按STARTS顺序排列的JSON数组，再执行：
```sh
python -m engine.blender_growth_pass --audits /path/to/blender-audits.json --out renders/EP001_blender_section /path/to/point-to-line.zip /path/to/line-to-square.zip /path/to/square-to-cube.zip /path/to/cube-to-tesseract.zip
python -m engine.alpha_composite --geometry renders/EP001_blender_section --manim-zip /path/to/manim.zip --out renders/EP001_blender_section_composite --mobile-layout
python -m engine.qa_story --path renders/EP001_blender_section_composite/preview.mp4 --width 1080 --fps 60 --start 3 --end 16
```
原生4K静态延伸使用实际原始拼接几何及与manifest相符的receipt JSON（source_interval、width、height、fps、frames、growth、node_asset、geometry_sha256）：
```sh
python -m engine.static_hold renders/EP001_growth4k_joined/geometry.mkv /path/to/prior-joined-receipt.json renders/EP001_static10-16 --end 16
```
完整细节见 [EP001质检](../episodes/EP001/qa.md) 与 [清单](../episodes/EP001/manifest.json)。仍为M2，正式0/5、0/100；全片母版、完整Blender动态及真机验收未完成。


## M2.12 全长混合高清预览与19秒原生4K几何覆盖

实际源媒体哈希匹配，按精确时间轴0–3、3–16、16–45秒组装45秒1080p60有声预览，中间13秒为真实Sculta/Blender，其他为原生VTK。编码前2700个YUV420P像素哈希逐帧一致，完整AAC音轨复制且解码PCM哈希一致，最终完整媒体质检通过。非全长Blender或无损成片。完整4K几何已覆盖0–16秒与42–45秒，共1140帧/19秒；本轮新增开场180个独立状态、结尾1个独立状态及179个同状态静态帧，均独立透明轮廓复验通过。3–16秒780帧无重编码几何拼接采用可信旧序列哈希与完整输出解码验证。参见[EP001质检](../episodes/EP001/qa.md)、[清单](../episodes/EP001/manifest.json)。

复现纯几何模式（使用真实Sculta GLB）：
```sh
python -m engine.alpha_pass --glb renders/sculta_input/sphere.glb --out renders/EP001_4k00-03 --start 0 --end 3 --width 2160 --fps 60 --growth --geometry-only
python -m engine.qa_alpha renders/EP001_4k00-03
python -m engine.alpha_pass --glb renders/sculta_input/sphere.glb --out renders/EP001_4k42-45 --start 42 --end 45 --width 2160 --fps 60 --growth --geometry-only
python -m engine.qa_alpha renders/EP001_4k42-45
```
几何拼接使用各自真实 report.json 和 geometry.mkv：
```sh
python -m engine.join_alpha --start 3 --end 16 --geometry-only --receipt-sequences --out renders/EP001_4k03-16 /path/to/verified03-10 /path/to/verified10-16
```
仅在两个输入report含独立既有审计的geometry_decoded_sequence_sha256时才复用该序列凭据；仍完整解码所有输出帧并按区间核对。否则省略--receipt-sequences，从输入重新解码。旧任务源码锁不可改写，不能将拼接证据冒充原独立分段凭据恢复。

全长混合版用 engine.splice_preview，配置包含width=1080,height=1920,fps=60，segments每项含path,sha256,interval,source_interval,backend；audio含path及sha256。使用manifest中hybrid_hd_full的真实源哈希与对应区间，运行：
```sh
python -m engine.splice_preview /path/to/hybrid-config.json renders/EP001_hybrid45
```
3–16秒13秒4K有声合成已实际启动，但最后阶段容器访问异常，无法重新读取最终文件或质检报告，本轮记为NOT_VERIFIED，不列成品；仍保留先前7秒4K有声版。下一未覆盖原生几何区间16–42秒；全长Blender材质统一、正式4K母版、色彩、真机及90分艺术门未完成，正式0/5、0/100，保持M2。


## M2.13 13秒原生4K有声复验与持久原始帧恢复

上轮643帧截断视频不得计为780帧成品。合成器增加源文件暂存、已验收透明前景区间传输、精确帧数/音轨时长校验及临时文件原子发布。本轮实际3–16秒13秒4K有声780帧完整解码和限定亮像素范围通过，响度-14.82 LUFS-I。16–20秒首次240状态渲染后并行编码OOM；重试240状态原始帧完整但凭据写入同名函数遮蔽报错。独立原始RGBA审计后恢复凭据，串行resume-encode成功，全部240帧解码RGBA与原始字节哈希一致，未第三次渲染。几何覆盖23秒1380帧，20–42秒仍缺1320帧。详见[实际质检](../episodes/EP001/qa.md)与[清单](../episodes/EP001/manifest.json)。

13秒合成实测复现：
```sh
python -m engine.alpha_composite --geometry /path/to/verified03-16 --manim-zip /path/to/manim.zip --out renders/EP001_4k03-16_composite --mobile-layout --stage-source
python -m engine.qa_story --path renders/EP001_4k03-16_composite/preview.mp4 --width 2160 --fps 60 --start 3 --end 16
```
下一缺失区间可使用持久原始帧两阶段模式（以下20–24秒是候选命令，未运行；最后一次同名函数修复已通过静态检查，尚未新渲染验证）。禁止与另一4K编码器并发，原始帧暂存需预检空间：
```sh
python -m engine.alpha_pass --glb renders/sculta_input/sphere.glb --out renders/EP001_4k20-24 --start 20 --end 24 --width 2160 --fps 60 --growth --geometry-only --defer-encode
python -m engine.alpha_pass --glb renders/sculta_input/sphere.glb --out renders/EP001_4k20-24 --start 20 --end 24 --width 2160 --fps 60 --growth --geometry-only --resume-encode
```
只有同一源码锁和原始数据SHA256匹配才能恢复编码；成功独立解码与RGBA原始字节哈希匹配后才清理暂存。新alpha-audit.json记录完整媒体/报告散列及BGRA解码序列哈希，join_alpha --receipt-sequences校验独立凭据后可复用，最终拼接仍解码全部输出帧。正式0/5、0/100，母版、统一Blender、真机、艺术质量门尚未完成。


## M2.14 持久两阶段流程实测与剩余任务锁

最新版持久检查点20–22、22–24秒两段实际原生4K60各120帧，均一次生成检查点、串行编码并独立完整解码通过，原始RGBA SHA256逐段一致，零越界、零新增OOM。当前有效几何源文件共七个，覆盖0–24秒及42–45秒，1620帧/27秒；剩余24–42秒1080帧。原13秒拼接无损副本本轮哈希不符，拒绝该副本；对应3–10、10–16秒原始几何及13秒有声预览仍通过实际哈希检查，后续使用两个有效源文件直接拼接，不重复渲染。独立数学复核20–42秒1320个采样状态通过。

render_chunks.py 已接入--geometry-only持久两阶段任务管理，实际媒体凭据检查与模拟派发、恢复及拒绝测试通过，实际生成9个2秒分段计划；新版管理器尚未完成新任务全流程实渲染。本轮实际新段用alpha_pass两阶段命令完成。详见[实际质检](../episodes/EP001/qa.md)与[清单](../episodes/EP001/manifest.json)。
```sh
python -m engine.render_chunks --glb renders/sculta_input/sphere.glb --out renders/EP001_4k24-42 --start 24 --end 42 --width 2160 --fps 60 --chunk-seconds 2 --growth --geometry-only --plan-only
```
实际执行时去除--plan-only，并用--chunk-range 0 1等半开区间逐段推进；保持源码、环境、任务配置不变且串行执行。当前正式标杆0/5、百集0/100，完整4K成片、统一Blender、物理手机、色彩及90分艺术门未完成。


## M2.15 自动分段生产实际运行

实际运行24–42秒锁定任务的首两个两秒分段，240个原生4K60独立数学状态，持久原始帧、串行编码、独立RGBA一致性审计均通过；同任务再次运行2段直接复用、0段重绘。新版任务锁SHA256 2ea0398c7db0304436b4eaf6cb42852d25dfdb44652ceb00508f5a9b80033b3d（同步公共VTK模块后新建，不篡改旧锁）。实际媒体与凭据见[清单](../episodes/EP001/manifest.json)和[质检](../episodes/EP001/qa.md)。保留任务目录后，同环境与源码执行：
```sh
python -m engine.render_chunks --glb renders/sculta_input/sphere.glb --out /path/to/EP001_M215/job24-42 --start 24 --end 42 --width 2160 --fps 60 --chunk-seconds 2 --growth --geometry-only --chunk-range 2 3
```
上述2 3是下一个28–30秒任务，尚未实际执行。历史资产恢复使用 engine.geometry_inventory，输入可信manifest派生pins（含manifest_commit、node_asset和各section的interval、frames、source_path、sha256、report_sha256、distinct_renders、alpha_bounds_min/max、可选geometry_decoded_sequence_sha256），执行 `python -m engine.geometry_inventory /path/to/pins.json /path/to/reconciled`。实际核对九个媒体，恢复两个缺失或改变的报告为独立来源记录，非重新全量解码，不冒充原报告；实际全片拼接仍须验证输出解码像素。31秒1860帧合格几何，剩余28–42秒840帧。四条公式真实重新编译通过。正式标杆0/5、百集0/100；未执行新有声合成、全长Blender和物理手机验收。


## M2.16 原生4K几何推进至35秒

基于 main eb4971f491681c9655555354bb2817e5520e074a，恢复12个任务锁源码及真实GLB，原job_spec全部字段复核一致。直接使用既有alpha_pass两阶段串行命令，28–30、30–32秒共240个独立原生4K60状态实际渲染、无损编码及完整RGBA散列复验通过，无新增OOM。未伪造自动任务intent或receipt。28、30秒两处接缝前后三帧缩小后像素变化和数学顶点步进均处于邻域正常范围。11个几何源文件散列及媒体规格核对通过，累计35秒2100帧，剩余32–42秒600帧。见[质检](../episodes/EP001/qa.md)及[清单](../episodes/EP001/manifest.json)。源码恢复包仅为本地交付，12个锁定源码、GLB和原任务配置均保持原始字节，不在普通Git重复存储源码。

本轮实测每段先执行--defer-encode再执行--resume-encode，复用原alpha_pass。新建剩余独立任务配置（只计划，尚未执行）：
```sh
python -m engine.render_chunks --glb renders/sculta_input/sphere.glb --out /path/to/EP001_M216/job32-42 --start 32 --end 42 --width 2160 --fps 60 --chunk-seconds 2 --growth --geometry-only --plan-only
```
下一实际区间使用同一配置去除--plan-only并添加--chunk-range 0 1。此前已合格媒体只复用，完整几何拼接必须逐段验证输出解码像素。未重新编译不变公式、未新增有声合成，正式0/5、0/100，统一Blender、4K全长母版、真机与90分艺术终审尚未完成。


## M2.17 原生4K几何39秒历史验收与当前媒体清点

基线 main 4a55388ef22d459fa9dd81e13422b9670c87dec3。恢复九个实际调用模块并逐一匹配Git blob，复用真实Sculta GLB与既有alpha_pass两阶段串行流程；32–34、34–36秒各120个原生4K60独立状态，完整解码RGBA与原始暂存散列一致，Alpha安全区零越界，无新增OOM。34秒接缝六帧缩小抽检无异常跳变，32–42秒600个数学状态独立复核通过。详见[质检](../episodes/EP001/qa.md)与[清单](../episodes/EP001/manifest.json)。未重复开发渲染器或编译未修改公式。

历史工程验收39秒2340帧，当前容器可访问且SHA256匹配35秒2100帧。M2.16的28–32秒240帧已有历史验收记录但原件未恢复；不把历史记录冒作当前完整媒体，不重复渲染。尚未生产36–42秒360帧。下一阶段继续使用同一主分支渲染入口，先恢复缺失原件并核对SHA256，串行补齐剩余三个两秒区间，再按全部真实源凭据无损拼接；以下命令是36–38秒后续复现示例，本轮未执行：
```sh
python -m engine.alpha_pass --glb renders/sculta_input/sphere.glb --out renders/EP001_4k36-38 --start 36 --end 38 --width 2160 --fps 60 --growth --geometry-only --defer-encode
python -m engine.alpha_pass --glb renders/sculta_input/sphere.glb --out renders/EP001_4k36-38 --start 36 --end 38 --width 2160 --fps 60 --growth --geometry-only --resume-encode
```
本轮源码恢复与验收包记录在manifest，视频及临时文件不入普通Git。无新增有声合成；全长4K母版、统一Blender、物理手机、色彩与90分艺术门未完成。正式标杆0/5，百集0/100，保持M2。

## 单集资产归类（2026-12-16）

EP001 顶点 Sculta 源码从 `assets/sculta/ep001_vertex.sculta` 无损迁至 [vertex.sculta](../episodes/EP001/vertex.sculta)，原 Git Blob SHA `7914db284d54ffdcb6bf0daca2a71e6b4166364d`；冒烟测试读取此文件，不再内嵌第二份球体定义。迁移前固定提交 `5f6ebeaae2445c00021c13016ac95a788c8e9cd4`，历史渲染、质量记录和正式成片状态不变；本批不代表重新渲染通过。


## M2.19 首个45秒完整原生4K60有声工程预览

基线 d21e6658e13559735b340b5b76facb2b59537bda。28–32秒恢复媒体原始RGBA及历史BGRA序列SHA256完全一致，重新封装的容器哈希另行登记，不增加已完成帧数。16个源文件经实际哈希及规格核验，全长2700帧无重编码FFV1拼接后按16段实际完整解码与像素序列校验全部通过；PTS严格递增。完整750,091,134字节无损几何及完整21,009,770字节4K有声MP4均实际生成。复用现有alpha_composite.py及真实Manim ZIP，四条源公式实际编译、F02两行显示式实际编译，44组文字边界与2700帧最终媒体审计通过，-15.05 LUFS-I、-2.66 dBTP。11张360×640最终MP4解码截图视觉抽检，非真机。math.md新增本集旋转族的连续投影非退化证明。详细散列、来源、审计与限制见[清单](../episodes/EP001/manifest.json)和[质检](../episodes/EP001/qa.md)。

已验收全长无损几何目录应包含与清单匹配的geometry.mkv、report.json；使用完整生产凭据包中的索引与报告。原合成器实测：
```sh
python -m engine.alpha_composite --geometry /path/to/verified-full-geometry --manim-zip /path/to/manim-formula-smoke.zip --out renders/EP001_full_native4k --mobile-layout --stage-source
python -m engine.qa_story --path renders/EP001_full_native4k/preview.mp4 --width 2160 --fps 60
```
原有渲染与合成代码未改动，无新增分支。全部大媒体本地交付，不入普通Git；完整生产验收ZIP含源码快照、原始/恢复凭据及实际媒体审计。当前完整4K版实际后端为Sculta资产+VTK与真实公式，不能冒充全长Blender或电影级终审。仍保持M2、PREVIEW_RENDERED，正式0/5、0/100。下一阶段优先统一电影级视觉与Blender生产、真机及色彩验收，并在不降低正式标准的前提下推进其余四部标杆。


## M2.21–M2.23 EP008 高清与原生4K生产

M2.21实际45秒1080p60/2700帧通过工程与抽样BT.709编码色彩审计；M2.22扩展现有hopf_preview.py支持原生2160宽与区间渲染，从唯一TeX真源派生F01两行定义，实际3–4、27–29秒180帧通过。M2.23复用同一渲染器blob 5d2820b53b77e92d3bffae8a0fd1ca0ece302242，不修改已合格镜头的构图，实际新增0–3及4–9秒480帧，五公式每段真实编译、完整媒体解码、三个色彩参考帧及两张手机尺寸抽检通过。累计0–9、27–29秒11秒660帧，未进行整片拼接及音轨接缝验收；尚余9–27、29–45秒2040帧。math.md新增投影圆解析形状与连续间距下界，实际2304点复核通过。参见[EP008质检](../episodes/EP008/qa.md)及[清单](../episodes/EP008/manifest.json)。实测命令：
```sh
python -m engine.hopf_preview --glb renders/sculta_input/sphere.glb --width 2160 --fps 60 --start 0 --end 3 --out renders/EP008_4k00-03
python -m engine.qa_story --path renders/EP008_4k00-03/preview.mp4 --width 2160 --fps 60 --start 0 --end 3
```
下一缺失区间9–15秒复用相同参数，只改变start/end和输出目录；未执行。正式全长Blender/Manim、线性色彩、真机及90分艺术门未完成，保持M2、正式0/5及0/100。大媒体本地归档，不进入普通Git。

## M2.24 分段续渲染清单及归档预检

基线 main c62c6e0efbff27f4b3decb76c9b59ca5537ade37。新增共享 engine/qa_segments.py：使用整数帧半开区间检查规格、帧数、越界、重叠、路径与SHA256格式；区分清单已记录帧数和本地实际文件散列匹配帧数，并输出缺口的可重入分段计划（默认3秒）。归档缺失、大小或散列不匹配时CLI返回非零；缺口本身不是媒体验收通过。实际本地Python测试：以四段同区间的合成字节文件验证660帧记录、2040帧缺口、12个计划分段及660帧散列匹配；缺失、大小不匹配、同大小散列不匹配三类负例均正确区分；7个非法输入（错误区间长度、非帧网格、越界、错误帧数、非法散列、路径穿越、重叠）均拒绝。测试文件不是视频，不计入渲染。源码本地Git blob为424079651e4303147539bfada62f30b5733d0275。

实际EP008清单复核：M2.22与M2.23四段合计660帧，缺口[540,1620)、[1740,2700)，即9–27秒与29–45秒。历史媒体及真实Sculta GLB未在本轮本地环境取得，未重新核验原件或渲染、编译、手机终审，不改变历史覆盖和正式0/5、0/100。此工具不是媒体解码、色彩、接缝或正式质量门。

`python -m engine.qa_segments episodes/EP008/manifest.json --groups native_4k_samples native_4k_production --chunk-seconds 3`

恢复历史原件后追加 `--root /path/to/archive`；root下需保留清单记录的相对路径。先检查归档状态，再依照render_plan_seconds补缺口；不能把缺失的历史文件视为已恢复。完成后继续现有qa_story、qa_color及全长音视频接缝验收。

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


## M2.30 权威清单绑定全长拼接与数学复验

基线 main 1a1375fe1c155283d4f60065cc048381a0e2db4e。读取现有EP008清单的8组14段，记录覆盖0–45秒2700帧，当前容器没有任何历史视频原件，文件库标题检索未命中，GitHub直连DNS失败；本轮未恢复原件、未重复渲染、未全长拼接。新增共享归档门禁 join_folders，直接复用 qa_segments.audit，要求全部目标帧有匹配字节数及SHA256的原件，按时间轴排序，并校对每段report.json中的区间、帧数、分辨率、fps、媒体散列。join_preview新增可选清单模式，保留原位置参数模式供阶段拼接；成功报告记录清单SHA256和分段组。此门不是正式母版验收；不允许以其代替后续逐帧解码、PTS、色彩、连续音轨及人工验收。运行时归档文件须保持不变。

本地实测原始及新增归档测试13/13通过，非全仓测试。修改后Git blob qa_segments.py 8f7196ae2bd609d079b397de4e5e47714981ca87、join_preview.py bcbb59375ebffc3b26931f69abf30097c96da02f、test_manifest_join.py 90b11a0c3c4446dd290cd9e611610a5f5e340ad5，与提交内容一致。使用FFmpeg 7.1.5真实编码两段540×960/60fps、各60帧的合成测试矩形（非EP008数学场景），实际从乱序清单自动排序、视频流复制、120帧解码像素散列逐帧一致、PTS严格i/60、限定亮像素安全区零越界；原45秒测试PCM截取[0,96000)采样一次AAC编码，audio start_pts=0、duration_ts=96000、time_base=1/48000。输出SHA256 b9b6f039c9f22f15cafe786dfbf0e060e69dd5a0e94f22c591b2111e778da54b，解码序列SHA256 de99fa0a8a3f55ad75cbb8686bfa75c500e1b7a899b558c54d4dbf6b06ce3983。测试音频-21.81 LUFS-I、-20.84 dBTP，不是正式响度通过。首次合成测试缺少BT.709 primaries/transfer标签，正确拒绝，补充x264参数后成功；缺root参数正确拒绝。实测使用完整原版qa_story.py（blob 8492cd9d1a37e6b27a07973cb03c6a21106abe6a）和join_alpha/color_pipeline所需函数原样摘录，并非全仓克隆。

EP008原版hopf.py、formulas.tex本地Git blob分别29a0931e506105bbf1a4bd052abaa0372fff4d7d、ea70a5318e8a01723117317c6c34518545d65f55。NumPy 2.3.5实测2304采样、36对Gauss积分，单位范数平方误差5.551115123125783e-16，映射误差9.43689570931383e-16，细网格链接积分误差0.0001633145970643124，非链接对照-5.53258108042665e-19。pdfTeX 1.40.26逐条真实编译5/5（article + amsmath/amssymb，未使用正式合成模板），无Missing character或LaTeX Error。

归档齐备后在仓库根目录执行（每段必须含原始preview.mp4及一致report.json；使用新输出目录）：

```sh
python -m engine.join_preview --manifest episodes/EP008/manifest.json --groups native_4k_samples native_4k_production native_4k_m225 native_4k_m226 native_4k_m227 native_4k_m228 native_4k_m229a native_4k_m229c --root /path/to/archive --score /path/to/full-score.wav --out renders/EP008_full_join
```

本轮Blender/Manim/Sculta CLI不在PATH，未运行正式三维渲染、真机、艺术终审或发布；正式0/5、0/100，EP008保持PREVIEW_RENDERED。下一步恢复全部14段媒体与报告及连续音轨，再执行上述入口。


## M2.31 历史原件按散列恢复与端到端复验

基线 main baa623a614ed6bd516ef583126ea8f3cd2991e90。复核上一轮 qa_segments、join_preview 和 test_manifest_join 三个本地文件的 Git blob 与远程一致；本地 FFmpeg 7.1.5、VTK 9.6.2、NumPy 2.3.5、pdfTeX 1.40.26 可用，Blender/Manim/Sculta CLI 不在 PATH，GitHub 直连 DNS 未返回地址。读取 EP008 最新清单确认8组14段、时间轴2700帧的历史记录；本地检索与文件库标题检索未取得历史成片原件（不代表其他存储不存在），本轮没有新增EP008数学场景帧或45秒拼接。

新增共享 engine/recover_archive.py（blob 0a254fe04369930b700eef398da7fa17e3e4f91e），复用 qa_segments 的时间轴和完整归档门禁。可扫描目录与单独指定的ZIP，按字节数和SHA256识别改名媒体；不直接解压ZIP成员路径，只写清单固定路径。默认dry-run不写入；--apply只创建缺失文件，不覆盖冲突原件或报告；报告必须与清单的区间、帧数、媒体规格和散列一致才可复制，不能凭空生成。恢复后再次审计并执行join_folders预检；原件完整但报告缺失时仍禁止拼接。仅支持常规MP4/ZIP、同目录report.json；未验证嵌套ZIP、Windows/非硬链接文件系统、并发归档写入或超大文件的内存占用，运行时应保持源目录稳定。不是完整媒体解码或正式质量门。

新增 tests/test_recover_archive.py（blob 3f51a1280eef84232f602e958139caa705328751），本地实际运行现有两组归档测试及新增七项，共20/20通过（非全仓测试），包括dry-run、改名恢复、重复执行、ZIP穿越成员不解压、错散列拒绝、冲突原件/报告保留、报告不符不放行。测试日志SHA256 6d687779c9713efe21b7fbf61cd5e0e2a9f3ae971f9e12fefa3dd2d0b885c4e4。使用上一轮真实540×960/60fps两段各60帧的合成测试矩形MP4，改名打包ZIP（SHA256 8543c834ee4decef4311876a6fd2885b09db8a5e1a83ff04cd86fa4f0908287a），从空目录恢复120/120帧及两份报告，预检通过；随后复用join_preview实际合成，120帧解码像素序列散列与M2.30一致 de99fa0a8a3f55ad75cbb8686bfa75c500e1b7a899b558c54d4dbf6b06ce3983，PTS精确60fps，48kHz双声道AAC一次编码，duration_ts=96000、time_base=1/48000，限定亮像素横向零越界。默认增益实测-11.42 LUFS-I，偏离目标；测试音轨改用--gain-db 6.8后实测-15.01 LUFS-I、-14.01 dBTP，输出SHA256 42907d52fae1b340c6a2a19e8b694e4c0c2348aa02ab1130f5681abe66a10e5a。该增益只适用于测试素材，不更改EP008正式音轨增益。以上为恢复与拼接集成测试，不是EP008成片或新增数学场景渲染。

EP008 hopf.py（blob 29a0931e506105bbf1a4bd052abaa0372fff4d7d）实际重跑2304点、36对Gauss积分，单位范数平方误差5.551115123125783e-16、映射误差9.43689570931383e-16、投影圆半径极差1.5543122344752192e-15、细网格链接误差0.0001633145970643124。公式真源 blob ea70a5318e8a01723117317c6c34518545d65f55，复用上一轮从该真源生成的五份独立article测试TeX实际重新编译5/5，未见Missing character或LaTeX Error；非正式Manim合成图层。

恢复实际历史包的命令（将路径替换为真实下载目录或ZIP，可重复--source；先dry-run，再加--apply）：

```sh
python -m engine.recover_archive episodes/EP008/manifest.json --groups native_4k_samples native_4k_production native_4k_m225 native_4k_m226 native_4k_m227 native_4k_m228 native_4k_m229a native_4k_m229c --root /path/to/archive --source /path/to/old-bundle.zip
```

预检通过后才使用M2.30的完整清单拼接入口。当前未运行正式Blender/Manim/Sculta生产链、未执行物理手机或90分艺术质量门，正式0/5、0/100不变。下一步实际取得历史凭据ZIP/原件和连续源音轨，避免重复渲染已经记录的区间。


## M2.32 EP021 原生4K60分段入口与真实开场渲染

基线 main 883f94682534f4a308c0479fccb27ebbdc306dcf。复用数学内核、VTK三维管线、共享BT.709转换、TeX及原创音轨，升级现有lorenz_preview入口；真实本地0–3秒2160×3840/60fps 180帧有声工程片段，105.26秒，严格解码/PTS/限定安全区检查通过，3条真实公式编译。三张手机尺寸实际截图已检查，轨迹偏暗、构图留白大、图表偏小，真机、Blender/Manim/Sculta正式链路和艺术终审未执行。完整证据与命令见 [EP021 QA](../episodes/EP021/qa.md) 和 [清单](../episodes/EP021/manifest.json)。凭据包会话交付，不入普通Git。EP021 4K历史记录180/2700帧，仍为PREVIEW_RENDERED；EP008原件未恢复，正式0/5、0/100。未执行全仓测试。


## M2.33 EP021 续渲染及连续5秒预览

基线 main 87eacd5277464fa7977604a65ffaf5f3c6cf17cd。沿用M2.32引擎不修改数学或镜头，恢复旧180帧并核对原件散列，新渲染3–5秒120帧原生2160×3840/60fps，58.71秒，3条真实TeX编译及7001时刻×2轨迹数学复验通过。复用join_preview无视频重编码拼接前5秒，300帧解码像素序列一致、PTS精确、连续音轨一次AAC编码；实际QA见 [EP021 QA](../episodes/EP021/qa.md)。凭据ZIP会话交付。累计300/2700帧，正式0/5、0/100，未完成艺术精修、真机、正式Blender/Manim/Sculta链路或全仓测试。


## M2.34 EP021 续渲染至9秒与集中原件归档

基线 main 4af3e5f54f265e64ccecaf9c44aad585c0985087。复用M2.32渲染引擎，恢复并核对旧300帧，新渲染5–9秒240帧原生2160×3840/60fps，118.38秒，数学复验与3条真实TeX编译通过；原3组归档回归20/20通过。两张实际参考帧BT.709编码色彩比对与5秒接缝诊断已执行。三个原件无视频重编码拼接0–9秒540帧，逐帧解码像素序列一致、PTS严格60fps、连续音轨一次编码；-14.98 LUFS-I/-3.70 dBTP。凭据ZIP集中全部三个原件及报告，55项完整性通过。详见 [EP021 QA](../episodes/EP021/qa.md) 和 [清单](../episodes/EP021/manifest.json)。仍有轨迹偏暗、留白大、图表偏小，未执行正式Blender/Manim/Sculta、物理真机、全仓测试、艺术90分及发布；正式0/5、0/100。


## M2.35 EP021 双翼镜头与连续15秒原生4K60预览

基线 main c4a4c69fda0bd248e1b268228c9bab12014671b0。沿用M2.32渲染引擎，恢复并核对旧540帧，真实本地新渲染9–15秒360帧原生2160×3840/60fps，169.99秒；三条真实TeX编译及7001时刻×2轨迹数学回归通过。新增双轨迹短期DOP853与图表log10距离收敛测试2/2通过，原归档测试20/20通过；生产步长log10距离最大偏差1.0435051933654904e-6，仅模型时间0–8。三张实际参考帧色彩比对与9秒计划换镜接缝诊断已执行。四个原件无视频重编码拼接连续0–15秒900帧，解码像素一致、PTS严格60fps、连续音轨一次编码；-14.92 LUFS-I/-3.70 dBTP。凭据ZIP62项完整性通过，包含四个原件及报告。见 [EP021 QA](../episodes/EP021/qa.md) 与 [清单](../episodes/EP021/manifest.json)。轨迹偏暗、留白大、图表偏小，正式Blender/Manim/Sculta、全仓测试、物理真机、艺术90分及发布未验收；正式0/5、0/100。累计900/2700帧，剩1800帧。


## M2.36 EP021 核心演化镜头与连续18秒原生4K60预览

基线 main 93109d2360b5f1825a11aae2488c14677a9e4687。沿用M2.32引擎，旧900帧原件复验散列一致；首次执行超时，丢弃临时文件后成功实际渲染15–18秒180帧原生2160×3840/60fps，91.14秒，3条真实TeX编译及22项局部回归通过。新增有限区间端点增长率诊断，模型时间10–28固定9段六增长三收缩，非李雅普诺夫指数。三张真实参考帧色彩比对及15秒计划换镜接缝诊断通过对应工程检查。五个原件无视频重编码拼接0–18秒1080帧，逐帧解码像素一致、PTS严格60fps、连续音轨一次编码；-15.08 LUFS-I/-3.56 dBTP。凭据ZIP66项完整性通过，包含五段原件及报告。详见 [EP021 QA](../episodes/EP021/qa.md) 和 [清单](../episodes/EP021/manifest.json)。仍有轨迹偏暗、留白大、图表偏小，正式Blender/Manim/Sculta、全仓测试、物理真机、艺术90分及发布未验收；正式0/5、0/100。累计1080/2700帧，剩1620帧。


## M2.37 EP021 共享时间轴及连续21秒原生4K60预览

基线 main 2ca64748938228852b3e8d7138d2c7a1b94019bb。旧五段1080帧原件复验一致，锁定旧引擎实际新渲染18–21秒180帧原生2160×3840/60fps，146.2秒；3条TeX真实编译。提取共享lorenz_timeline.py并接入VTK；4050个30/60fps采样状态与旧逻辑逐项一致，新增4项、原22项测试均通过，旧/新版各6帧540p60实际回归小样解码像素一致；非新版正式4K或Blender/Manim集成验收。两张实际参考帧色彩比对、18秒接缝诊断已执行。六段原件无视频重编码拼接0–21秒1260帧，逐帧像素一致、PTS严格60fps、连续音轨一次AAC编码；-14.98 LUFS-I/-3.56 dBTP。凭据ZIP77项完整性通过，含六个原件与报告、两版源码及小样。详见 [EP021 QA](../episodes/EP021/qa.md) 与 [清单](../episodes/EP021/manifest.json)。累计1260/2700帧，剩1440帧；轨迹偏暗、图表偏小、留白大，正式Blender/Manim/Sculta、全仓测试、物理真机、艺术90分及发布未验收；正式0/5、0/100。


## M2.38 EP021 实际 Blender Cycles 主线适配

基线 main 338e8feec027457986b3bb7f5c02d84a8b8f3065。旧M2.37 ZIP和六段及21秒拼接散列复验一致。当前环境VTK 9.3.1 无旧EGL入口，Xorg socket失败，实际已有 Blender 4.3.2。复用原RK4及时间轴，新增透明Cycles几何采样及严格收据合成；共用LaTeX/距离图层、NumPy像素检查与验证NPZ导出。实测21–24秒540×960/60fps 180帧16 samples有声预览，另实渲原生2160×3840三张32 samples样帧与合成；两者绝不冒称连续4K母版。32项局部回归通过、7个分镜状态的图层RGBA A/B一致、三条真实TeX编译，180帧实际Alpha与解码、PTS及三参考色彩通过。手机尺寸截图抽检、未作真机及正式艺术终审。详见 [EP021 QA](../episodes/EP021/qa.md) 及 [清单](../episodes/EP021/manifest.json)。连续4K仍1260/2700帧（21秒），正式0/5、0/100。EP021 Sculta/Manim合成及全长Blender仍待执行。


## M2.39 EP021 Blender 原生4K60及可恢复逐帧检查点

基线 main b4766fc1f505857451f08aaa063fc95583cbc805。复验旧21秒原件与M2.38归档，不重渲；真Blender 4.3.2 Cycles/32 samples/8线程渲染21–22秒60张2160×3840原生帧，实际2帧停止再恢复58帧、总314.578秒。增加单写者原子检查点、job身份绑定、完整逐帧验证、保守原生render border及合成/同质join身份约束，阻止异后端混拼，QA色彩CLI支持全局参考帧偏移。旧全画幅同帧A/B Alpha逐像素一致、4个RGB像素最大差1码值，线程不同不宣称独立加速基准。45项局部回归、3条真实TeX编译及数学复验，真实1秒H.264/AAC编解码、PTS、颜色及3手机尺寸截图抽查；亮像素越界0，-16.33 LUFS-I片段略低于母版下限。原生透明帧60张分3 ZIP及主证据ZIP均实际校验，详见 [EP021 QA](../episodes/EP021/qa.md) 和 [清单](../episodes/EP021/manifest.json)。历史VTK 1260帧与新独立Blender 60帧不得合并冒称同质连续母版，正式0/5、0/100。Sculta/Manim、全长母版、真机及艺术验收仍未完成。
