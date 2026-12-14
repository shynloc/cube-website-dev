# AI³立方 1.1 beta · 本地部署代码与显示审计

> **⚠️ 声明：本报告仅供参考，暂不作为任何行动的指导或指令。**
> 报告中列出的问题、疑点与建议均未经确认采纳；任何修复、删除、内容改动或文档修订都需另行决策授权后方可执行，请勿据本报告直接行动。

- **日期**：2026-12-14
- **审计对象**：`cube-website-dev`（main 分支，`9f3485d`）本地部署产物 —— 离线版 `outputs/六面交互原型/index.html` + 发布版 `work/ailifang/`
- **部署方式**：`work/serve_local.py`（本次新增），`http://127.0.0.1:48731/` → 离线版，`/ailifang/` → 发布版
- **审计范围**：代码问题 + 显示问题；**内容不改动**，内容疑点仅列出不动手
- **方法**：静态分析（HTML 结构/素材清单哈希逐项核对/构建脚本 grep）+ 真实浏览器实测（1440×900 与 390×844 两档视口、8 页巡检、交互路径、错误与资源失败收集）+ A/B 像素对比

---

## 一、总体结论

**显示面全绿**：8 个页面 + 7 个深链 + 无 JS 降级 + 键盘焦点结构 + 发布版 CDN 加载，未发现真实显示缺陷。悬浮立方体的"遮挡疑点"经 A/B 像素对比排除（详见 §3.7）。

**代码与文档面发现 7 项问题**：P2 3 项、P3 4 项。均为文档失准、死文件、平台绑定与构建脚本兼容性问题，不影响当前产物的正确性（发布物 59 项清单哈希逐项一致）。

---

## 二、显示实测矩阵

| 检查项 | 方法 | 结果 |
|---|---|---|
| 8 页路由（home/team/events/join/story/services/content/tech） | 逐页激活态 + 标题 + 截图目检 | ✅ 路由、标题、布局全部正确 |
| JS 错误 / console.error / 资源加载失败 | 全程注入收集器 | ✅ 全程 0 错误、0 失败 |
| 坏图检测（真实 src 且 naturalWidth=0） | 逐页扫描 60 张图 | ✅ 0 张坏图 |
| 深链 → 弹窗：`#team/people` `#join/benefits` `#join/wechat` | 新鲜加载 + hashchange 两种路径 | ✅ 弹窗正确打开（标题正确） |
| 深链 → 章节展开：`#services/brands` `#services/podcast` | 滚动到位 + 章节入视口 | ✅ 正确展开（brands scrollTop 524 / podcast 1773） |
| 深链 → 独立页模式：`#events/space` | `data-standalone-reading` + 标题 | ✅ 独立页模式正确（标题「Space 回放 · AI立方」） |
| 无 JS 降级（`#basic-site`） | Emulation 禁用脚本 + 重载 | ✅ 降级内容可见（172 字符），app/加载层正确隐藏 |
| 键盘首焦点（旧问题 #05） | DOM 序可聚焦元素枚举 | ✅ `skip-link「跳到本页内容」`为第一可聚焦元素 |
| 技术页工作台标签切换 | 真实点击 + 内容比对 | ✅ 切换正常（技术支持/培训/研究三态内容不同） |
| 窄屏二维码遮挡（旧问题 #03） | 390×844 加入页截图目检 | ✅ 二维码无遮挡，修复保持 |
| 发布版 CDN 素材加载 | `/ailifang/` 真实加载 + 失败收集 | ✅ 60 图全载、0 失败、CSS 正常 |
| 发布物完整性 | 清单 59 项 SHA-256 + 字节数逐项核对 | ✅ 59/59 全部一致 |

---

## 三、问题清单

### 1. [P2 · 文档失准] README §3 称 `team_liquid.py`「被构建调用」，与实现不符

- **证据**：全仓 grep，`build_six_editions.py` 不导入也不调用 `team_liquid`；仅 `release_project.py` 的封存文件列表提到它。且离线版与发布版**均无 `<video>` 元素、无视频引用**（`'mp4'` 在离线版的 28 处命中全部是 base64 随机串巧合），团队页背景是纯 CSS 实现。
- **影响**：接手者按 README 去改 `team_liquid.py` 会白费功夫；FFmpeg 依赖描述也是多余的。
- **建议**：改写 README §3 该行，标注 `team_liquid.py` 为历史素材生成脚本（产物 `work/ailifang/assets/team-liquid*.{mp4,webp}` 也未被当前版本引用，见 §3.4）。

### 2. [P2 · 内容口径] 导师人数三处不一致（仅报告，未改动）

- **证据**：
  - 故事页时间线（`index.html` L1131）：「3 位主理人组局、**10 位导师**答疑」
  - 团队页（L1148）与名录弹窗（L1287）：「**11 位导师**」
  - `people.json` 实际：`host` 3 + `mentor` 11 = 14 人，`.person-entry` 14 个
- **分析**：导师从 10 增至 11 时团队页/首页已更新，故事页时间线与 README §2/§4 表格（写「3 位主理人、10 位导师」）未同步。
- **建议**：定稿时统一口径（11 位），同步故事页与 README；README §8「13 位人物头像」应为 14。

### 3. [P3 · 文档失准] README §2 发布版入口字节数过期

