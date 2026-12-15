# 数学视觉奇观 · Mathematical Wonders

三千弱水杂谈原创百集数学三维短片工程。以真实数学计算、Sculta 适用几何建模、Blender/Manim 动画与出版级 LaTeX 公式为核心。

## 项目入口

- [百集详细总纲（100期选题、核心公式、分镜及数学专项质检）](docs/master-plan.md)
- [制作与验收标准（LaTeX、3D、音视频、质量门）](docs/production-standard.md)
- [单集执行模板](docs/episode-template.md)

## 当前状态

| 标杆 | 当前入口 |
|---|---|
| EP001 | [完整工程预览与质检](episodes/EP001/qa.md) |
| EP011 | [完整工程预览与质检](episodes/EP011/qa.md) |
| EP021 | [完整工程预览与质检](episodes/EP021/qa.md) |
| EP008、EP050 | 待制作 |

正式4K60标杆 **0/5**，百集 **0/100**。Sculta导出、Blender导入和Manim独立公式动画已有实测；正式全链路母版、真机和艺术质量门尚未完成。详见[工具链](docs/toolchain.md)、[研发与渲染历史](docs/production-history.md)。

## 开发原则

主分支为真源，复用现有代码与成熟工具，不重复建立分支。每次提交报告真实测试、渲染、状态及阻塞项。成片大文件单独归档；不可把规划当成成片或保证流量。

上游 Sculta：https://github.com/wrong-nebula/sculta 。使用及分发前核对版本和许可。

## 目录导航

| 目录 | 职责 |
|---|---|
| [episodes/](episodes/) | 单集策划、公式、分镜、清单与质检 |
| [engine/](engine/) | 数学计算、渲染、合成和质量检查 |
| [assets/](assets/) | 版本化原始资产 |
| [requirements/](requirements/) | 分用途依赖 |
| [docs/](docs/) | 制作规范、工具链与历史记录 |
| [.github/workflows/](.github/workflows/) | 云端验证 |

## 快速复现

[Linux 预览复现及各阶段命令](docs/production-history.md)。生成的视频和临时文件保留在 `renders/`，不进入普通 Git。

## M2.4 EP008 霍普夫纤维化全长工程预览

已实际本地生成第四部标杆45秒540×960/30fps有声三维预览。9条真实纤维、2304个四维采样点，36组链接数经128/256点Gauss积分数值复验；五条公式真实编译、1350帧渲染期完整Alpha几何范围及媒体检查通过。见 [单集说明](episodes/EP008/brief.md)、[数学推导](episodes/EP008/math.md)、[质检](episodes/EP008/qa.md)、[清单](episodes/EP008/manifest.json)。EP001 Blender构图修复[实际复验](https://github.com/jackxiang0329-source/ruoshui-math-visualization/actions/runs/49579358895)成功，静帧不再裁切；正式全长Blender动画仍待验收。当前四部全长工程预览，EP050待制作，正式标杆0/5、正式百集0/100。保持原生4K60、真机及90分质量门。
