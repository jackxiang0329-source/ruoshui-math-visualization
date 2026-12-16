# EP001 M1 工程预览真实验收 · 2026-12-15

本记录针对容器实际运行的预览，不是正式母版。运行环境：Python 3.13.5、NumPy 2.3.5、OpenCV 4.13.0、Pillow 12.3.0、pdfTeX 1.40.26 (TeX Live 2025/dev/Debian)、FFmpeg 7.1.5。

| 检查 | 结果 | 证据 |
|---|---|---|
| 拓扑 | PASS | 16顶点、32唯一棱、各顶点度4 |
| 旋转 | PASS | 6坐标平面×25角度；正交、det=1、顶点范数、棱长保持，绝对容差1e-12 |
| 投影 | PASS | 有限投影，拒绝奇点；360帧顶点坐标范围 x=59.47–412.24, y=302.67–665.53，画布540×960 |
| LaTeX | PASS | 4条真实pdflatex编译；无Missing character；PDF经600dpi灰度光栅转换透明图层 |
| 预览编码 | PASS | H.264, 540×960, 30fps, 360帧, 12秒，1,453,827字节 |
| 预览解码 | PASS | ffmpeg -v error -i renders/EP001_preview/preview.mp4 -f null - 成功 |
| 关键帧 | PASS（抽检） | 1、4、7、10秒四个公式场景人工图像观察，公式及主体未见截断 |
| 真机手机/抖音UI | NOT_RUN | 未在物理手机或实际平台测试 |
| Sculta / Blender / Manim | NOT_RUN | 当前容器未安装对应可执行程序/模块；网络无法解析 github.com，未运行其集成 |
| 4K60、正式45秒、音轨及最终评分 | NOT_RUN | 当前仅12秒无声低分辨率工程预览，不可发布为正式验收片 |

复现命令：python -m engine.geometry；python -m engine.preview；ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames -show_entries format=duration -of json renders/EP001_preview/preview.mp4。

实际预览 SHA-256: 0cf97b721b519d8863575758b4f28ba914bd838b2c372b26147779dc97ad2ce1 。视频由对话交付，未上传为仓库资产。源码已提交，逐文件回读 blob SHA 与运行版本吻合：

- engine/geometry.py: 8b35e90bbd06e9b46c99624fb85dce3a2759aa59
- engine/latex.py: 9308bb7f05e198f45447bd9b345660e0e3d025ff
- engine/preview.py: 3055d291f140c4d90fcd1b9d2af5a1472c89f0bd
- episodes/EP001/formulas.tex: c78566b7b1747c53eeed8487048c277b2c948f56

下一步：安装及锁定Sculta/Blender/Manim版本，验证最小GLB导入；为动态几何建立真正三维材质与镜头路径；增加完整45秒叙事、声音、正式公式动画及真机测试。没有这些证据不得标为 QA_PASSED。


## M1.2 三维材质工程验证（同日追加）

实际引擎 VTK 9.6.2 / EGL 离屏渲染；复用原数学和TeX模块。新增361组场景采样，验证拓扑一致、三维点有限、所有棱长度大于1e-8、周期首尾误差在1e-12以内。实际生成120帧、540×960、30fps、H.264、4.000秒，无声；完整ffmpeg解码成功，F04由pdfLaTeX实际编译，日志无Missing character。查看第0、30、60、90帧，修复后未见核心公式和主体明显截断。

首次几何带阈值审计（最大RGB通道值>75、y=278:690）发现93/120帧横向越界；相机垂直视角49→60度后重渲染，`python -m engine.qa_vtk` 输出：frames=120 unsafe_x=0 min=[69 348 299 596] max=[112 407 355 644]（各帧x最小、x最大、y最小、y最大统计）。仅为亮像素指定区域审计；不能替代全部图层检查或真机验收。

修正版视频 SHA-256：edb8b8a95d28a4e1a37ff6123193934f9cbaac5ff2cfaab7ca3bb242d6bc4c6f。源码Git blob核对：
- engine/scene_data.py：725c384b06d08e340ab08e059d717f4fdb551ed0
- engine/vtk_preview.py：2624b05862daadb1b8f3d08819cc4f0dbc4e08e5
- engine/qa_vtk.py：893e7be393bd09d2047bf1159f382ee7e04fa7f3

Blender、Sculta、Manim仅新增候选脚本，本环境未安装，实际运行、版本兼容性与源码运行测试均NOT_RUN。正式样片仍未完成，不新增正式完成集数；视频不进普通Git。详见 docs/toolchain.md。


## M1.3 45秒完整分镜预览

基于最新主分支复用 geometry、scene_data、latex 和 VTK actor。新增时间轴、原创音轨、45秒三维预览和自动化媒体审计。实际运行：
- 11段连续分镜，0–4维顶点与棱计数正确；2700个60fps时间采样投影均有限；首尾几何一致（容差1e-12）。
- F01–F04 四条公式经 pdfLaTeX 编译，无 Missing character/编译错误；11张合成图层的非透明包围盒均处于预设安全区。
- 实际 VTK 离屏生成 540×960/30fps/H264，1350帧、45.000秒，AAC 48kHz双声道；全片解码成功。
- 首次响度 -25.44 LUFS、真峰值 -13.33dBTP，低于目标；使用原始PCM增加10.4dB，复制已渲染视频流并重新编码音频。修正后实测 -15.05 LUFS-I、-2.66dBTP，符合 -14至-16 LUFS及不高于-1dBTP 的工程目标。
- 1350帧限定亮像素几何带 (y=278:655, max RGB>75) 横向越界0，空区域0；边界统计 min=[70,241,299,474], max=[233,407,466,644]。11个分镜首帧实际截图抽检。此非完整网格/图层证明，不代表实际手机或平台测试。
- 最终预览 SHA256: 3dfb84fe862a8c5291a312130b258169d788ec01fd485305519c9de459cb98a2，4,746,982字节。修正后的源文件含相同音频增益；本次最终媒体采用视频流复制重混音，没有重新从头渲染几何。可运行 `python -m engine.story_preview` 再 `python -m engine.qa_story`；不同编码/驱动环境哈希可能变化。
- 真实 Sculta、Blender、Manim仍NOT_RUN；添加云端候选测试工作流，尚未观察到运行结果。4K60母版、完整电影级视觉、物理手机验收、最终评分、发布均NOT_RUN。预览不能计为正式成片。


## M1.4 真实 Sculta 资产与本地720p完整预览

