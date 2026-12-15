# M1 三维工具链接入 · 2026-12-15

当前主线仍为 Sculta + Blender + Manim + LaTeX。新增候选入口和实际VTK后备渲染，未改变4K60正式交付标准。

## 已实测后备路径

在已有 M1 预览依赖基础上安装 requirements/vtk.txt（全新安装未实测）。本轮实际环境 VTK 9.6.2，离屏渲染窗口 vtkEGLRenderWindow，当前 X 显示不可连接但 EGL 渲染成功。使用既有 geometry.py 和 latex.py，不重建数学内核。

```sh
python -m engine.geometry
python -m engine.scene_data
python -m engine.vtk_preview
python -m engine.qa_vtk
ffmpeg -v error -i renders/EP001_vtk/preview.mp4 -f null -
```

4秒几何材质测试，540×960/30fps，120帧，非正式样片。VTK 自身生成管状三维网格和球面，PBR材质及三组场景光源；公式来自同一个 EP001/formulas.tex 的F04，通过已有真实TeX编译器。首轮安全区审计发现93帧越界，扩大相机视角49→60度后重新渲染；几何带亮像素横向越界为0/120。此检查只覆盖阈值以上亮像素、指定几何带，不是对全部网格、全部图层或实际手机的严格证明。仍需物理真机验收、材质精修、抗锯齿、完整分镜和音轨。

## 待实际安装并验证的主线入口

本轮环境 PATH 无 sculta、blender、manim，Python 无 bpy/manim，DNS 查询 registry.npmjs.org 和 github.com 未返回地址；npm 缓存无 Sculta。未运行以下入口，未锁定其实际安装版本，不能宣称集成成功或兼容性通过。

1. Sculta：依据 https://sculta3d.com/documentation/ 与 https://github.com/wrong-nebula/sculta/blob/main/docs/reference/language-and-formats.md ，使用锁定版本的已安装CLI（不使用不固定版本的自动下载命令）。最小球体严检、GLB 2.0头及长度检查、Blender导入后世界坐标包围盒尺寸约1m及中心原点检查，保留版本、导出与导入日志以及SHA-256。命令：
   `python -m engine.sculta_smoke --sculta /path/to/sculta --blender /path/to/blender`。
   失败须停止；如果失败后目录中有历史报告，不视为当前运行的成功证据。
2. Blender 4.x 候选场景：使用与VTK同一个数学采样函数。Cycles、金属管线、三组面积灯、逐帧关键帧、原生竖屏输出。先运行 `blender -b --python-exit-code 1 -P engine/blender_scene.py -- --mode still`；静帧通过后使用 `--mode clip`；仅在渲染设备和资源足够时增加 `--master`。这只是4秒几何通道，未验证Blender API、材质、相机安全区，不含公式及音频，不是4K正式成片。
3. Manim 候选：`manim -r 540,960 --fps 30 engine/manim_formula_scene.py EP001Formulas`，读取同一公式源，独立测试真实MathTex和语义淡入淡出。验证公式矢量、尺寸、停留时间、透明通道及与Blender几何合成之前不算正式集成。
4. 后续把经验证的Sculta静态资产与数学动态网格结合；正式45秒分镜由上述主线逐段渲染，合成、音效、真实手机及数学质量门通过后方可发布。

## 验收状态

- 数学共享采样、VTK四秒预览、F04真实TeX、视频解码及指定几何带亮像素边界：PASS（限定范围）。
- Sculta 严格导出、Blender 导入及动画、Manim实际渲染：NOT_RUN。
- 正式45秒电影级成片、4K60、音轨、真机与发布：NOT_RUN。


## M1.4 本地渲染与真实资产复用

