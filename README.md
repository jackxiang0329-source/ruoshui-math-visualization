# 数学视觉奇观 · Mathematical Wonders

三千弱水杂谈原创百集数学三维短片工程。以真实数学计算、Sculta 适用几何建模、Blender/Manim 动画与出版级 LaTeX 公式为核心。

## 项目入口

- [百集详细总纲（100期选题、核心公式、分镜及数学专项质检）](docs/master-plan.md)
- [制作与验收标准（LaTeX、3D、音视频、质量门）](docs/production-standard.md)
- [单集执行模板](docs/episode-template.md)

## 当前状态

| 标杆 | 当前入口 |
|---|---|
| EP001 | [45秒完整原生4K60有声工程预览与无损几何](episodes/EP001/qa.md) |
| EP008 | [45秒原生1080p60有声预览、34秒原生4K60分段记录](episodes/EP008/qa.md) |
| EP011 | [完整工程预览与质检](episodes/EP011/qa.md) |
| EP021 | [完整工程预览与质检](episodes/EP021/qa.md) |
| EP050 | [完整工程预览与质检](episodes/EP050/qa.md) |

全长工程预览 **5/5**；正式4K60标杆 **0/5**，百集 **0/100**。EP001已恢复缺失的28–32秒原件（240帧历史像素序列完全一致），全长45秒原生4K60无损几何2700帧与有声工程预览2700帧均实际通过媒体质检；此前Blender连续运动及196帧连续生长实测、45秒1080p60混合预览亦保留。当前完整4K版使用真实Sculta资产+VTK、Manim SVG与真实TeX，非全长Blender正式成片。EP008已完成45秒原生1080p60有声预览、连续复相位动画、5条真实TeX编译及9个参考帧BT.709输出复验；原生4K60累计记录0–34秒2040帧通过工程质检，尚余11秒；本地实际原件散列复验1380帧，历史660帧原件待恢复；9–27秒1080帧已无视频重编码拼接并一次编码连续音轨，音轨时间戳精确校验通过，未拼接全片。物理手机、完整色彩管理、统一电影级艺术及90分质量门尚未完成。当前仍处于M2，先完成五部正式标杆验收，再进入M3。详见[工具链](docs/toolchain.md)、[研发与渲染历史](docs/production-history.md)。

## 开发原则

主分支为真源，复用现有代码与成熟工具，不重复建立分支。每次提交报告真实测试、渲染、状态及阻塞项。成片大文件单独归档；不可把规划当成成片或保证流量。

上游 Sculta：https://github.com/wrong-nebula/sculta 。使用及分发前核对版本和许可。

## 目录导航

| 目录 | 职责 |
|---|---|
| [episodes/](episodes/) | 固定 `EP001`—`EP100` 编号；每集按单集模板维护策划、公式、分镜、清单与质检，只按实际制作建立目录 |
| [engine/](engine/) | 唯一公共生产引擎；Python 模块使用 `snake_case`，单集复用公共计算、渲染、合成和质检代码，不复制引擎 |
| [episodes/EP001/vertex.sculta](episodes/EP001/vertex.sculta) | EP001 专用原始几何；单集资产随集维护，共享资产有实际需求时再建根 `assets/` |
| [requirements/](requirements/) | 按工具用途维护依赖清单，不按单集复制 |
| [docs/](docs/) | 制作规范、工具链与历史记录 |
| [.github/workflows/](.github/workflows/) | 云端验证 |

## 快速复现

[Linux 预览复现及各阶段命令](docs/production-history.md)。生成的视频和临时文件保留在 `renders/`，不进入普通 Git。
