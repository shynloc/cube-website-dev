# AI³立方官网 · 开发仓库（cube-website-dev）

本仓库是 **AI³立方** 官网的开发源文件，来自 Thom 用 Codex 制作的项目文件夹 `d-ai-vi`。写给接下来接手开发这个网站的 agent：先读完本页，再动代码。

## 1. 这是什么网站

- AI³立方是一个付费审核制的 AI 社群，口号是「让技术的人找到市场，让市场的人找到技术」，围绕 **技术 × 内容 × 商业** 三条线做资源连接。
- 网站是**单文件 HTML**，不用框架，不需要打包工具。每个页面是画布上的一块，切换页面时镜头在画布上平移（远距离跳转会先拉远、露出展开图，再落到目标页）。
- 当前版本：**1.1 beta**（页面 `<meta name="application-version" content="1.1-beta">`，页脚网站地图旁也标着「1.1 beta」）。
- 文件夹名叫「六面交互原型」，但 **1.1 beta 已经是八页**，见第 4 节。

## 2. 哪些文件是当前版本

| 用途 | 路径 | 说明 |
|---|---|---|
| 离线版（当前 1.1 beta） | `outputs/六面交互原型/index.html` | 约 4.15 MB，图片、视频、字体都以 base64 内嵌，双击即可离线打开。构建脚本的直接产物。 |
| 发布版（当前 1.1 beta） | `work/ailifang/index.html` + `work/ailifang/assets/` | 由离线版打包而来：把内嵌素材拆成带内容哈希的独立文件，并把非 ASCII 字符转义，入口为 208,025 字节。已核对：对离线版重新执行同样的打包步骤，得到的 `index.html` 与此文件逐字节一致。 |
| 发布清单 | `work/filestation-manifest.json` | 记录发布文件的路径、大小和 SHA-256，共 58 项，全部与 `work/ailifang/` 中的文件一致。 |
| 线上预览 | https://dshdisk.acks.com.cn/ailifang/preview/1.1-beta/index.html | 2026-12-11 下载核对，与 `work/ailifang/index.html` 的 SHA-256 一致。 |
| 线上正式入口 | https://dshdisk.acks.com.cn/ailifang/index.html | 2026-12-11 下载核对，与 1.0 beta 回滚包里的 `work/ailifang/index.html` SHA-256 一致，即**仍是 1.0 beta**。 |
| 1.0 beta 回滚包 | `outputs/版本/AI立方-1.0-beta-回滚包.zip` | 1.0 beta 的封存快照，含当时的构建源码和发布文件。 |

版本管理脚本 `work/release_project.py` 生成的说明里写明：「文件站的 `ailifang/index.html` 保留 1.0 beta。独立入口 `ailifang/preview/1.1-beta/index.html` 提供新版预览。」上面的线上核对与此一致。

**不要直接手改生成出来的 HTML。** 离线版由 `work/build_six_editions.py` 生成，发布版由 `work/package_filestation.py` 从离线版生成；重新构建会覆盖对生成文件的手工修改。要改内容、结构或样式，请改第 5 节列出的源文件，然后重新构建。

## 3. 目录结构

```
.
├── README.md                      本文件
├── .gitignore
├── outputs/                       交付物、存档与审查材料
│   ├── 六面交互原型/               当前离线版 index.html，以及预览图、演示视频
│   ├── 全站内容存档/               AI立方-全站内容存档.md（原站文案存档）+ 素材/（原始图片、SVG）
│   ├── 网站插画/                   内容页、技术页两张插画原图 + 生成说明.md
│   ├── 参考Demo部件库/             参考 Demo 拆出的六个部件样例 + 设计拆解.md
│   ├── AI立方-参考Demo部件库.zip    上一目录的打包
│   ├── 版本/AI立方-1.0-beta-回滚包.zip
│   ├── AI立方-1.1-beta-Impeccable审查报告.md / .pdf
│   ├── AI立方-1.1-beta-审查修复与复测.md
│   └── *.jpg / *.png               设计对照图（箔面高光、团队卡片显影）
└── work/                          构建源码、脚本、中间快照与检查产物
    ├── build_six_editions.py       构建离线版
    ├── new_editions.py             内容页、技术页的模板（被 build_six_editions.py 调用）
    ├── team_liquid.py              生成团队页液态背景视频与封面（被构建调用，依赖 FFmpeg 与 vp31147-source.zip）
    ├── package_filestation.py      离线版 → 发布版
    ├── verify_filestation.py       核对线上预览与清单
    ├── check_vertical.py           八页阅读流程与导航检查
    ├── check_audit_fixes.py        审查七项修复的回归检查
    ├── release_project.py          版本封存脚本（见注意事项）
    ├── before-six-editions.html    构建离线版的底稿
    ├── rendered.html               原站渲染后的页面，构建时从中抽取原文
    ├── people.json                 13 位主理人与导师的资料
    ├── site-map.js                 八页坐标与滚动顺序
    ├── hero-cube.js, edition-reader.js, roster-portraits.js,
    │   reading-tour.js, site-footer.js / .html    构建时拼入的脚本与页脚片段
    ├── edition.css, reading.css, people-glass.css, site-footer.css,
    │   nav-cube.css, vertical-editions.css        构建时拼入的样式
    ├── vp31147-source.zip          磨砂玻璃素材包（Material Lab — Glass Edition）
    ├── serif-ofl.txt               Noto Serif SC 的 SIL OFL 许可文本
    ├── ailifang/                   发布版
    ├── before-*.html, home-before.html, build_editorial.py   早期阶段的快照与构建脚本
    ├── archive.py, capture.py      生成内容存档、抓取原站渲染结果的脚本
    ├── check_*.py, test_*.py, verify_community.py 等        各阶段的检查脚本
    ├── impeccable-audit/, impeccable-retest/      审查与复测的截图、数据和脚本
    └── *.png / *.jpg / *.mp4 / *.webm, *-capture/, preview-take/, scrolltide/   截图与录屏
```

