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