本轮基于 main 9d5783c1d36b4d1d0abbd6f4a781c57e3eec5978，未新建分支。渲染在本会话 Linux 容器内执行，不是用户电脑。当地环境仍无 Sculta、Blender、Manim；从真实 GitHub Actions 产物取得 GLB 与独立公式视频。
- 云端首次运行 [49567395155](https://github.com/jackxiang0329-source/ruoshui-math-visualization/actions/runs/49567395155)：Sculta 0.4.7 严格导出成功（日志 V=482，F=512，多边形面；WT=ok，NM=0，B=0），Blender 4.0.2 导入因 Python 缺 NumPy 失败，原静帧渲染跳过。Manim 0.19.0 独立公式动画成功（12个动画步骤，4条公式、4个SVG）；下载后 ffprobe 检查 540×960/30fps/360帧/12秒，FFmpeg 全片解码成功。公式视频 SHA256 cf80b0f2aefb55d3636e930372c550cf581e2c07a2a0091d5eff24272dff4a1b。未完成与正式三维时间轴的 Manim 合成。
- 从该任务的 Sculta artifact 16895310043 提取 sphere.glb，SHA256 ab27c5dc1c487249b2827723bb8d1b5e35657cdce0afb44f879beb327f42ef99。本地 trimesh 4.11.1 验证合并重复顶点后482顶点、960三角面、闭合、绕序一致、正体积0.5152427073495923 m³，轴对齐包围盒 [-0.5,0.5]³ m；缩放为场景半径0.066，16个超立方体顶点节点复用该网格。棱仍由 VTK 管线和真实四维投影生成，不声称整个模型由 Sculta 生成。
- 4秒集成测试实际本地渲染120帧、540×960、30fps，完整解码成功，限定几何带亮像素横向越界0，SHA256 e7c2b1fde389114b0dba6389a2d1d15f9974945b02d53073c2bd02b65b9561fb。
- 45秒工程预览以原生720×1280、30fps、1350帧重新本地渲染，非放大旧视频；11段分镜与2700个60fps数学时刻采样通过，四条真实 pdfLaTeX 公式全部编译。启用4倍多重采样请求、24边管状网格和温和柔光后处理，未独立测量驱动实际抗锯齿样本数。11张图层包围盒校验通过。
- 新版媒体检查：H.264/AAC 48kHz双声道、45.000秒、5,545,304字节、完整解码成功；响度 -15.05 LUFS-I、真峰值 -2.66 dBTP；1350帧指定亮像素几何带横向越界0，边界最小[93,322,399,633]、最大[310,543,621,859]。11张关键帧人工抽检；低维部分留白较多，光照、动效和叙事仍不够电影级。安全区检测不替代手机实测。
- 新预览 SHA256 82659978179cf436f1a9e5b5a3e8a1be69fc8e3e5f3ab83f4bcb04d7d5da8239。仓库记录源与证据，视频本地交付，未作为普通 Git 大文件提交。
- 真实运行源码 blob：engine/sculta_asset.py 99544b6310b0a4e6b8218657a7b3a2870536ca17；engine/vtk_preview.py 603fd4380b098050d14c38a7eb2de9873632d1cf；engine/story_preview.py 668ea92fabf72029d4ffcc2af3b2a89d32e9cc59；engine/qa_story.py 37989be6e1bb53e12714a2e85929058dc862d5b6。
- Blender 缺 NumPy 根因已经定位，CI 增加系统 python3-numpy 及 Blender 自身 Python import 预检，并独立尝试静帧。修复工作流 [49569933994](https://github.com/jackxiang0329-source/ruoshui-math-visualization/actions/runs/49569933994) 已进入队列，最终结果尚未确认。
- 正式4K60电影级母版、真机验收、Manim与三维合成、正式评分、发布均未完成；状态仍 PREVIEW_RENDERED，正式标杆0/5，正式百集0/100。

复现见 docs/toolchain.md M1.4。历史 M1.3 记录保持不变。

## M1.5 真实 Manim 矢量公式与本地电影感合成（2026-12-15）

基线 main e6ccb01f365db5051d2f6a36a6cd2c3555c454f0。保持正式原生4K60/90分门槛。

- 第二轮云端 [49569933994](https://github.com/jackxiang0329-source/ruoshui-math-visualization/actions/runs/49569933994)：Sculta 0.4.7→GLB→Blender 4.0.2 导入及尺度检查实际成功（该步骤 success）；后续独立 Cycles 静帧失败，错误为 `RuntimeError: Error: Build without OpenImageDenoiser`，并非数学采样错误。关闭兼容性 smoke 场景的 OIDN（正式高质量渲染仍需支持的降噪或足够样本数），新复验 [49572399900](https://github.com/jackxiang0329-source/ruoshui-math-visualization/actions/runs/49572399900) 已入队，尚无通过证据。
- 本地复用 M1.4 实际 Sculta 节点/VTK 三维原生720p素材，未重新运行 Sculta/Blender/VTK三维求解或渲染；沿用真实几何时间轴，进行45秒逐帧后期合成。新增深空背景、柔光增强、品牌排版、装饰脉冲与公式淡入淡出，粒子及脉冲为装饰，不是四维棱。
- 使用云端真实 Manim 0.19.0 产物 ZIP（artifact 16893379245，SHA256 be85f0d4a3cbc83b58999a08685be0755ecdb59239a0bb11e966818d25c09089）。本地将 ZIP 内四个原始 .tex 的 align* 内容分别与仓库 formulas.tex 精确匹配，四条对应 SVG 用 CairoSVG 2.8.2 光栅化并按共享分镜时间轴渐变透明度；没有把独立 Manim MP4 直接合成，也未在本地运行 Manim。F04在25–42秒间连续显示，避免32秒分镜切换时重复闪现。
- 真实 SVG 哈希（F01–F04）：76cdb5130dd6c02bab107b392d93d9e2eb55c47f5efeaddbf215c42b2abb85cc；b144f414affa37c38fa626eee5d206a7014e894307d6f4e6b314521e779381f8；f0620c5a38562ff43a3e252a626c5653c0b15172b41f637fcc1118fa71b9f1f6；27164b2b010436ff2de6f0e0f522d73c141320b8828a90eea056ae74031e0c45。源自之前实际编译产物，本轮不重复计作新编译。
- 本轮实际重新执行11段时轴、0–4维计数、2700次数学采样与首尾几何检查，所有文字图层及公式放置边界断言通过；输出720×1280/30fps/1350帧/45秒 H.264 yuv420p、AAC 48kHz 双声道（复制原音轨）、7,020,495字节。FFmpeg 完整解码与 ffprobe 检查通过。限定几何带亮像素横向越界0/1350；边界统计 min=[91,324,396,635]、max=[307,544,618,863]。响度 -15.05 LUFS-I，真峰值 -2.66 dBTP。抽检11个镜头在开始后约0.7秒的真实截图，四条公式完整，低维镜头仍留白较多，脉冲有细暗线与背景提亮带，视觉精修尚未达标。
- 视频 SHA256 1017c12558742651123da93e2cd2ccb087a87fa281416c31f5cdb0372354d848。实测源码 Git blob afb7148a21b6f07cb3ef84e156ec2bc53dee8ea9（engine/cinematic_composite.py），已回读核对。产物本地交付；普通 Git 不存视频。
- 物理手机、正式4K60、最终评分及发布均 NOT_RUN；正式样片0/5、百集0/100。当前状态 PREVIEW_RENDERED。限制：后期合成依赖 M1.4 的已压缩素材和指定画幅及背景分离假设，不是通用透明三维通道，也不是正式 Blender/Manim 同时间轴全流程。

## M1.6 独立透明几何通道与自适应镜头（2026-12-15）

基线 main 738620aaa541c21a24a71269395d192e8e985b2e。本地 Linux 容器，VTK 9.6.2/EGL、FFmpeg、真实 Sculta GLB、pdfLaTeX；未操作用户电脑。新增 engine/alpha_pass.py 与 engine/qa_alpha.py，复用 geometry、scene_data、timeline、sculta_asset、latex 及 VTK 材质函数。不复用或抠取旧压缩视频；本轮从数学坐标实际重新渲染。
- 数学：实际运行共享时轴11段、0–4维拓扑计数、2700个有限投影采样及几何首尾闭合测试。透明通道仅覆盖原时间轴 [3,17) 秒，含点、线、面、体、超立方体与旋转开端；用点的球状标记作可视化而非声称零维点有体积。输出420帧，其中36次不同场景实际渲染，静态帧复用；并非全45秒或原生60fps。
- 正交相机依据可见顶点在视平面的范围自动调整中心和尺度，兼顾低维可读性与几何安全区；不修改四维数学模型。复用已验证 Sculta 球体资产 SHA256 ab27c5dc1c487249b2827723bb8d1b5e35657cdce0afb44f879beb327f42ef99，482顶点、960三角面。4条公式均重新真实 pdfLaTeX 编译，日志无 Missing character；片段实际展示 F01–F03，F04编译但不在本时间段。
- VTK 原生输出 RGBA，关闭多重采样以验证二值 Alpha，透明背景和真实几何分别保留。FFV1/BGRA 无损 geometry.mkv：540×960、30fps、14秒、11,870,735字节，SHA256 8e1c9f9537527e814d9f8d1b3f134fb8418e806e01eea09d2ced6b97bb4e2700。可独立在其他背景上合成，不使用上一版亮度阈值抠图。
- 合成预览 preview.mp4：540×960、30fps、14秒、420帧、H264/yuv420p、无声、184,257字节，SHA256 687238516c9313f35418e3e892273a685cd00eb14e7b2aa488d74ec3c305a627。该片段不替代 M1.5 的有声45秒预览。
- 对 FFV1 解码后的全部420帧实际运行 qa_alpha：每帧有透明角点、非空不透明几何，Alpha仅0/255；全轮廓均位于 x=43–432、y=278–655，零越界。每帧包围盒四元组 [xmin,xmax,ymin,ymax] 的跨帧最小值 [91,320,348,561]、最大值 [154,384,417,630]，与渲染时报告一致。MP4 完整解码通过。人工观察7张关键帧拼图，低维对象不再过小；仍为硬切镜头，材质及动画节奏未达电影级要求。二值透明未解决抗锯齿边缘，未检查真实手机。
- 源码 Git blob 实测与回读一致：engine/alpha_pass.py 025a205fe65a02d92f7be86c20705b3d7e405bdf；engine/qa_alpha.py 9b7a6e584de82b0a8d017ce0c8457d191a96c7ea。
- Blender 第三轮复验 [49572399900](https://github.com/jackxiang0329-source/ruoshui-math-visualization/actions/runs/49572399900) 本次最后检查两项任务仍在执行，静帧未取得结果。此前 Sculta→Blender 导入和 Manim 独立渲染通过范围保持不变；本轮未在本地运行 Blender/Manim/Sculta CLI。
- 正式4K60、全片独立通道、抗锯齿透明边缘、Manim同时间轴动画、真机及90分验收未完成。状态 PREVIEW_RENDERED，正式样片0/5，正式百集0/100。本地交付产物，不进普通Git。

## M1.7 完整45秒原生透明通道与同步有声合成（2026-12-15）

基线 main 2299192cd5c2190c2109eee65318b3665b0636ac。继续本会话 Linux 容器实际渲染；未操作用户电脑。复用已测试 alpha_pass.py、qa_alpha.py、timeline.py、score.py、Sculta资产及 Manim SVG 解析模块，不重新实现数学引擎。
- 使用真实 Sculta GLB（SHA256 ab27c5dc1c487249b2827723bb8d1b5e35657cdce0afb44f879beb327f42ef99）和 VTK/EGL 重新渲染完整 [0,45) 秒。运行时轴11段、0–4维拓扑计数、2700有限投影采样和首尾数学几何闭合测试全部通过；4条公式重新通过 pdfLaTeX 编译且日志无 Missing character。输出1350帧，其中877次不同场景实际渲染，其余为静态场景帧复用。
- 独立无损 geometry.mkv（FFV1/BGRA）540×960/30fps、45秒、52,672,802字节，SHA256 141dbddc2050df3bdd0598799b1c5c5526e835ca69bec5b434799a32e9d14e3c。qa_alpha 解码全部1350帧通过，完整非零 Alpha 轮廓均在 x=43–432、y=278–655 内，零越界；各帧包围盒 [xmin,xmax,ymin,ymax] 跨帧最小 [89,320,348,561]、最大 [154,385,417,630]，与渲染报告吻合。当前二值Alpha，无抗锯齿透明边缘；全片不再使用压缩视频抠图。
- 新增 engine/alpha_composite.py：检查输入通道哈希与完整时轴，逐帧直接使用 RGBA 原生前景合成独立背景和从前景派生的柔光，复用 M1.5 实际 Manim 0.19.0 ZIP 内4个 SVG，经 TeX 源精确匹配；同步淡入淡出（F04跨两个镜头连续显示）与原创 PCM 音轨重新合成。SVG 文件哈希沿用 M1.5 记录，不冒充此次本地 Manim 运行。文字和公式图层边界断言通过，11张关键帧已抽检。
- 完整有声 preview.mp4（renders/EP001_alpha_composite）：540×960/30fps、1350帧、45.000秒、H264/yuv420p、AAC 48kHz双声道，4,512,881字节，SHA256 f7f7c7916f498c2cf6e1affd632186db520533d211ae139aaaa4dd3a9006bbbb。qa_story 实际解码通过；限定亮像素几何带横向越界0帧，包围盒跨帧最小[88,325,345,564]、最大[150,386,413,631]；-15.05 LUFS-I、-2.66 dBTP。完整 Alpha 审计针对独立几何，亮像素审计针对最终合成，不等价于全部画面或物理真机验收。
- 新模块源码 Git blob 3830339ffaa6181bb138658cd1a81d3fce20f043，已回读与本地实测一致。上一轮720p视频仍保留为独立版本；本轮540p旨在验证全长独立通道，不宣称是分辨率升级。
- 云端 [49572399900](https://github.com/jackxiang0329-source/ruoshui-math-visualization/actions/runs/49572399900) Manim 任务已成功；Blender任务最后观测仍在执行，未确认 Cycles 静帧成功。此前 Sculta 严格导出和 Blender 导入检查通过证据保持有效。
- 视觉检查：几何轮廓和低维对象清楚，仍存在留白较多、固定硬切、构图偏技术示意、长公式较小、缺连续生长及艺术层次等缺陷。当前仍非正式电影级成片；物理手机、原生4K60、正式90分评审和发布均 NOT_RUN。正式标杆0/5，百集0/100；不降低正式标准。视频本地交付，Git保存源码和证据。


## M1.8 Blender 第三轮实际复验及画面缺陷（2026-12-15）

[49572399900](https://github.com/jackxiang0329-source/ruoshui-math-visualization/actions/runs/49572399900) 两任务均实际 success。Sculta 0.4.7严格导出日志 WT=ok NM=0 B=0；Blender 4.0.2导入 1 mesh、extent=[1,1,1]、center=[0,0,0]，独立 Cycles 32样本无降噪静帧完成，361场景数学测试通过。Manim 0.19.0独立公式渲染通过。下载 artifact 16897938209 并解包检查真实文件：540×960 RGBA still.png（SHA256 98908994da35c1700aadcd9e180e2aac7f67bf68ae78cd71cb501abbc1b4d55f），scene.blend（SHA256 a2ee2bf604eb0264c6f378d548a618d163f877362de72c291db3a3b8760d3845）。静帧使用 Blender 自身生成球节点，Sculta导入属于独立验证，不声称该静帧节点来自Sculta。真实静帧左侧棱线截断、明显采样噪点，渲染技术PASS，构图FAIL，非正式成片；日志末尾有少量未释放内存警告，任务退出成功。提交 beebc37d31e1bd48c512ee76388e89a2f6661661 新增正交相机投影范围拟合，基于 Blender world_to_camera_view 检查膨胀顶点包围盒再逐帧设置尺度，尚未观察运行结果；不声称修复已实测。完整Blender动画/原生4K60/真机均待验收。


## M1.9 Blender 构图修复真实复验（2026-12-15）

云端 [49579358895](https://github.com/jackxiang0329-source/ruoshui-math-visualization/actions/runs/49579358895) 的 sculta-blender 任务实际成功，Sculta导出导入、Cycles静帧两步骤均success。下载并解包 artifact 16901435309，实际静帧540×960 RGBA：SHA256 b417265ab37d375e2c9e1af3e355a4f895034f55497e13008e36867324c5d522；scene.blend SHA256 bb6d2aaeb61baf2cc1166909df0558e5f93503cf97f900b1097cffadaafdde4f。视觉复核：先前左侧裁切消除，几何完整；全图 max(RGB)>75 的亮像素范围 x97–378、y326–633，17116像素，处于安全区（仅亮像素检测，非全几何遮罩）。正交相机代码运行成功，361场景数学断言通过。仍有明显32样本无OIDN颗粒、留白较多，电影级材质、运动帧实际渲染、Sculta资产实际进入Blender动态画面及4K60未验收。不得将独立静帧等同全片。Manim独立动画步骤亦success；本轮只核验Blender静帧产物。正式标杆计数不变。


## M2.6 原生1080p60及4K60局部通道与正式Blender集成入口

基线 main 2bb93056aaf9040f442cbccc18db6dac239e8e66。五部全长工程预览已齐备，本轮集中EP001；会话Linux容器未安装Blender、Manim、Sculta CLI，未操作用户电脑。实际本地渲染使用既有Sculta 0.4.7 GLB（SHA256 ab27c5dc1c487249b2827723bb8d1b5e35657cdce0afb44f879beb327f42ef99）、VTK/EGL、pdfLaTeX和FFmpeg，不冒充本地Blender。每次真实重新运行11镜头、5维拓扑计数、2700有限样本与几何闭合断言；四条公式重新实际编译，局部画面展示F04。
- 原生1080×1920/60fps，原时轴[25,26)秒，60次不同数学状态实际渲染；非放大或插帧。FFV1/BGRA 7,193,393字节，SHA256 b185f8b713e8391d8d45931edb91836cba33b07f4664351db2280f4db71886f8；H264/yuv420p无声MP4 346,877字节，SHA256 cb6ba376e78c3a8cbeb5ceda3e101ddd75e34ee9c770f36a4c11e2293cd29fd5。ffprobe 1.000秒60帧，qa_alpha完整透明轮廓审计及MP4解码通过；Alpha包围盒跨帧最小[178,771,698,1223]、最大[178,772,734,1259]，零越界。实际源码blob alpha_pass.py b16afc99b8ee418faa600e789cb86d85a5462f6e；qa_alpha.py 8b94b0a7216be676b9671fd1cde874c4b2a71036。静帧视觉检查清楚但材质偏工程演示。
- 原生4K60首次失败：同时启动VTK与两路编码器，FFV1退出-9、BrokenPipeError，cgroup memory.max=4294967296、oom_kill=1；wall 28.15秒。失败媒体未作为交付、无成功report。修复：4K单独临时原始帧文件、空间预检、关闭并行编码、顺序单线程编码、成功后清理临时文件；背景坐标使用稀疏网格以减少内存。源码blob 24693711dc945dbacba6d4770e9290752c982841，与GitHub回读一致。对更长4K片段须分段；一次1秒两路RGBA原始暂存共3,981,312,000字节。
- 修复后实际原生2160×3840/60fps，[25,26)秒60次独立场景渲染，程序报告36.28秒（含数学、编译、渲染、编码），外部time wall 38.59秒、峰值RSS 2,385,936 KiB（单进程统计，不是全系统内存峰值）；cgroup oom_kill无新增。FFV1/BGRA geometry.mkv 19,752,776字节 SHA256 f5d9dbbc8cd17641af91fba6dd4b6f8fad5bc892f275545d5dfc379058c27819；H264/yuv420p无声 preview.mp4 752,629字节 SHA256 613f9aeb298d29643e3365d3ccfd54ad9b9a55d946465946cd8a8649a4fa2ec5。ffprobe实际4K60、1.000秒、60帧；qa_alpha完整解码60帧、二值Alpha透明角点及非空轮廓、包围盒与原始报告一致，跨帧最小[356,1544,1397,2447]、最大[356,1544,1468,2519]，零越界；MP4全片解码通过。该片段是原生4K60局部技术证据，不是45秒正式母版；不含音轨，尚无独立Manim同轴、正式线性色彩管理、抗锯齿透明边缘、全图层审计及手机实测。
- Blender扩展复用原有 blender_scene.py：实际GLB导入并验证单位尺度与中心，所有16个节点共享导入mesh；可用45秒统一时间轴、逐帧可见节点与棱、坐标回读断言、透明RGBA、样本帧输出。新增工作流[49585974932](https://github.com/jackxiang0329-source/ruoshui-math-visualization/actions/runs/49585974932)计划执行9个原生1080p/60时间网格的实际静帧样本（1,181,271,361,451,541,1501,1561,2700）；不是连续运动视频。源码/工作流已提交，最后观测尚未取得运行结果。此前独立Blender静帧通过不代表该扩展通过。
- 当前EP001仍PREVIEW_RENDERED；正式样片0/5，百集0/100。4K局部通过不替代整集母版或艺术评分。实际视频、无损通道及报告本地交付，普通Git仅保存源码和记录。


## M2.7 Blender 真实Sculta共享网格九帧复验

基于 main ee39e58542b735f04d64c8e7f11a0694a6217aa4。云端 [49585974932](https://github.com/jackxiang0329-source/ruoshui-math-visualization/actions/runs/49585974932) 两任务均实际success；下载 artifact 16902209666 并核验9张PNG。Sculta GLB哈希 ab27c5dc1c487249b2827723bb8d1b5e35657cdce0afb44f879beb327f42ef99，实际Blender导入482顶点960三角面，尺度[1,1,1]、场景直径0.132，16节点共享该网格。实际坐标与显隐回读断言通过，9帧对应0、3、4.5、6、7.5、9、25、26、44.9833秒，维度节点/棱计数通过。逐张核对报告SHA256、1080×1920 RGBA像素及非零Alpha范围；九帧均在默认安全区，范围合并x156–843、y652–1273。场景工程SHA256 02aa0e7594fff1b83ef50837aba7a6c9894b95c5e38c096b771415d274810a9d。32样本无降噪实际每帧4.86–9.91秒；视觉抽检几何无裁切，但点/线过小、材质颗粒、画面留白仍需调整。此工程仅键入9个样本帧，不能当作2700帧连续动画，不是正式母版。Manim独立公式任务成功，不代表本集完整动态同轴合成。


### M2.7 本地全长原生1080p60

本轮实际复用真实Sculta GLB、原有alpha_pass.py（blob 24693711dc945dbacba6d4770e9290752c982841）和统一45秒时间轴，执行原生1080×1920/60fps共2700帧，1747次独立场景渲染，其余静态镜头复用；无放大、插帧。运行176.05秒（含公式编译及两路编码）。四条真实pdfLaTeX重新编译；11镜头、5维度计数、2700有限样本及首尾几何闭合断言通过。无损FFV1/BGRA几何 SHA256 2dba70e1e3c547680fdf3706c47443fd3b47c3113bbd169e7fb6b19e6ae26d89，基础无声H264 SHA256 d90e8afcaf6e0752be3871ed9aa0b1c783c7d671d2ce20678e21836f36b8bc0d。qa_alpha实际解码完整2700帧并检查二值Alpha，全部几何安全区通过；包围盒跨帧最小[178,641,696,1123]、最大[308,772,835,1262]。原生几何报告与解码结果一致；并非最终压缩画面全部图层的安全区证明。

基础有声版将上述无声H264无重编码复制视频流，加入score.py真实生成的45秒原创音轨（10.4dB增益、AAC 192k），实际输出 renders/EP001_native1080_delivery/preview.mp4，8,991,501字节，SHA256 a2a5e15449e33dfd1d94f78e9d01f693f1f9bd874327fffc499a9b6f53ee72b4。ffprobe 1080×1920/60fps/2700帧/45.000秒、H264、AAC 48kHz双声道；ffmpeg -xerror实际全片解码成功，-15.05 LUFS-I、-2.66 dBTP。11张真实分镜截图可见完整公式和几何；仍是VTK工程材质、固定构图及硬切，不冒充正式电影级Blender成片。原生4K60仅有此前局部技术样本，物理手机、正式艺术及发布未验收。本轮补齐独立 math.md 和 publish.md，状态仍 PREVIEW_RENDERED。


### M2.7 全长 Manim SVG 高清精修版实际验收

在同一原生1080p60透明几何通道上执行扩展后的alpha_composite.py，使用真实Manim 0.19.0产物ZIP中4条SVG与原TeX精确匹配，按高清规格重新栅格化、同时间轴淡入淡出，原生前景派生辉光、独立背景、原创音轨。非直接放大旧视频；本轮未重新运行本地Manim或Blender全片。输出 renders/EP001_native1080_composite/preview.mp4，9,140,005字节，SHA256 5dd6d6018880317b131c182342525b40cd416b7ffeb956824b6cc215a09f8bf8。ffprobe 实测1080×1920/60fps/2700帧/45.000秒，H264/yuv420p、AAC 48kHz双声道；编码设置BT709标记，尚未独立验证实际色彩变换及显示一致性。qa_story完整解码、2700帧限定几何亮像素横向越界0；包围盒跨帧最小[176,650,691,1127]、最大[299,775,825,1264]，响度-15.05 LUFS-I、真峰值-2.66 dBTP。11张分镜及360×640缩放模拟截图已视觉检查，未发现明显裁切；计数公式、部分字幕偏小，几何仍偏教学示意，物理手机与正式艺术评分 NOT_RUN。源码实测与Git blob一致：alpha_composite.py c1b557793313a99f870c32099965b278df2b9c78；cinematic_composite.py f5bbdff2eb734184fe93cc18685f1f26f3c76d46；qa_story.py 51e130bf52dcafffdd70db06489518e48d0b0fa5。原始Manim ZIP SHA256 be85f0d4a3cbc83b58999a08685be0755ecdb59239a0bb11e966818d25c09089，四SVG哈希同M1.5。全长1080p60工程预览实测通过，未通过正式母版、真机、艺术终审，正式标杆0/5，百集0/100。


## M2.8 移动端排版与可恢复原生分段生产

本轮完整45秒1080×1920/60fps有声版复用上一轮已经实际渲染的2700帧原生VTK/Sculta透明几何，重新合成全部2700帧。F02从公式真源拆为两行gathered，实际pdfLaTeX编译通过（无Missing character）；其余三条沿用真实Manim SVG，原四条源仍精确匹配。F02移动排版PNG SHA256 8f06f81800e13a0f9b965dabc612927307296fb9b28f5f1e89e7090fe3f4730d；四个显示遮罩宽高分别730×150、428×166、730×105、730×145像素。44组文字边界合并x146–807、y244–1484；同一图层且解码像素完全相同的881帧复用合成结果，不进行插帧。实际输出 renders/EP001_mobile_hd/preview.mp4，8,955,370字节，SHA256 c4793ac8b3835709d6ff620e38e13a99d11899ec18261bdbe9464497167d4d9d。ffprobe 45.000秒、2700帧；qa_story实际完整解码、限定亮像素区域横向越界0帧；包围盒跨帧最小[175,653,688,1129]、最大[296,775,823,1269]；-15.05 LUFS-I、-2.66 dBTP。11张实际关键帧及360×640计数公式前后对照已检查。非真机、非正式艺术验收。源blob alpha_composite.py f9890959b13483c64e35f493412a71de7ea348fb。

原时轴25–27秒，两个此前实际独立渲染的原生2160×3840/60fps片段各60帧，经join_alpha.py实际无重编码拼接。120帧FFV1/BGRA和H264/yuv420p解码像素哈希序列分别完全匹配对应原始分段顺序；完整Alpha复验通过，零越界。合并geometry.mkv 37,707,923字节 SHA256 061c6515e9f27e2155439e7ee372d143126a0090fb90f42be024cf7ca02f674e；preview.mp4 1,425,760字节 SHA256 c089db5b48167c8f7dc2269f2da3f695caa4d79daed62ef8e5676b1cf790f7ad。几何/预览解码序列SHA256分别55ab6767e8f626ec79a4067b92a31b8ed6ebc7d57f08e835c82b9edb460dbf6e、e3b836012c5f552359aecd2e999c30018d0cb3172279bfdf95cc04147bbf671d。不是全片母版。

render_chunks.py 锁定源文件、工具版本、字体及真实GLB哈希，原子写入任务和验收凭据。实际以1080p60的25–27秒两个分段首次运行：rendered_chunks=2、reused_chunks=0；再次运行：rendered_chunks=0、reused_chunks=2，两次完整拼接和Alpha审计通过，拒绝缺段、重叠、错序、不完整与错误任务凭据。完整45秒4K60计划仅生成job.json（45个1秒分段、2700帧，SHA256 f3aff61564a0aef07cebe4b055114d577a6f8d74162ebd87deb17b3a23ca7141），未实际渲染45段。源码实测blob join_alpha.py 3840ee52c0d46feccfebb51d891661014619d0d5、render_chunks.py b7febc2fac28809fce1e4f3164991fec3f8d9d07。

新增qa_blender_frames.py（blob 3eae12ada3ad5ecb2537800285a716a06f1354cf）在既有9张真实Blender 1080p RGBA图片上实际通过，核验资产、PNG哈希、坐标记录、拓扑、画幅与安全区；8种不同RGBA像素，非连续动画。新增独立连续运动CI [49590951519](https://github.com/jackxiang0329-source/ruoshui-math-visualization/actions/runs/49590951519)，工具安装与Sculta导出导入已通过，540p30的25–28秒90帧正在实际渲染，未取得连续视频验收结果。仍不宣称完整Blender/Manim联合成片。正式0/5、百集0/100。


## M2.9 真实Sculta→Blender连续运动复验

基线 main 1a4753124267076494a138dcfa2b59e36bcfd55e。云端 [49590951519](https://github.com/jackxiang0329-source/ruoshui-math-visualization/actions/runs/49590951519) 实际 success，下载 artifact 16905775683（44,736,190字节）。使用真实Sculta GLB（SHA256 ab27c5dc1c487249b2827723bb8d1b5e35657cdce0afb44f879beb327f42ef99）和既有Blender共享网格及数学时轴，原时轴25–28秒，540×960/30fps、连续751–840帧，共90张RGBA，32样本无降噪。实际每帧2.05–2.86秒，总渲染214.665秒（不含安装等）。云端坐标回读、拓扑、PNG哈希、非零Alpha安全区及FFV1逐帧像素一致性均通过，90张RGBA全部不同；联合Alpha bbox（Pillow右下排他）[64,301,424,640]。render-report.json SHA256 5706744c5cf0a9360317641deb89b59104de7def7770f86a2e25d9918462e063，scene.blend SHA256 820b0a4253bfa94993b378f3434c514d004bdccbc1f63346c2cd3138444cb4f2，云端 motion.mkv SHA256 c7f841bfce62c12d13ac3a526cb7a9f2af7e1260bd0ea6d1b93b7b56440e3749。本地独立重新执行 qa_blender_frames 通过，重编码容器SHA256 11c069e15d99af56faa06bf8e442d6cb83104f4c33a504e117950fb94a85ed11（像素序列仍与原PNG一致；保留云端原件motion-cloud.mkv），另生成三秒深色背景无声H264检查版并解码通过。实际6张分镜检查可辨识，仍有细棱及低采样噪声；无正式公式、音轨或全长高分辨率Blender母版，非艺术终审。旧九帧抽样与本次连续运动分别登记。


### M2.9 连续坐标展开与原生全长几何

本轮本地实际使用原生1080×1920/60fps，重新渲染0–45秒完整2700帧，不使用旧视频放大、插帧或转场伪造。四次逐维生长取4.5、6、7.5、9秒起点，各0.8秒，按smoothstep在新坐标方向真实展开；196个数学样本检查旧面/终面一致、可见顶点计数、有限投影、非零可见棱、单调进度。原11镜头、2700有限数学样本与几何闭合检查通过。实际1939次独立场景渲染、761帧静态复用（较上一版增加192次独立状态），报告耗时187.50秒。四条真实pdfLaTeX重新编译，日志无Missing character。真实Sculta GLB哈希沿用上文；完整FFV1/BGRA geometry.mkv 277,566,357字节 SHA256 ebfd70674db59ac3b729e3444e12cf70fdd7b3ac9b6172bca5cfc666bfb5d729；基础无声preview.mp4 8,192,571字节 SHA256 ecb33c1799d3b300a966bf1f48d2d21314e47b6e6e82835e09fc54dd407e64aa。qa_alpha 实际2700帧完整透明轮廓解码检查通过，跨帧bbox最小[178,641,696,1123]、最大[308,772,835,1262]，零越界；MP4完整解码通过。基础预览是工程几何检查，最终合成才按新版字幕及F01延后出现的规则排版。源码blob construction.py 9520597f8d8601979de1dd9e646eac0295e68c80、alpha_pass.py a1dc0f5887a2ed26b93880a49f01ef985986e254，与本地实测一致。

4K分段任务同步新增growth配置及construction.py哈希锁定，join_alpha拒绝混合展开模式。本轮实际生成45个1秒/2700帧全长4K60增长任务job.json，SHA256 7082a5c6c504af4fd5353c2b1c2a125051a127cd5e38f744a3a2fc7d973e41be；混合模式拒绝和同模式通过测试成功。新版任务尚未完成整集4K渲染，未重新进行新版全流程断点渲染复验。对应源码join_alpha.py dd839f89078a29e1a143c7730add9aa5711dd94b、render_chunks.py 2a77683776f28ff8c0e9e8de2579f95db331ba7b，与本地测试一致。


### M2.9 完整45秒高清连续构造合成与媒体复验

实际完整有声版 renders/EP001_growth_composite/preview.mp4，9,307,724字节，SHA256 97fbd8de4484fba4e8ce970b809b30ecbfd4e98f0e8eb1f5d280667d381d4f93。原生1080×1920/60fps、45.000秒、2700帧，真实Sculta/VTK几何、Manim SVG及重新编译的F02两行布局、原配乐；四维定义F01延迟至9.8秒后淡入，增长字幕标明目标维度，44组文字边界检查，687帧相同合成结果复用。11张全片关键帧及12张连续展开图实际检查；360×640手机尺寸模拟，不是真机。

第一次 qa_story 已完成FFmpeg全片解码，但后续VideoCapture读取末段出现partial file并导致断言失败，不能计为通过。重新核对原文件与编码报告大小及SHA256完全一致；独立同哈希副本用修订的严格FFmpeg RGB裁切逐帧审计实际通过，解码器退出0、2700帧、限定亮像素区域横向越界0，跨帧bbox最小[175,653,688,1129]、最大[296,775,823,1269]，响度-15.05 LUFS-I，真峰值-2.66 dBTP。未断言第一次读取异常的具体根因。qa_story现要求明确退出码与精确帧数，不依赖VideoCapture提前False；源码blob a82eb4709f9aa4e1acd38dd5ef851b1a8bcfd2ab。合成源码blob b7015e252b784d464dd4fba6480f89a1368e188c。均与本地实际执行一致。独立真实Blender运动90帧通过，本集全长仍为VTK工程预览，完整4K60母版、正式电影级艺术、物理手机与90分验收均未完成，不进入M3。


## M2.10 首批全长任务的原生4K60分段及正式Blender生长集成

基线 main 2fdaee5613097d5db38509a0a9f3b678c7368a60。沿用真实Sculta GLB、VTK/EGL本地渲染、旧数学时间轴及连续构造源码；不声称本地Blender。全长任务0–45秒、45个1秒分段、2700帧，job SHA256 1e91a6218293138523adad88cfb8f1122dae4ced4100a3251e268fdabad8c1cf。本轮新增 --chunk-range，在同一完整任务锁内选择半开分段索引，不修改完整任务区间；缺段时只记录PARTIAL_CHUNKS_VERIFIED，不生成全长拼接产物。实测 --chunk-range 3 10 完成3–10秒7个原生2160×3840/60fps分段；每段实际重新编译四条TeX、执行2700时间轴/196构造样本断言，完整60帧Alpha及H264解码通过。合计420帧、199次独立三维渲染、221帧同一静态状态复用，报告耗时合计197.04秒（含各段编译、渲染、编码，不含外部审计、拼接与合成）。几何分段文件大小合计68,332,630字节。第二次同参数运行实际 rendered_chunks=0、reused_chunks=7、missing_intervals=38，七段验收凭据和实际媒体SHA256复核一致。任务与凭据压缩包 SHA256 5395e0f2aa16ce7c25f78e860e2b75e8d0d1eb09e6aca631b699339d76d88765。逐段媒体哈希见manifest.json。全长仍差38段，非正式母版。

额外全2700个增长时间样本实测全部有限、可见顶点与棱拓扑一致、可见投影棱非零，最短采样可见投影棱约0.00071203（数学离散检测，不是显示像素或连续最小值）。新版Blender引擎接入相同construction(t)，逐帧记录并回读growth_progress、坐标、可见拓扑及保守相机投影边界；可选cinematic-camera按投影包围盒中心调整相机、小对象从0.72正交尺度开始适配并加粗棱管，固定AgX视图，正式效果待实际复核。旧九帧真实PNG兼容审计实测通过。独立[新版Blender生长任务49595565240](https://github.com/jackxiang0329-source/ruoshui-math-visualization/actions/runs/49595565240) 四组原生1080p60/64样本、各49个连续状态，当前尚未取得新版实际运行产物，不声称通过。此前实际连续90帧Blender仍独立有效。源码：render_chunks.py 680f8deee2d5622978824f9ab5864ccf3153e5c7，blender_scene.py 47c5bb85cfd04b100c83243ada02f105a63fd6d5，qa_blender_frames.py 1f0835bffdb9ac8a9e2a6f6ec138a78333bada3a。正式标杆0/5、百集0/100。


### M2.10 4K连续构造片段实际合成与质检

七段经join_alpha实际无重编码拼接，FFV1/BGRA与H264/yuv420p各420帧解码像素序列完全一致，序列SHA256分别31bc88494b699d7db8f054027645e3a3ee9d83e7011c2bc11e7a5b478e192161、3f4391f9c2277a8155c2983d84b94ff34a13587b7dc7cca257c5afe2706e2a3d。拼接无损几何68,328,858字节SHA256 ee39d0ebe5a06604a93a46f900ea898f2735f183154797bfda47214cb110dc2d；无声H264 1,719,848字节SHA256 170ea3907dfd75cd4405fe4497ebeb2b4fa2ada421be6feac1fc87ce255933e6。拼接后的独立qa_alpha全420帧再次通过，bbox最小[363,1283,1392,2246]、最大[617,1537,1670,2524]，零越界。

扩展现有alpha_composite及qa_story到2160宽、明确原时轴区间和精确帧数，保留全片审计原要求。4K按单线程编码、原生4K透明几何与真实Manim SVG重新栅格化合成，原创音轨从全局3秒处截取7秒。四SVG与TeX源精确匹配，F02两行布局也实际重新编译（本区间仅F01在9.8秒后开始淡入，未完整展示，不能验收公式停留时长）。20组文字边界通过；210帧完全相同的合成结果复用。实际7.000秒2160×3840/60fps/420帧H264有声MP4、AAC48kHz双声道，1,770,635字节SHA256 399df540feec0cbf37d65d67b0e10df6611afd5eef5101d4f70794800e2dbc62；qa_story严格完整媒体解码及限定亮像素区域审计通过，横向越界0，bbox最小[352,1308,1378,2257]、最大[592,1547,1647,2528]，响度-15.06 LUFS-I、真峰值-3.70 dBTP（仅片段）。17张实际关键帧检查，构造可辨，仍有细棱、留白、教学示意感。此原生4K有声片段来自VTK而不是Blender，正式色彩一致性、物理手机、全长45秒母版及艺术90分未执行。实测源码blob alpha_composite.py fe3ed171bc83653a5fdef78c34344ba11d3a308b、qa_story.py 8492cd9d1a37e6b27a07973cb03c6a21106abe6a。


## M2.11 Blender 生长归档复验、13秒连续合成及4K静态区间扩展

基线 main bde9207dae170c5cf891cb02e96081a82225bc0a。云端[四组任务49595565240](https://github.com/jackxiang0329-source/ruoshui-math-visualization/actions/runs/49595565240) 全部success。实际下载四个归档16908551338、16906673382、16908543385、16907179869，本地独立核对原render-report、原PNG哈希、真实Sculta资产、196个时间点数学坐标进度和可见拓扑、原生1080p60 RGBA画幅及安全区、原无损视频哈希与全部PNG解码像素，196帧（每组49帧）全部通过，每组49个不同RGBA。64样本Cycles实际渲染时间合计2243.92秒（四任务渲染时间之和，不是墙钟时间）；具体归档及工程哈希见清单。12张原始画面抽查，金属质感及低维对象构图改善，仍未完成全长动态及艺术终审。
复用四组真实Blender原件，原时间轴3–16秒原生1080×1920/60fps、780帧连续FFV1透明几何，其中196个来源渲染帧、584个相同数学状态静态停留复用。每帧验证可见坐标、顶点集合与相机相位一致；解码像素与来源PNG逐帧匹配。联合Alpha范围（右下排他）[111,643,839,1277]。无损几何452,760,279字节SHA256 e69b4b3b0426f5a942dba157707a3080647a7492a8e1e91515b85a7185044dee。扩展公共合成器支持Blender直通Alpha及既有VTK二值Alpha，保持原配乐、真实Manim SVG及重新pdfLaTeX编译两行F02。实际13.000秒、780帧H264/AAC48kHz双声道有声预览，1,441,148字节SHA256 a2a15e28191e74ed6f3e60f735be2a78c49c5c9803400ac355b9062836ef7b5e；508帧完全相同的合成结果缓存，四条公式资产匹配、实际显示F01和F02，24组文字边界。严格解码780帧及限定亮像素横向安全区通过，bbox跨帧最小[106,591,634,1073]、最大[360,845,842,1286]，-14.82 LUFS-I、-3.56 dBTP，18张关键帧检查。使用真实Manim公式SVG而非Manim视频；非全长Blender/4K/真机终审，色彩变换未独立验证。
原4K 3–10秒拼接媒体及凭据哈希仍一致，但本会话未恢复原7个独立分段媒体，不能伪造原断点复用。10–16秒坐标和相机相位不变，实际用9.983333秒原生4K几何终帧无缩放生成360帧无损通道，数学状态及所有解码RGBA与源帧逐字节一致（MD5 662b4866df5a832b8047bfdb19f0948b）。三组反例拒绝（生长状态、跨旋转、另一生长源）；Alpha范围[433,1466,1392,2524]，无损95,921,758字节SHA256 6de900dc1377a73d3bd6f0fee1984966874763d88ba8222ebd3f7d1c7e3a53d1。本轮新增360帧均为静态复用，非360次独立渲染；4K几何覆盖3–16秒共780帧/13秒，剩余32秒。原全长45分段任务仍只有7段独立验收记录；新静态区间是独立证据，不修改或伪造原分段凭据。13秒4K拼接及新增6秒4K有声合成NOT_RUN（4K有声仍为此前7秒）。源码blob audit_growth_archive.py 957239c3b49bdae441cdeb3e36023510674af854、blender_growth_pass.py 2f89d90c00070bf3dae29c1df1845e6918c5e210、static_hold.py 5cbdf80db6b87657a51792fc4508b8b00c30bc2b、alpha_composite.py a02f929818a83685ab8e7ca066a4b23ae06f309d。实际本地源码哈希一致。物理手机、完整母版及90分正式终审均未执行，正式0/5、0/100，保持M2。


## M2.12 全长混合高清预览与原生4K覆盖扩大

基线 main 20d1a0efb022c2dd069b29fac6429fda6949b6c9。实际核对已验收V0.9全长1080p60和M2.11 Blender 13秒有声版源SHA256，无重复三维渲染，将原时轴0–3秒VTK、3–16秒Blender、16–45秒VTK依次在精确帧区间180/780/1740帧替换并重新H264编码；没有插帧或分辨率放大。编码前2700帧YUV420P MD5序列与解码源切片逐一一致，序列SHA256 22268047536cbf29e7296afe26a08bf77d240f46f4889a3062938cb9aae9e281；原完整AAC音轨直接复制，前后解码PCM SHA256 27d319f33c45f3489150149db5c42314854e45468d0b7cc9caade3a484c7aace一致。实际45秒1080×1920/60fps H264/AAC 48kHz双声道，文件10,112,826字节SHA256 990f1a53ce2df656f8bace68749a882f8104c078be450fcad6cb3618e91e7c4b。qa_story完整2700帧媒体解码通过、限定亮像素横向越界0，bbox最小[107,592,634,1073]、最大[360,845,842,1287]，-15.05 LUFS-I、-2.66 dBTP。12张成片关键帧检查，Blender段金属质感较好，0/16秒处不同后端的材质及棱线差异仍明显，非全长Blender或正式艺术终审。新增splice_preview.py blob 46a85d6f76ac16ff42ffe65b68a6ee4cb78d8a17；缺段、重叠两反例拒绝。

原生4K 3–10秒拼接媒体及10–16秒静态扩展原件均复核SHA256。扩展join_alpha几何独立拼接及已可信解码序列凭据模式，禁止混合Alpha语义；第一次全量重复输入解码在验证前420帧后主动停止，未计为完整通过；优化版仍完整解码输出全部780帧，用已提交前420帧BGRA序列SHA256与后360帧经已验收源RGBA转换BGRA所得序列SHA256逐区间验证（分别31bc88494b699d7db8f054027645e3a3ee9d83e7011c2bc11e7a5b478e192161、2e61a987d2219612b58af252d68962513a3a1b5e318484c3cfa7a785503833b9）。实际13秒2160×3840/60fps FFV1/BGRA无重编码拼接164,249,988字节SHA256 042c05dd101538aeb6792b80126e2f7ea2a15156bd7187449b95ad97fb1c405d，整段780帧解码序列SHA256 075a2af80d7f5d02341cf8eb2a8ff5496f252c52db89e57178610951e903c5d3；原199个独立场景、581个静态复用帧保持不变。实际通过缺段、重叠、混合构造模式、Alpha语义和规格五组拒绝测试。优化版join_alpha.py blob 26aa7d5df0e522c8dd1460507b712a8a34b47954。可信凭据必须来自独立既有审计，不得将任意未验收声明冒作可信哈希。

新增原生几何独立输出（alpha_pass.py blob 8ad3a4b678267b477fb7dd4f25ebb1710adbe242）与独立媒体哈希、规格和透明轮廓解码验收（qa_alpha.py blob 4d7a1908601127b6fb1387499592973d120ea4ac）。沿用实际Sculta GLB及VTK/EGL，纯几何模式只暂存一路RGBA，不重复生成静音文字预览；公式留给正式合成。原生4K60开场0–3秒180个不同状态独立渲染，程序133.16秒，FFV1/BGRA 54,235,030字节SHA256 6aaec091163846596189895aa1c5c2e7c677f4467ab7e45fe1df2de50125f3de，bbox跨帧最小[355,1465,1391,2498]、最大[435,1544,1418,2525]。结尾42–45秒180帧（1次独立场景、179帧同状态复用），程序101.87秒，61,924,094字节SHA256 380390f1630c4d190bdd42c754257323794bf4b45b33ad4bb6b10d173bb84689，bbox[356,1544,1418,2498]。两段独立完整Alpha解码各180帧，零越界；两次程序实际2700时间轴、196构造回归均通过；当前原生4K几何覆盖0–16秒与42–45秒，合计19秒1140帧，剩余16–42秒26秒1560帧。未把原七段独立媒体任务伪造为已恢复，本轮新素材为独立验收证据；旧源码锁任务不可直接改写，先前合格素材通过哈希和来源链保留。未执行新全长Blender、正式4K母版、真机与90分评分。正式0/5、0/100。


## M2.13 修复13秒原生4K有声合成与低内存失败恢复

基线 main 014a1dd102c1e02a734378d87ba66ebbf95c0c05。核对上一轮3–16秒无损几何及开场、结尾媒体SHA256全部一致。上轮未验收的4K有声文件实际ffprobe仅643个视频帧，日志显示Matroska源读取在127750262字节处提前结束，AssertionError退出1；尽管容器标称时长13秒，不能通过。此次源文件SHA256仍正确，不推断该瞬时读取异常的确切根因。新合成器可暂存并校验源文件、仅传输已审计前景范围、检查精确帧数及音轨时长、重新核对源散列，先写pending MP4，成功才原子替换正式预览及清单；失败清理pending文件。并非删除以前成功产物或将有损视频冒作母版。

实际重新合成3–16秒13.000秒、2160×3840/60fps、780帧，H264/yuv420p、AAC 48kHz双声道，2,594,106字节SHA256 a39e4d8e59877262bf446d5524059c3889bd5db883958455157e08af8c028a13。源几何SHA256 042c05dd101538aeb6792b80126e2f7ea2a15156bd7187449b95ad97fb1c405d；原Manim ZIP SHA256 be85f0d4a3cbc83b58999a08685be0755ecdb59239a0bb11e966818d25c09089；四SVG真源匹配，F02两行真实pdfLaTeX编译通过，实际画面使用F01/F02，24组文字边界、508帧相同合成状态缓存、18张实际关键帧（8张联系表抽查）。前景传输裁切[0,1112,2160,2624]仅在可信全Alpha范围内执行，输出完整4K画幅，不缩放旧视频。qa_story严格完整解码780帧、限定亮像素区域横向越界0；bbox跨帧最小[352,1308,1378,2257]、最大[592,1547,1647,2528]；响度-14.82 LUFS-I，真峰值-3.56 dBTP。合成源码实际blob 4043a4d3ff4c1df88ad29436902853dc84265ed7；原qa_story blob 8492cd9d1a37e6b27a07973cb03c6a21106abe6a。当前13秒原生4K有声片段工程验收通过，仍为VTK/真实Sculta资产和实际公式合成，非全长Blender或正式母版；物理手机、艺术终审未执行。


### M2.13 16–20秒原生4K运动段真实渲染及失败恢复

首轮实际执行240个独立状态，渲染完成后因与13秒合成同时运行，FFV1编码进程被SIGKILL，cgroup oom_kill增1；临时原始帧被自动删除，零字节输出不计成品。新增持久原始帧模式后第二次渲染240帧，写满7,962,624,000字节RGBA，但检查点写入时 main 内部同名sha函数遮蔽全局sha，UnboundLocalError，原始数据仍保留。未伪造成功凭据：独立逐帧读取240张完整RGBA，实际检查全部非空二值Alpha、几何安全区、240个不同RGBA散列、源资产、2700时间样本及196构造样本断言；据实际字节恢复原始帧凭据，SHA256 ea3172198d41ee523abd69c3d07f7dda242a53dfa2bbeea4ade1911242121974，原始RGBA SHA256 49a8b028a934960f22124e8527ec4c52e69b761152fcff5c017e99dba3ef6ad5。合成任务完成后，原样本代码锁下串行resume-encode实际成功，未第三次重绘。FFV1/BGRA 2160×3840/60fps，4.000秒240帧，71,637,615字节，SHA256 c539c344d178cae847beff9cf5e0a8b3dcbc38e2969036965a2762e7bc73c985。独立完整解码240帧，重新排列BGRA为RGBA后完整原始字节SHA256与暂存完全一致；BGRA逐帧MD5序列SHA256 f46294d6f580b94beb28d63b9acc8a73d12e3fae667bf4bda89f90feb85f1f46，几何bbox最小[355,1466,1392,2440]、最大[433,1545,1475,2524]，零越界。源report SHA256 a7e72be95553c6e11bd8c507da5230df9210c5015fa91cb3077e6c67417ccd5e，独立alpha-audit SHA256 e9e8273a367779c25fcf3b355375d06adafc971beca9c018efc9993cf0d74d4e；验证成功才删除原始8GB临时文件，保留无损几何及凭据。实际渲染/恢复入口blob 09d066901956cc22c471087fcaccf357976b0077，独立质检blob 0c8f1498f13f7128b236c2adf7c92692eb65e004。恢复环境vtk_preview.py为旧blob 603fd4380b098050d14c38a7eb2de9873632d1cf，当前主分支ec7145701b200bd7f99c334e34dd134105cdb628新增其他共享辅助函数，本次调用的actor函数与主分支一致；实际源码锁如实记录。修复同名sha及渲染前后源码锁后blob 04e189816ca72dc986d8d69463a47ec10e501aa0 已实际py_compile与AST检查通过，未再执行此最终修复版新4K渲染。新增join_alpha可直接验证独立alpha-audit与源report及几何哈希并匹配像素序列，6项错误凭据元数据测试拒绝通过（非实际拼接测试），blob d8cf3cc934ffc7f8e756ac44ccd455f581dad8c7。当前原生4K几何覆盖0–20秒与42–45秒，共23秒1380帧，剩余20–42秒22秒1320帧；原生4K有声合格片段3–16秒13秒。新增16–20秒为无损几何，未执行4K有声合成或全段拼接。当前正式0/5、0/100，完整Blender、母版、色彩、真机和90分艺术终审均未通过或未执行。


## M2.14 原生4K动态段与持久分段任务集成

基线 main dc36184251fc7336418075581d2b0db0abf6b3bc。实际恢复并核对主分支alpha_pass.py blob 04e189816ca72dc986d8d69463a47ec10e501aa0、qa_alpha.py 0c8f1498f13f7128b236c2adf7c92692eb65e004、vtk_preview.py ec7145701b200bd7f99c334e34dd134105cdb628，复用真实Sculta GLB SHA256 ab27c5dc1c487249b2827723bb8d1b5e35657cdce0afb44f879beb327f42ef99。两段20–22、22–24秒分别实际执行2700时间轴及196构造回归断言、120个独立原生2160×3840/60fps场景，持久--defer-encode后串行--resume-encode，均一次通过，不手动修复凭据。每段原始RGBA 3,981,312,000字节，原始暂存SHA256与完整解码RGBA SHA256逐段完全一致，全部240帧透明轮廓零越界；审计成功才删除原始暂存，容器oom_kill从1至1无新增。两段原始渲染阶段分别54.68、44.70秒（不含编码、独立审计）。几何文件分别37,507,933、35,698,057字节，SHA256 74fe8ba785767cce33eb6e6a01e5e6463a0bb02c7ddb268617460240ef1de3d5、85d304f72aae57e1c0a0c6b5e8fdd03ee477b59771cd71c712a6d8fc8b8c12e6；BGRA解码序列SHA256 0f21420ca7817753ee73295c497d8112a5c4a050f02b6a5b0500bf0a7c43c170、e32825908b5b1d94037d9e7aef436e09f4ec3b1077de1f24d9c87ced711b21eb，完整报告见manifest。仅新增几何，未合成新4K有声视频或重新编译公式。

独立数学复核20–42秒1320个状态，直接以两组正交坐标平面三角表达式计算四维旋转及投影，与共享sample_ep001逐点一致，顶点范数及真实四维棱长最大绝对误差各4.440892098500626e-16，分母最小2.5857865234253063，投影棱最短采样0.8304691956944958；不将离散采样最小值当连续全域下界。前22秒动态尾区中的20–24秒实际新增渲染，其余待制。

当前容器中此前3–16秒拼接无损文件实测158,121,984字节，SHA256 770c72e0a22956dfeca28e9a11b771dffd60c29736dfd1abc56fe3e411265adc，不匹配已登记042c05dd101538aeb6792b80126e2f7ea2a15156bd7187449b95ad97fb1c405d，拒绝该当前副本，未猜测根因；原3–10秒、10–16秒两个独立源文件实际散列仍匹配已验收记录，13秒4K有声文件SHA256 a39e4d8e59877262bf446d5524059c3889bd5db883958455157e08af8c028a13匹配。实际七个独立有效几何源文件重新核对媒体SHA256，共1620帧、覆盖0–24秒及42–45秒，未重做13秒拼接。source index SHA256 e40942ef0bd20fbf06e498004a587fa2c7eb4baab30dfa7f6c0df0fcfac72206，凭据包SHA256 516a610449c1ee1bbb5e938c160a80786427343308de7e976a9b773cfaecc61a；媒体本地交付，不提交普通Git大文件。

原render_chunks.py新增--geometry-only，复用持久渲染与编码子进程、任务意图绑定及独立alpha/raw-equality凭据；缺失、未绑定或错误凭据拒绝，不覆盖未认证原始帧。源码blob 754beb7617502a73a0fe0c9462d68967eb8f5452，py_compile、实有240帧旧媒体及本轮两个120帧凭据实际验证；模拟子进程分支检查串行派发、只续编码、原始帧无凭据、错误意图、已有未绑定媒体及错误raw-equality凭据拒绝、测试夹具中合格媒体恢复通过。模拟测试不等于新版管理器已运行完整渲染任务；实际新段仍由直接两阶段命令完成。实际生成24–42秒9个2秒分段、1080帧job.json，SHA256 4c7fc4a335fe72ac63c9bd8361eabc228d820b19265e09073e256aaccf2675c3，计划未执行。本轮无新分支，正式全长Blender、完整4K有声母版、真机、色彩及90分艺术门仍未执行，正式0/5、0/100。


## M2.15 自动分段实际生产与历史几何来源恢复

基线 main 25ca774b05c9f046eb9f4d3d3a42b3e938540af2。实际核对全部锁定源码及真实Sculta GLB；同步新版公共vtk_preview.py blob b507f40bdec6be55b5bb14cb874daf5036789887，因源码锁变化建立新任务（不得修改旧锁）。实际以render_chunks.py --geometry-only --chunk-range 0 2执行24–42秒9个两秒分段任务，job SHA256 2ea0398c7db0304436b4eaf6cb42852d25dfdb44652ceb00508f5a9b80033b3d。24–26、26–28秒各120个独立原生2160×3840/60fps状态，两个子进程串行持久暂存、无损编码、独立审计及任务凭据生成均实际通过；原始渲染阶段48.03、45.11秒（不含编码及审计），每段原始RGBA 3,981,312,000字节；全部240帧解码RGBA散列与各自原始字节一致，透明轮廓零越界，oom_kill从1至1。实际媒体37,893,440及36,061,305字节，SHA256 edfa15898e71f4c248b0957766312e64bbaf4cfc31cd34a441061a88d2ea6872、273e8e6d9578bec62eb79d3bf550cfa5831301c9c7907b38d6a84a482ef3f8d7；对应解码BGRA序列SHA256 1d1fc00612c16e4e2c974e5e3bf23f39aff75c6a340a5892c098ab82a52fa8fe、d29abe78b6f46b0064fa0a83b865975be02aa7fb9758af55f1ee37f343c0cb1b。两段各实际2700时间轴、196构造回归通过。首轮rendered_chunks=2、reused_chunks=0；相同配置再次实际运行rendered_chunks=0、reused_chunks=2，未重绘；剩余7个区间明确列为缺失，未虚报整段拼接通过。原始像素、报告、独立审计及任务凭据散列见manifest。render_chunks.py实际blob 754beb7617502a73a0fe0c9462d68967eb8f5452，原alpha_pass.py 04e189816ca72dc986d8d69463a47ec10e501aa0，qa_alpha.py 0c8f1498f13f7128b236c2adf7c92692eb65e004。

七个旧媒体及两个新增媒体实际重新核对SHA256、FFV1/BGRA、原生画幅及容器时长；3–10秒原report.json缺失，10–16秒当前report.json SHA256 d00980711ec0c38b3e34afc420ec6732a62480e3fb1faf476f6d888f27a84a21与旧索引86a93de46ec66f0df42161b6dc34e7e0d4b9105d683e53b0c0a440a470746ef0不同，但两个媒体SHA256与已验收记录均一致。新增geometry_inventory.py blob d434af70f8359ceaaffa8fb7444742011761cea3，使用既有可信清单及媒体散列在独立目录重建两个必要报告（明确RECOVERED_REPORT_NOT_REAUDITED），保留七个原始报告及可用独立审计副本，不覆盖旧原件；拒绝重叠、错误媒体散列、错误边界及错误帧数四项实际测试。历史媒体本轮仅核对散列及规格，不重新全量解码；后续正式无损拼接必须仍完整解码输出并核对各段像素序列。新索引覆盖0–28、42–45秒共1860帧/31秒，剩余28–42秒840帧。coverage-index SHA256 07b30f264047324c2b07ba368cf9a197426adb90e221fcff7e189a64abee2110；pins SHA256 8e409e966b04ff95d79da3caa581d79493666fab6dab49b628d8c1aba8ffb32a。四条原公式重新实际pdfLaTeX编译并600dpi栅格化，无缺字错误，公式审计SHA256 6dc0d622bf559f5c0deaaffbc46307878aae9973f678c138a57d4ca8604a1b15。凭据与公式编译包SHA256 6b7d247f867b3f10fdc96d07ade81e107e2d2e43271c85d48d5036d321b0173b，媒体单独本地归档。新增区间仅为几何，不宣称新有声成片或移动端实机验收。全长4K有声母版、统一Blender、色彩、真机与90分艺术终审未完成，正式0/5、0/100。


## M2.16 原生4K运动段与锁定源码恢复包

基线 main eb4971f491681c9655555354bb2817e5520e074a。会话重载后上一轮未登记的临时运行目录未恢复，不将其算作成功；已登记的九个几何媒体和原13秒4K、45秒1080p混合有声媒体重新核对SHA256均匹配。恢复12个任务锁源码，实际job_spec与M2.15原job.json所有字段相等，含Python/工具、字体与真实Sculta GLB哈希；源码恢复包30,809字节，含12个源码文件、真实GLB、原任务配置，SHA256 9d59cae056d50a147199d1e9fd566f4765943ae5216c7b596f74c25d3e56fa3d。没有修改渲染器或数学代码。新段采用现有alpha_pass持久两阶段直接串行命令，不冒充同一自动任务的原intent/receipt恢复。28–30、30–32秒各120个独立原生4K60状态，渲染阶段分别19.24、18.69秒（不含编码和审计），实际2700时间轴及196构造样本每段通过，原始RGBA每段3,981,312,000字节；完整独立解码与原始RGBA SHA256匹配、全帧二值Alpha边界零越界，cgroup oom_kill从0至0。FFV1/BGRA媒体分别36,148,841及33,535,183字节，SHA256 d97c8b5942f708232e30389164392b949577f60d958a9d99b332b86386d9399d、9252bf3e141202cfa7a3ecd86f6cf491b0f8ec6e3e8ea93e9eca88960b30891c；BGRA解码序列SHA256 0677bb7b3ffa889ccea2b78e962d72f3832b2bd220b85ec4cfa774ef3ab611ce、b04463ec218515ef2cb2978ac13d4604c5113088ff69e501232368abf61af69f。原始像素、报告、独立审计散列见manifest。

针对28、30秒两个分段接缝，实际解码各前3及后3帧，缩至270×480并以暗色背景合成，仅用于抽样工程检查。接缝处RGB平均绝对像素差分别0.43449、0.42125（0–255），位于各自相邻帧变化范围；数学投影顶点最大相邻步长分别0.01524995、0.02035467，与两侧步进连续。seam-audit SHA256 210bb9319d81f3b9961ef03102b030f427be523466835246a280c73e99709579；不是完整成片或真机验收。全部11个有效几何源实际核对媒体SHA256、FFV1/BGRA规格、容器时长及区间覆盖；旧媒体本轮未重跑全量解码。覆盖0–32和42–45秒，共35秒2100帧，剩余32–42秒600帧。pins SHA256 5a531a0761e302f9a075a843eece10d307fa7bdf90c463fa00295cf63de8c6cd；coverage SHA256 5e85dd22cb2236aa8c1051325e6e7abfa45858544d8d0e00ad8a9b1df0b7a2a6。使用已恢复的render_chunks.py实际建立32–42秒5个两秒分段计划，job SHA256 46b23fbfa9244e70b120b37e840fba3c4d4280aa0593972ba2d44de5e52534b4，仅计划未渲染。凭据包SHA256 de41afc48e98545a97aa69f3dcabc53c584425d3e2bb5d5e8d623ee1b66550b8（含源码恢复包及抽样质检脚本、结果和两段实际报告）。本轮仅新增几何通道，不重新编译已验收且未修改的公式，不宣称新增有声视频、全长Blender或正式4K母版、物理手机及90分艺术终审。正式0/5、0/100，保持M2。


## M2.17 原生4K几何推进至39秒及媒体可用性复核

基线 main 4a55388ef22d459fa9dd81e13422b9670c87dec3；同期主分支已记录M2.16的28–32秒240帧通过，不重复渲染。当前容器重新恢复九个实际调用模块，Git blob逐一匹配；真实Sculta GLB SHA256 ab27c5dc1c487249b2827723bb8d1b5e35657cdce0afb44f879beb327f42ef99。使用既有alpha_pass --defer-encode再--resume-encode串行实渲32–34、34–36秒，各120个独立原生2160×3840/60fps数学状态；原始渲染阶段25.74、23.28秒（不含编码及审计），每段原始RGBA 3,981,312,000字节。每段2700时间轴、196构造样本回归通过，完整解码RGBA与原始暂存散列匹配，全帧二值Alpha及安全区通过，oom_kill从0至0。两段FFV1/BGRA文件35,894,807及34,749,322字节，SHA256 ac7e4ff0cf387a18ac95cf92729919b1a5e4cceccbee2360c2c5216d9a78b2fa、d7e3e5e66c4cd4a1191eb0a138f7a40b666333873c7d6e447906312007a43d2e。原始RGBA、BGRA逐帧序列、报告与独立审计散列见manifest。未修改既有渲染器，未伪造自动任务锁凭据。

独立三角表达式复核32–42秒600个离散数学状态，投影逐点一致，顶点范数与真实四维棱长最大绝对误差各4.440892098500626e-16，投影分母最小2.5857884642338007。34秒实际接缝前后三帧缩至270×480合成暗色背景；接缝RGB平均绝对像素差0.28066358（0–255），相邻帧范围0.27898405–0.28461163，未见该接缝异常突变；仅抽样工程检查，非真机或整片艺术验收。数学/接缝审计SHA256分别6b6d7ff00df7cdc1956892dd2879ffb36fa210b378f29c1fe0ad3f5dc93feaf8、b5b738ed0ae9b0836018dd20cb2588797afa6253e5298cc744ccdd0a7cf4f239。

实际九个旧媒体SHA256及两份既有有声预览SHA256均匹配；M2.16记录的28–30、30–32秒两段媒体当前容器未恢复，两次文件库检索未找到原件，不宣称重新验证原件，不重复渲染。历史已通过几何覆盖0–36秒与42–45秒，共39秒2340帧；当前可访问且哈希匹配的几何为35秒2100帧；另4秒240帧有历史验收记录但媒体待恢复，真正未渲染为36–42秒360帧。覆盖索引SHA256 0efd028f9a04c50d6e3c6edfa44fa7f9db6ab4182527b9b483e72a9e9c63bba1；本地源码恢复及验收包118,087字节SHA256 b0e883a596b6dbd3313493556c3b102fdee3fb570b8e874b41878f132de50db0。旧媒体本轮仅核对哈希，不宣称重新全量解码。无新有声合成，未重复编译未变更且已验收的公式。正式全长4K母版、统一Blender、物理手机、色彩管理及90分艺术门均未执行或完成；正式0/5、0/100，保持M2。


## M2.19 全长原生4K无损几何与缺失媒体精确恢复

基线 main d21e6658e13559735b340b5b76facb2b59537bda。上轮遗留28–32秒原件缺失已通过实有恢复媒体解决：实际核对恢复的28–30、30–32秒120帧/段RGBA暂存散列及BGRA解码序列散列，与M2.16历史验收完全一致；容器散列改变，像素不变。分别为36,148,841、33,535,183字节，恢复文件SHA256 4f9a979db56eeba377dfb0795d2de0b8ac56c2a96a35794f2481997606ad08c4、ce2f30850929f3690be6112fcc2827d63e6a13a1f276105606080a059cf8c27e。原始RGBA SHA256 8ad849f83fd4ca3f54f752fa6cf35fe39071c5cbd07cff46e93b8f4aefcdfa25、acbe0de013e87066880c509dd02b62e45dc5b8564f5e6a305ce10435e8c08267；历史BGRA序列SHA256 0677bb7b3ffa889ccea2b78e962d72f3832b2bd220b85ec4cfa774ef3ab611ce、b04463ec218515ef2cb2978ac13d4604c5113088ff69e501232368abf61af69f。历史原件散列不覆盖，新增独立恢复证据，不将恢复240帧重复计入生产进度。

实际校验16个几何源文件SHA256、原生2160×3840/60fps FFV1/BGRA和精确区间；0–45秒无缺段、重叠。复用既有无损拼接与序列校验策略，在本地带进度的组装驱动中对14段可信历史序列进行核验，开场及结尾两段先实际重新解码取得序列；全长FFV1无重编码拼接后，全部2700帧实际逐帧解码及分段序列散列比较成功。沿用已审计源Alpha边界，不声称本轮额外执行全长Alpha逐帧扫描。几何文件750,091,134字节，SHA256 7c9d0df84b638a7d869a0d28c0fd282c9aab1d3ec3525ff7eb20f87e4bb1f507，完整BGRA序列SHA256 a43c2fce9f5243af14944f4e44e84e6a4ceef8a634ea5d3a9b3692d395a89ced，1940次原生场景渲染、760帧精确静态停留，均为原生像素。2700个视频包PTS严格递增，理论i/60最大偏差0.0003333333333372934秒；Matroska时长字段44.999秒（毫秒时间基），实际2700帧/60fps为45秒。完整源索引SHA256 489b57fa75439a9a02d2b5fe215ed05f9558678a022ae47d9e8b7dfbc52d4f86，组装报告SHA256 6bad9735e7d93729118c4051f9fdf0cada6342a041ef71dee6a6484c8339d583，时间戳审计SHA256 38cbe12421eaee2e438aefe3f35a26127591a71d5d26c3b74ae8e73431a2d582，本地组装驱动SHA256 1375cda6fcc04ef96a3725e2f3319b19552125d58aa31349cc65fc9cd573bc0a。几何验收包SHA256 33ba48cd600f7a3183334b4d59944489264138dbaa7d80e87f21855cd013fb7b，242311字节，ZIP完整性实际通过。原2700时间轴及196构造回归重新执行成功；四条源公式实际pdfLaTeX编译并匹配原Manim SVG，审计SHA256 64fcc6af67fa661aff8c8800c2cd1eb03ff0868b93ffe244cc93ff5af2211e50。完整几何主文件与有声成片、电影级艺术、真机及色彩门分开验收，正式仍0/5、0/100。


### M2.19 完整45秒原生4K60有声合成实际通过

在750,091,134字节完整无损几何主文件上，恢复并核对主分支alpha_composite.py blob 4043a4d3ff4c1df88ad29436902853dc84265ed7、cinematic_composite.py f5bbdff2eb734184fe93cc18685f1f26f3c76d46、score.py eadcf21b9c7b32199c758e4a8e70dfd664f86fb3、qa_story.py 8492cd9d1a37e6b27a07973cb03c6a21106abe6a；沿用原合成器 --mobile-layout --stage-source，未重复渲染几何。四条源公式真实pdfLaTeX重新编译并匹配既有Manim SVG（归档SHA256 be85f0d4a3cbc83b58999a08685be0755ecdb59239a0bb11e966818d25c09089），两行F02实际pdfLaTeX编译，显示尺寸1460×299、856×332、1460×210、1460×289像素；44组文字边界实际通过，687帧相同合成状态缓存，原生前景传输裁切[0,1112,2160,2624]不改变输出完整4K画幅。实际最终MP4 21,009,770字节，SHA256 1115e58b639a62c0b41aab726b26108d500eddb115bcb20e6f4075159b8da158。原生2160×3840/60fps/2700帧，45.000秒，H264/yuv420p、AAC48kHz双声道，音轨45.000秒。严格FFmpeg全片完整解码与qa_story再次2700帧实际解码通过；限定亮像素几何区域横向越界0，bbox最小[350,1307,1377,2257]、最大[592,1549,1645,2530]，-15.05 LUFS-I、-2.66 dBTP。无新增OOM。实际从最终MP4在11个分镜时间点解码360×640截图并逐张视觉检查；四条公式与标题可辨，无明显裁切，仍有教学式构图、较多留白、细棱及小字号品牌文字，不能替代物理手机与艺术终审。复验记录SHA256 14b88a7205da6d0d650f61742b2ff3539e304f570d941e979297c9be4633066f，合成清单SHA256 8ce33f21c6cffc2dec2bdda15a5c7cb1d3e1eea6df171b1e534b2363b66b021f，手机尺寸联系表SHA256 541f94cee1304d142ad72099ce739882f6055a06f71ba5dcb7b34486e840d576，全部生产验收ZIP 1,958,750字节SHA256 c16a874a91bb124f1fb146111e04026f109eaf5905c1b1190f6cb54b26f6e10e。当前全长原生4K60有声工程预览实际完成；全片后端为真实Sculta资产+VTK，公式为真实Manim SVG与TeX，非全长Blender正式成片。ffprobe观察到BT709矩阵标记，但实际色彩转换、显示一致性、物理手机、最终素材许可与90分正式艺术门未独立完成。保持PREVIEW_RENDERED、M2；正式标杆0/5，百集0/100。大媒体本地交付，不入普通Git。
