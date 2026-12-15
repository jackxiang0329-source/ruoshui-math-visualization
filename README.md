# 数学视觉奇观 · Mathematical Wonders

三千弱水杂谈原创百集数学三维短片工程。以真实数学计算、Sculta 适用几何建模、Blender/Manim 动画与出版级 LaTeX 公式为核心。

## 项目入口

- [百集详细总纲（100期选题、核心公式、分镜及数学专项质检）](docs/MASTER_PLAN.md)
- [制作与验收标准（LaTeX、3D、音视频、质量门）](docs/PRODUCTION_STANDARD.md)
- [单集执行模板](docs/EPISODE_TEMPLATE.md)

## 当前状态

M1 部分完成：数学几何、真实TeX编译、FFmpeg预览流水线已运行，EP001 12秒540×960/30fps无声工程预览已生成，详见 [实际质检](episodes/EP001/qa.md)。Sculta、Blender、Manim 仍未集成；正式4K60母版、真机验收及平台发布未完成。先完成工具链，再制作 EP001、EP011、EP021、EP008、EP050 五集标杆。后续每批5集，严格验收。

## 开发原则

主分支为真源，复用现有代码与成熟工具，不重复建立分支。每次提交报告真实测试、渲染、状态及阻塞项。成片大文件单独归档；不可把规划当成成片或保证流量。

上游 Sculta：https://github.com/wrong-nebula/sculta 。使用及分发前核对版本和许可。

## M1 预览复现（Linux）

需要 Python 3.13、TeX Live (standalone、amsmath、amssymb、lmodern)、Poppler (pdftoppm)、FFmpeg、Noto Sans CJK 字体（预览脚本目前使用 Debian 路径）。先在虚拟环境安装 requirements-preview.txt；从仓库根目录运行：

```sh
python -m pip install -r requirements-preview.txt
python -m engine.geometry
python -m engine.preview
```

预览输出在 renders/EP001_preview/，不进入普通Git。依赖文件列出实际环境版本，未另行验证全新安装。当前预览为CPU OpenCV合成，不能等同于Sculta/Blender/Manim正式渲染。