首次云端实测结果见 [49567395155](https://github.com/jackxiang0329-source/ruoshui-math-visualization/actions/runs/49567395155) 与 EP001/qa.md：Sculta 0.4.7 严格导出通过；Manim 0.19.0 独立公式动画通过；Blender 4.0.2 由于系统 Python 缺 NumPy 导入失败。修复已提交，待第二轮确认。以下路径已在本会话 Linux 容器执行；没有操作用户电脑。

准备安装好的 Sculta CLI 0.4.7、Python 3.13、requirements/vtk.txt 中依赖及既有 TeX/FFmpeg/字体。可以在外部已安装 Sculta 的机器执行下列导出，或使用 [真实云端资产](https://github.com/jackxiang0329-source/ruoshui-math-visualization/actions/runs/49567395155/artifacts/16895310043) 中 sculta_smoke/sphere.glb（GitHub artifact 有保留期限；到期从源重新生成）。已验证的 GLB SHA256 为 ab27c5dc1c487249b2827723bb8d1b5e35657cdce0afb44f879beb327f42ef99；重新导出的二进制可能随版本而异，须再检查几何，不假定哈希相同。

```sh
mkdir -p renders/sculta_input
sculta eval --strict --out renders/sculta_input/sphere.glb assets/sculta/ep001_vertex.sculta
python -m pip install -r requirements/vtk.txt
python -m engine.vtk_preview --glb renders/sculta_input/sphere.glb --out renders/EP001_sculta_test
python -m engine.story_preview --glb renders/sculta_input/sphere.glb --width 720 --out renders/EP001_sculta_story
python -m engine.qa_story --path renders/EP001_sculta_story/preview.mp4 --width 720
```

本次实际本地渲染使用已从云端下载的真实 GLB，未在本地重跑 Sculta CLI；命令中前两项资产生成及全新依赖安装尚未在本地实测。720p/30fps 全片45秒通过预览媒体检查，1080宽度入口尚未实测，仍非原生4K60母版。Manim 的独立12秒视频及SVG来自真实云端产物，不等于正式公式合成。正式 Blender/Cycles 仍须实测；不以VTK替代正式标准。

## M1.5 真实公式资产合成复现

Sculta→Blender 导入和尺度验证已在 [49569933994](https://github.com/jackxiang0329-source/ruoshui-math-visualization/actions/runs/49569933994) 通过，静帧因发行版未编译 OIDN 失败；本轮关闭 smoke 降噪，下一轮 [49572399900](https://github.com/jackxiang0329-source/ruoshui-math-visualization/actions/runs/49572399900) 待验证。Manim 首次独立公式视频已通过。以下本地后期合成读取真实 [Manim artifact](https://github.com/jackxiang0329-source/ruoshui-math-visualization/actions/runs/49567395155/artifacts/16893379245) ZIP 中 Tex/*.tex 和 *.svg；过期后可在安装 Manim 0.19.0 的环境按原工作流生成并打包对应 Tex 目录。依赖 requirements/composite.txt（本地实际使用 CairoSVG 2.8.2，未验证从零安装）。

```sh
python -m pip install -r requirements/composite.txt
python -m engine.cinematic_composite --source renders/EP001_sculta_story/preview.mp4 --manim-zip /path/to/manim-formula-smoke.zip --out renders/EP001_cinematic
python -m engine.qa_story --path renders/EP001_cinematic/preview.mp4 --width 720
```

保留 composite.json 中源视频、ZIP、各 SVG、输出哈希。此实现仅适配 M1.4 720p/45秒素材，属于本地后期合成，不是新增三维渲染或原生4K母版；未来应改为直接输出无字幕透明几何通道、独立矢量公式动画与一致的全片色彩管理。详见 EP001/qa.md M1.5。

## M1.6 原生透明几何通道（本地实测）

在已有 requirements/vtk.txt、TeX、FFmpeg、字体及真实 Sculta 球体 GLB 环境执行：

```sh
python -m engine.alpha_pass --glb renders/sculta_input/sphere.glb --out renders/EP001_alpha --start 3 --end 17
python -m engine.qa_alpha renders/EP001_alpha
```

输出 geometry.mkv（FFV1/BGRA，原生透明）、preview.mp4（文字和TeX合成预览）、report.json、公式编译资产、关键帧。14秒420帧实际解码通过，完整非透明几何轮廓均在指定安全区。可调整整秒区间，但其他区间与全片尚未实测；当前固定540×960/30fps、二值 Alpha、EP001专用场景，不宣称通用百集渲染器已完成。未来正式路径应使用抗锯齿/线性色彩管理的透明通道，整集同时间轴配合 Manim，并加入音轨。该工程段不覆盖已有45秒预览。

## M1.7 全长透明通道与有声合成（本地实测）

依赖已有 requirements/composite.txt、真实Sculta球体GLB以及 Manim artifact ZIP（参考M1.4/1.5，过期可按已验证云端工作流重生成）。从仓库根目录：

```sh
python -m engine.alpha_pass --glb renders/sculta_input/sphere.glb --out renders/EP001_alpha_full --start 0 --end 45
python -m engine.qa_alpha renders/EP001_alpha_full
python -m engine.alpha_composite --geometry renders/EP001_alpha_full --manim-zip /path/to/manim-formula-smoke.zip --out renders/EP001_alpha_composite
python -m engine.qa_story --path renders/EP001_alpha_composite/preview.mp4 --width 540
```

本次四个入口全部实际运行。完整几何通道 FFV1/BGRA、540×960/30fps/1350帧，重新渲染877个场景状态，其余静态复用；合成直接读取原生Alpha（非抠压缩画面），生成完整有声MP4。保存 report.json / composite.json 及媒体检查输出，前者记录几何哈希，后者校验并记录源、Manim ZIP/SVG及输出哈希。限制：仍固定 EP001、540p/30fps，二值透明，非线性光学后期仅为工程预览，尚未完成正式 Blender 全片或原生4K60。具体证据见 qa.md M1.7。