## 4. 页面与路由

八个页面由 `work/site-map.js` 中的 `faces` 数组定义。`x`、`y` 是展开画布上的坐标，数组顺序就是滚动阅读顺序：

| 顺序 | id | 页面 | 画布坐标 (x, y) | 内容 |
|---|---|---|---|---|
| 1 | `home` | 首页 | (0, 0) | 杂志式标题、三枚立方体、「技术 / 内容 / 商业」切换、加入与团队入口 |
| 2 | `team` | 团队 | (0, 1) | 3 位主理人、10 位导师，深色液态玻璃卡片 |
| 3 | `events` | 活动 | (0, 2) | 线下活动与在线 Space，Global NEXT 2027 预告 |
| 4 | `join` | 加入 | (0, 3) | 入群流程、会员票券、微信二维码与文字联系入口 |
| 5 | `story` | 故事 | (0, 4) | 从「冲击万粉」到 AI立方，社群年表 |
| 6 | `services` | 商业 | (-1, 0) | 三条线介绍、社群子品牌入口 |
| 7 | `content` | 内容 | (0, -1) | 选题讨论插画、三段创作流程、播客入口 |
| 8 | `tech` | 技术 | (1, 0) | 工作坊插画、「技术工作台」三个选项 |

- 滚动顺序：**首页 → 团队 → 活动 → 加入 → 故事 → 商业 → 内容 → 技术**。
- 页面路由：`#home`、`#team`、`#events`、`#join`、`#story`、`#services`、`#content`、`#tech`。
- 详情阅读窗口（`<dialog class="folio-reader">`）用 `#页面/阅读项` 直达：
  - `#services/brands` 勇哥商单群 · 品牌墙（25 家品牌，9 类）
  - `#services/podcast` 《我用AI》播客
  - `#team/people` 主理人与导师名录
  - `#events/salons` 可可AI线下活动
  - `#events/space` Space 回放
  - `#join/benefits` 会员权益
  - `#join/wechat` 添加 Martina 的微信
- 每页内容放在 `<template id="页面id-layout">` 中；阅读窗口内容放在 `<template id="read-阅读项" data-owner="所属页面">` 中。脚本启动时把模板克隆进各页。
- 标有 `data-chapter` 的阅读模板还会作为章节追加在所属页面下方。
- 翻页方式：滚轮、方向键 / PageUp / PageDown、触屏滑动、顶部导航、右下角立方体展开图、页脚网站地图。页面较长时，先在页内滚动，到边缘后再翻页。
- 开场加载动画仍是**六面**立方体（`#arrival`），脚本注释写明「The logo loader has six physical faces even when the reading canvas grows」。从画布下方的页面（y>1）进入时，加载动画落到首页位置。
- 关闭 JavaScript 时，页面显示静态降级内容 `#basic-site`，含社群简介、微信名片链接、X 联系链接和保存二维码。

## 5. 构建

在**仓库根目录**执行：

```sh
python -X utf8 work/build_six_editions.py
python -X utf8 work/package_filestation.py
```

### 构建输入

`build_six_editions.py` 生成 `outputs/六面交互原型/index.html`，读取：

