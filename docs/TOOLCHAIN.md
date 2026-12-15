# M1 三维工具链接入 · 2026-12-15

当前主线仍为 Sculta + Blender + Manim + LaTeX。新增候选入口和实际VTK后备渲染，未改变4K60正式交付标准。

## 已实测后备路径

在已有 M1 预览依赖基础上安装 requirements-vtk.txt（全新安装未实测）。本轮实际环境 VTK 9.6.2，离屏渲染窗口 vtkEGLRenderWindow，当前 X 显示不可连接但 EGL 渲染成功。使用既有 geometry.py 和 latex.py，不重建数学内核。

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