- **证据**：README 写 208,025 字节；实际 `work/ailifang/index.html` 与 `filestation-manifest.json` 均为 **222,055** 字节（SHA-256 `defa9bae…` 一致）。
- **建议**：更新 README 数字，或改为「以 `filestation-manifest.json` 为准」。

### 4. [P3 · 死文件] `work/ailifang/assets/` 有 6 个孤儿文件（约 496 KB），README 只记了 2 个

| 文件 | 大小 | 状态 |
|---|---|---|
| `editorial-7c7ba3cc71.woff2` | 25,184 | README §10 已记（历史文件） |
| `editorial-c00f789175.woff2` | 25,084 | README §10 已记（历史文件） |
| `glass-grain-13a6e18665.png` | 9,380 | **未记载**；`impeccable-audit/*-perf.json` 显示旧版曾引用，当前版 0 引用 |
| `glass-normals-d3f77f03a9.png` | 950 | **未记载**；同上 |
| `team-liquid-561d9be705.mp4` | 416,497 | **未记载**；当前版 0 引用（见 §3.1） |
| `team-liquid-poster-4b096d92b3.webp` | 18,892 | **未记载**；当前版 0 引用 |

- **说明**：6 个文件均不在发布清单（59 项）内，不影响发布物一致性，纯冗余。
- **建议**：删除并同步补记 README §10，或明确保留理由。

### 5. [P2 · 平台绑定] 检查/构建脚本在 macOS/Linux 无法执行

- **证据**：
  - **20+ 个** `check_*.py` / `test_*.py` / `verify_*.py` / `impeccable-audit/*.py` 写死 `C:\Program Files\Google\Chrome\Application\chrome.exe`
  - `build_six_editions.py:380`、`build_editorial.py:46` 写死 `C:/Windows/Fonts/NotoSerifSC-VF.ttf`
  - `release_project.py:11`、`compare_glass.py:7` 写死 `D:/AI³立方VI设计/...`
- **影响**：README §5 已提字体与 Chrome 路径，但未列全 `D:/` 与全部脚本；跨平台接手者会在运行检查时才撞墙。
- **建议**：抽成环境变量/配置项（如 `CHROME_PATH`、`NOTO_SERIF_SC`），或在 README 集中列出全部平台绑定清单。

### 6. [P2 · 构建兼容] `package_filestation.py` 与 soupsieve 4.x 不兼容（代码保留原样）

- **证据**：脚本内 11 处 `select` / `select_one`（L16–L33）依赖 `<template>` 内部匹配，soupsieve 4.x 行为变更导致 `TypeError: 'NoneType' object is not subscriptable`（README §5 已记录，仓库未改）。
- **建议**：改为 `find_all` / `find` 或在依赖声明中钉死 `soupsieve<4`（当前仓库无 requirements 文件，建议补一个）。

### 7. [P3 · 已修] `work/serve_local.py` 路径穿越隐患（本次部署脚本，审计中顺手修复）

- **证据**：初版 `translate_path` 对 `..` 无校验，`/ailifang/../../` 可逃出服务根目录。绑定 127.0.0.1 实际风险低，但已改为 `resolve()` + `is_relative_to()` 白名单校验，服务已重启生效（修复后 curl 复验路由正常）。

---

## 四、静态检查全绿项（供留档）

- HTML 规范：`<!doctype>`、`<html lang>`、`charset=utf-8`、`viewport` 齐全（两版本一致）
- 无重复 `id`；76 张 `<img>` 全部带 `alt`；54 个 `target="_blank"` 全部带 `noopener`
- 无开发残留（`127.0.0.1` / `localhost` / `file:///` / 盘符路径 / TODO）
- 内部 `href` 全部指向真实路由（8 页 + 7 个阅读项 + `#main-content`）
- 版本 meta 一致（两版本均 `1.1-beta`）
- 发布清单 59 项 SHA-256 + 字节数逐项一致，无缺失、无哈希漂移

---

## 五、验证方法论备注

1. **`#arrival` 等待陷阱**：新文档未解析完成时 `#arrival` 即为"不存在"，据此判断"开场动画结束"会全盘误判。必须以 `document.readyState === 'complete'` 为前置条件（本次审计中途曾因此产生无效测试数据，已重测修正）。
2. **包围盒 ≠ 遮挡**：悬浮立方体是 3D 展开造型，包围盒角落透明。行级 `Range.getClientRects()` 显示手机端故事页 5 行/加入页 2 行与立方体包围盒相交，但 **A/B 像素对比**（同滚动位显/隐立方体各拍一张逐像素相减）证明全部文字行尾区域差异为 0 像素——无任何真实遮挡。全图差异 14,412 像素证明 A/B 实验本身有效。视觉 QA 建议沿用此法。
3. **无头环境限制**：隐藏标签页 rAF 节流导致开场动画爬行（真机几秒完成），不可误报为站点 bug；合成 Tab 按键落点不可靠，键盘可达性以 DOM 序结构证据为准。

## 六、未覆盖边界（沿用复测文档口径）

- 真机 iPhone / Android、VoiceOver / TalkBack 未验证
- 微信内添加好友/入群链路需真实账号，未端到端验证
- 动态玻璃背景逐帧对比度需人工检查
- 内容存档附录两处待确认（品牌标识 Alaya Lab vs gear ZERO；时间线起点与「线上这一年多」跨度）——内容未动