- 底稿 `work/before-six-editions.html`
- 原站渲染结果 `work/rendered.html`（抽取故事、服务、品牌、播客、活动、加入等原文）
- `work/people.json`
- `work/hero-cube.js` 替换首页立方体脚本
- `outputs/全站内容存档/素材/` 中的原始图片与 SVG
- `outputs/网站插画/` 中的两张插画（由 `new_editions.py` 处理）
- 拼入的脚本：`site-map.js`、`edition-reader.js`、`roster-portraits.js`、`site-footer.js`、`reading-tour.js`
- 拼入的样式：`edition.css`、`people-glass.css`、`site-footer.css`、`reading.css`、`nav-cube.css`、`vertical-editions.css`
- 页脚 `site-footer.html`
- 团队页液态背景：`team_liquid.py` 从 `vp31147-source.zip` 取材，用 FFmpeg 生成 `team-liquid.mp4` 和 `team-liquid.webp`（已有且比源更新时直接复用）
- 标题字体：从 `C:/Windows/Fonts/NotoSerifSC-VF.ttf` 按页面用字做子集

`package_filestation.py` 读取离线版，写出 `work/ailifang/index.html`、`work/ailifang/assets/*`，并更新 `work/filestation-manifest.json`。发布文件中的素材地址写死为 `https://dshdisk.acks.com.cn/ailifang/assets/...`。

### 依赖与平台注意事项

- 依赖：Python 3、beautifulsoup4、Pillow、fontTools、brotli、FFmpeg。浏览器检查另需 Playwright 与 Chrome。
- **字体路径写死为 Windows 路径** `C:/Windows/Fonts/NotoSerifSC-VF.ttf`。在非 Windows 环境构建时，需要改这一行，或准备同名字体。
- **检查脚本写死了 Chrome 路径** `C:\Program Files\Google\Chrome\Application\chrome.exe`，其他系统需要修改。
- 部分历史脚本引用了仓库外的路径，例如 `D:\AI³立方VI设计\...`、`C:\Users\jintaothom\Downloads\AI3_Community_Demo.html`。
- `release_project.py` 面向 `D:/AI³立方VI设计/版本管理` 这个本地 git 仓库，用于封存版本，日常构建不需要它。

### 打包脚本的兼容性问题（重要）

`package_filestation.py` 用 CSS 选择器查找 `<template>` 内部的元素，例如 `doc.select_one('#content-layout .chapter-art')`。**在 soupsieve 4.x 下这些选择器匹配不到 `<template>` 里的内容**，脚本会报 `TypeError: 'NoneType' object is not subscriptable`。soupsieve 3.0.4 及更早版本可以正常匹配。

处理办法：安装 `soupsieve<4`，或者把脚本里的 `select` / `select_one` 改成 `find_all` / `find`。本仓库**没有修改该脚本**。

### 可复现性

在 Linux 上用另一份 Noto Serif SC 可变字体重新构建，得到的离线版除三处内嵌二进制外与仓库中的一致：字体子集（字体版本不同）、一张 PNG（像素相同，编码不同）、团队背景视频（因文件时间变化被重新生成）。忽略 base64 内容后两者完全相同。

## 6. 本地预览

- 离线版：直接用浏览器打开 `outputs/六面交互原型/index.html`。
- 发布版：`work/ailifang/index.html` 引用的是线上素材地址，本地直接打开时看到的是线上素材。`check_audit_fixes.py` 默认（不加 `--live`）会拦截 `**/ailifang/**` 请求，改为返回本地 `work/ailifang/` 中的文件。

## 7. 检查

```sh
# 八页阅读流程、双向滚动顺序、触屏滑动、键盘、展开图直达、响应式
python -X utf8 work/check_vertical.py
python -X utf8 work/check_vertical.py <某个页面的 URL 或 file URI>   # 可选参数

# 审查七项修复的回归检查（默认用本地 work/ailifang/ 响应线上地址）
python -X utf8 work/check_audit_fixes.py
python -X utf8 work/check_audit_fixes.py --live      # 发布后检查线上预览

# 核对线上预览和素材的 SHA-256，并用 Chromium / WebKit / Firefox 检查八页
python -X utf8 work/verify_filestation.py
```

- 较早的检查脚本 `check_editorial.py`、`check_footer.py`、`check_card_foil.py`、`check_roster.py`、`check_reading_nav.py`、`check_six_editions.py`、`check_team_liquid.py`、`test_*.py`、`preview_home.py`、`record_*.py` 访问 `http://127.0.0.1:48731/`。仓库里没有启动这个本地服务的脚本，使用前需要自行在对应目录起服务。
- `check_vertical.py` 与 `check_illustrated_debug.py` 默认检查离线版。

## 8. 内容来源

