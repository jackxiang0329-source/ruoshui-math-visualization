# 数学视觉奇观 · Mathematical Wonders

三千弱水杂谈原创百集数学三维短片工程。以真实数学计算、Sculta 适用几何建模、Blender/Manim 动画与出版级 LaTeX 公式为核心。

## 项目入口

- [百集详细总纲（100期选题、核心公式、分镜及数学专项质检）](docs/master-plan.md)
- [制作与验收标准（LaTeX、3D、音视频、质量门）](docs/production-standard.md)
- [单集执行模板](docs/episode-template.md)

## 当前状态

| 标杆 | 当前入口 |
|---|---|
| EP001 | [45秒VTK高清预览、13秒Blender高清有声片段与13秒4K几何覆盖](episodes/EP001/qa.md) |
| EP008 | [完整工程预览与质检](episodes/EP008/qa.md) |
| EP011 | [完整工程预览与质检](episodes/EP011/qa.md) |
| EP021 | [完整工程预览与质检](episodes/EP021/qa.md) |
| EP050 | [完整工程预览与质检](episodes/EP050/qa.md) |

全长工程预览 **5/5**；正式4K60标杆 **0/5**，百集 **0/100**。Sculta导出、Blender导入和Manim独立公式动画已有实测；EP001真实Sculta网格接入Blender的九个1080p时间点及3秒90帧连续运动实渲染已通过，EP001原4K全长任务有7段独立验收及7秒有声4K，新增6秒经数学与像素验证的原生4K静态几何复用，现几何覆盖3–16秒、剩余32秒（未拼接为13秒有声4K）；四组Blender增长196个真实渲染帧均复验成功，已合成3–16秒13秒1080p60有声预览；正式全链路母版、真机和艺术质量门尚未完成。五部工程预览齐备，当前仍处于M2，先完成五部正式标杆验收，再进入M3批量生产。详见[工具链](docs/toolchain.md)、[研发与渲染历史](docs/production-history.md)。

## 开发原则

主分支为真源，复用现有代码与成熟工具，不重复建立分支。每次提交报告真实测试、渲染、状态及阻塞项。成片大文件单独归档；不可把规划当成成片或保证流量。

上游 Sculta：https://github.com/wrong-nebula/sculta 。使用及分发前核对版本和许可。

## 目录导航

| 目录 | 职责 |
|---|---|
| [episodes/](episodes/) | 固定 `EP001`—`EP100` 编号；每集按单集模板维护策划、公式、分镜、清单与质检，只按实际制作建立目录 |
| [engine/](engine/) | 唯一公共生产引擎；Python 模块使用 `snake_case`，单集复用公共计算、渲染、合成和质检代码，不复制引擎 |
| [assets/](assets/) | 版本化原始资产 |
| [requirements/](requirements/) | 按工具用途维护依赖清单，不按单集复制 |
| [docs/](docs/) | 制作规范、工具链与历史记录 |
| [.github/workflows/](.github/workflows/) | 云端验证 |

## 快速复现

[Linux 预览复现及各阶段命令](docs/production-history.md)。生成的视频和临时文件保留在 `renders/`，不进入普通 Git。
