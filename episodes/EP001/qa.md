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

Blender、Sculta、Manim仅新增候选脚本，本环境未安装，实际运行、版本兼容性与源码运行测试均NOT_RUN。正式样片仍未完成，不新增正式完成集数；视频不进普通Git。详见 docs/TOOLCHAIN.md。


## M1.3 45秒完整分镜预览

基于最新主分支复用 geometry、scene_data、latex 和 VTK actor。新增时间轴、原创音轨、45秒三维预览和自动化媒体审计。实际运行：
- 11段连续分镜，0–4维顶点与棱计数正确；2700个60fps时间采样投影均有限；首尾几何一致（容差1e-12）。
- F01–F04 四条公式经 pdfLaTeX 编译，无 Missing character/编译错误；11张合成图层的非透明包围盒均处于预设安全区。
- 实际 VTK 离屏生成 540×960/30fps/H264，1350帧、45.000秒，AAC 48kHz双声道；全片解码成功。
- 首次响度 -25.44 LUFS、真峰值 -13.33dBTP，低于目标；使用原始PCM增加10.4dB，复制已渲染视频流并重新编码音频。修正后实测 -15.05 LUFS-I、-2.66dBTP，符合 -14至-16 LUFS及不高于-1dBTP 的工程目标。
- 1350帧限定亮像素几何带 (y=278:655, max RGB>75) 横向越界0，空区域0；边界统计 min=[70,241,299,474], max=[233,407,466,644]。11个分镜首帧实际截图抽检。此非完整网格/图层证明，不代表实际手机或平台测试。
- 最终预览 SHA256: 3dfb84fe862a8c5291a312130b258169d788ec01fd485305519c9de459cb98a2，4,746,982字节。修正后的源文件含相同音频增益；本次最终媒体采用视频流复制重混音，没有重新从头渲染几何。可运行 `python -m engine.story_preview` 再 `python -m engine.qa_story`；不同编码/驱动环境哈希可能变化。
- 真实 Sculta、Blender、Manim仍NOT_RUN；添加云端候选测试工作流，尚未观察到运行结果。4K60母版、完整电影级视觉、物理手机验收、最终评分、发布均NOT_RUN。预览不能计为正式成片。