- 文案：`outputs/全站内容存档/AI立方-全站内容存档.md`，归档于 2026-12-07，来源是原站 `D:\AI³立方VI设计\ai-lifang-website-source\aili-fang-wang-zhan.html`。其中按原站顺序保留了标题、文案、名单和按钮去向，并附人物方向标签。
- 图片：`outputs/全站内容存档/素材/`，包括 Logo、13 位人物头像、25 个合作品牌标识、播客封面、线下沙龙照片、微信二维码、三条线 SVG。
- 插画：`outputs/网站插画/`，生成提示词见其中的 `生成说明.md`。
- 参考设计：`outputs/参考Demo部件库/设计拆解.md`，说明参考 Demo 的部件如何取用，以及并入时要注意的样式作用域冲突（两份页面都用了 `--ink`、`--line`）。
- 微信联系链接 `https://u.wechat.com/...` 是构建脚本中注明的「The exact HTTPS destination encoded in the community's published QR card」。

## 9. 审查状态与已知问题

**审查报告**（`outputs/AI立方-1.1-beta-Impeccable审查报告.md`，2026-12-08，对应开发版本 `45cb26b`）：总分 12/20，确认 7 项问题，P0 0 项、P1 2 项、P2 4 项、P3 1 项。

| 编号 | 问题 |
|---|---|
| 01 · P1 | 首页启动时请求了其他页面的素材（56 个），首页被拖慢 |
| 02 · P1 | 入群只有扫码一条路径，缺少文字联系方式 |
| 03 · P2 | 窄屏下悬浮立方体遮住加入页二维码 |
| 04 · P2 | 展开地图的透明留白拦截点击，无法点击收起 |
| 05 · P2 | 键盘用户首次访问要多次 Tab 才能到正文 |
| 06 · P2 | 禁用 JavaScript 时停在加载层 |
| 07 · P3 | 新栏目颜色值分散，不便维护 |

报告同时认为视觉与交互的一致性通过，建议保留立方体眨眼、票券阴影、杂志式栏目标识等已成立的设计。

**复测**（`outputs/AI立方-1.1-beta-审查修复与复测.md`，2026-12-08，对应开发提交 `4f70515`）：七项均已修复并验收。首页冷启动请求的素材从 56 个降到 2 个。axe-core 复查 20 个状态，未报告自动违规项。

**复测中仍列出的边界：**

- 动态玻璃背景的逐帧对比度、真机读屏操作仍需人工检查。
- 移动端只做了浏览器视口模拟和合成触摸；实体 iPhone / Android、VoiceOver / TalkBack 未验证。
- 微信内添加好友、对方接收消息、后续入群需要真实账号参与，未做端到端验证。

**内容存档附录中待确认的两处：**

- 合作品牌标识：「AI 游戏」第一张卡的图片说明为 Alaya Lab，图中可见字样为 gear ZERO。
- 故事时间线：起点写作「2026 年 11 月 5 日」，2027 年 1 月的预告写有「把线上这一年多攒下的人和事」，两处时间跨度可在定稿时确认。

## 10. 其他注意点

- `work/ailifang/assets/` 中有两个字体文件 `editorial-7c7ba3cc71.woff2`、`editorial-c00f789175.woff2`，当前发布页没有引用，也不在发布清单中。前者也出现在 1.0 beta 回滚包里。它们作为历史文件保留。
- 本仓库**没有收录** `work/qr-tools/`：这是安装好的 Windows 版第三方库 zxing-cpp 3.2.1（含 `.pyd`、`.dll`），项目脚本没有引用它。
- `.gitignore` 忽略 `__pycache__/`、`*.pyc`、`.DS_Store`、`Thumbs.db`。
- 截图、录屏和早期 HTML 快照作为设计过程记录保留。

## 11. 建议的继续开发方式

1. 先打开离线版 `outputs/六面交互原型/index.html` 了解现状，再读审查与复测两份文档。
2. 修改源文件：页面内容改 `build_six_editions.py` / `new_editions.py` / `people.json`，布局坐标与顺序改 `site-map.js`，样式和交互改对应的 `.css` / `.js` 片段。
3. 依次运行 `build_six_editions.py`、`package_filestation.py`（注意 soupsieve 版本）。
4. 运行 `check_vertical.py` 和 `check_audit_fixes.py` 回归。
5. 发布预览时，按版本说明先上传清单中新出现的带哈希素材到 `ailifang/assets/`，再上传页面到预览入口；之后用 `verify_filestation.py` 核对。发布属于对外操作，需先得到 Thom 确认。
6. 跟进复测中列出的人工检查项，以及内容存档中两处待确认内容。
