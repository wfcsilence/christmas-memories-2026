<div align="center">

# Christmas Memories · 2026

**一座雪镇，一年回忆**

*An interactive Christmas diorama, a sleigh journey, and a year's shared memories.*

[进入圣诞小镇](https://wfcsilence.github.io/christmas-memories-2026/)　·　[轻享相册](https://wfcsilence.github.io/christmas-memories-2026/lite.html)　·　[十二版在线迭代](https://wfcsilence.github.io/christmas-memories-2026/versions/)　·　[版本说明](CHANGELOG.md)　·　[离线下载](https://github.com/wfcsilence/christmas-memories-2026/releases/latest)

[![圣诞小镇 V12 雪夜全景](docs/overview-night.jpg)](https://wfcsilence.github.io/christmas-memories-2026/)

`V12 · 小镇烟火`　`Blender`　`Three.js`　`WebGL`　`GitHub Pages`

</div>

## 关于这座小镇

以 2026 年的旅行回忆为灵感，将现实中的餐厅、植物园、欢乐谷、崇礼双镇、古寺、运河、渔港和海滩重新组合成一座可漫游的冬日微缩小镇。圣诞老人驾驶双鹿雪橇沿山谷道路逐站送礼，开启八本相册；集齐回忆后，在广场的圣诞树下拆开最后的来信。

这不是现实地图的比例复刻：建筑与景色以保留记忆中的代表性特征为主，地形、街巷与叙事路线经过重新设计。

## 在线体验

| 入口 | 适用场景 |
| --- | --- |
| [完整 3D 小镇](https://wfcsilence.github.io/christmas-memories-2026/) | 推荐桌面 Chrome / Edge，也支持具备 WebGL 的手机浏览器。 |
| [轻享相册](https://wfcsilence.github.io/christmas-memories-2026/lite.html) | 网络或图形性能有限时，无需下载 3D 模型即可完整浏览相册、来信和相框拍照。 |

- **跟随圣诞老人**：选择开场旅程，待圣诞老人放下礼物，点击礼盒或底部按钮翻开相册；在最后一页收好，继续下一站。
- **自由漫游**：桌面左键平移、右键旋转、滚轮缩放；触屏单指平移、双指缩放与旋转。点击地标或下方站点即可切换机位，返回全景继续探索。
- **拍照留念**：右下角明信片按钮可随时截取当前画面，包括相册、来信和景区景色；自动加上松绿金边、圣诞枝叶、邮戳、景点/场景标记与 `wfcsilence` 署名。预览后保存 PNG。
- **个性化**：切换白天 / 夜晚、自动 / 精细 / 流畅画质、动画、音效与路线。若 WebGL 不可用，可选轻享模式。
- **手机**：竖持时应用布局自动在屏幕内横向呈现，无需用户改变系统旋转锁定；已横持的手机与电脑按原方向显示。V12.0.1 优化手机横向欢迎页为自适应双栏，进入旅程与自由漫游按钮保持完整可见。手机浏览器可能需要手动长按保存图片；请优先使用系统浏览器。

> GitHub Pages 是在线版：界面、几何压缩包和相册图片分别加载，照片在打开页面时按需读取。首次加载 3D 环境需下载约 20 MiB 无损压缩模型；等待时可以切换轻享模式。离线版也可由 [Release](https://github.com/wfcsilence/christmas-memories-2026/releases/latest) 下载，解压后直接打开 HTML。

## 画面一览

| 雪夜 | 雪日 |
| --- | --- |
| ![夜间全景](docs/overview-night.jpg) | ![日间全景](docs/overview-day.jpg) |
| **星愿广场** | **冬日暖房** |
| ![星愿广场](docs/christmas-square.jpg) | ![植物园温室](docs/greenhouses.jpg) |
| **鎏金旋梦** | **云岭双城** |
| ![欢乐谷](docs/amusement-park.jpg) | ![山岭风轮与索道](docs/mountain-resorts.jpg) |
| **翠微禅雪** | **银杏书洲** |
| ![寺院与雪山](docs/temples.jpg) | ![城市图书馆](docs/library.jpg) |
| **彩湾渔港** | **听涛杉径** |
| ![海滨渔港](docs/harbour.jpg) | ![日照海岸](docs/beach.jpg) |
| **圣诞雪橇** | **山间烟花** |
| ![圣诞雪橇](docs/sleigh.jpg) | ![多点烟花](docs/fireworks.jpg) |

### 拍照样张

![圣诞纪念明信片](docs/postcard-sample.png)

## 八份回忆与终章

| 站点 | 主题 | 场景元素 |
| --- | --- | --- |
| 01 烛窗初遇 | MOWU 餐厅 | 木屋、窗灯、烛光与节日门廊 |
| 02 暖翠花房 | 国家植物园 | 三座温室、玻璃玫瑰园、林荫古寺 |
| 03 鎏金旋梦 | 欢乐谷 | 旋转木马、过山车、胡桃夹子 |
| 04 云岭双城 | 太舞、富龙及翠云山 | 钟楼、山间索道、风力发电机 |
| 05 翠微禅雪 | 法海寺与模式口 | 双进殿、古街、雪中灯影 |
| 06 银杏书洲 | 通州 | 城市图书馆、大运河博物馆与桥 |
| 07 彩湾渔港 | 大连 | 渔人码头、东港海滨平台及喷泉 |
| 08 听涛杉径 | 日照 | 海岸、帆船、沙滩椅与沙塑 |
| 09 星愿广场 | 圣诞节终章 | 大圣诞树、礼物、来信 |

## V12 的设计与实现

- Blender 原生三维建模、GLB 模型和独立相机/路径数据；可运行的旋转木马、过山车、索道和风轮。
- 圣诞老人、两只麋鹿、独立缰绳、弧形雪橇；沿真实曲线送礼和转身返回。
- 昼夜统一照明、基于发光体的柔晕、冰面与海面着色器、雪花和烟囱白烟；七处烟花独立随机绽放。
- 双页相册、3D 纸页开封和翻页、双层信封开启；全部 70 张回忆照片与最后的信件。
- 手机横屏布局、可调画质、轻享模式、明信片式高清拍摄和下载。

项目历经十二次主要迭代：从空间定景到完整送礼叙事，再到角色、灯光、昼夜、沿街细节、烟花风轮与拍照交互。完整过程见 [CHANGELOG.md](CHANGELOG.md)，实现结构与兼容性说明见 [Architecture](docs/architecture.md)。

## 十二代迭代展示

![十二代真实场景截图](docs/history/iterations.jpg)

[打开十二代历史展示页](https://wfcsilence.github.io/christmas-memories-2026/versions/)　·　[每版详细说明](CHANGELOG.md)　·　[各版 Release](https://github.com/wfcsilence/christmas-memories-2026/releases)

V1–V11 保留当时三维场景、相机与交互；V6 起同时保留轻享版。历史页面各自加载对应的压缩模型，统一使用已经授权公开的相册照片及最终信件，不发布早期私人信稿、照片原件或私人测试截图。当前首页和最新 Release 始终是 V12.0.1。

## 本地开发和构建

本仓库已经包含静态构建产物，无需安装依赖即可运行：

```bash
python -m http.server 8000
```

浏览器访问 `http://localhost:8000/`（完整 3D）或 `http://localhost:8000/lite.html`（轻享）。请使用 HTTP 方式而非双击网页，因为在线版采用独立模型资源和按需图片。

如果需要重新打包网页代码：

```bash
npm install
npm run build
```

- `index.html` / `lite.html`：横屏适配入口；同源内嵌应用。
- `app.html` / `app-lite.html`：生成后的完整应用页面与轻享页面。
- `assets/town.glb.gz`：Gzip 无损压缩的 3D 模型；运行时解包。`assets/route.json`：相机、道路与动态轨迹数据。
- `assets/photos/`：已处理的网页相册图片（分站点按需载入）；`assets/previews/`：昼夜实景预览。
- `assets/postcard/`：已设计的明信片印记及字样；`src/postcard.js`：截图拼合与输出。
- `src/town.js`、`src/fallback.js`、`src/viewer.html`、`src/orientation.html`：WebGL、轻享、交互模板和屏幕适配源文件。
- `src/town.py`：Blender 5.3.1 程序化建模源脚本。若要重做模型，请先备份编辑成果；脚本中的楷体路径需按本机操作系统调整，不提供系统字体文件。
- `scripts/build.cjs`：打包静态网页。
- `docs/`：实拍式 3D 场景预览、明信片样张及十二代历史截图。
- `versions/`：V1–V11 的历史网页、独立渲染器和共享压缩资源；V12 始终是根目录的在线最新版。

### 检查说明

V12 曾针对九站礼物位置、烟囱口、缰绳空间、模型间距及桌面和模拟手机交互做抽样验证。它是一份细致的个人创作，不能承诺所有自由机位和每一帧完全无穿插，也不承诺所有手机的相同帧率或浏览器兼容性。真实手机和微信内置浏览器未覆盖完整测试；如遇性能问题建议轻享模式。

## 创作说明

- 创作者及策划：[wfcsilence](https://github.com/wfcsilence)
- AI 协作开发、建模/交互、测试：[Codex](https://github.com/codex)
- 基于 Blender、Three.js（MIT）与 html2canvas（MIT）构建，依赖许可见 [docs/third-party](docs/third-party)。
- 现实地标只作艺术化微缩表达，与景区或机构的官方产品无关。
- 相册、来信及音频仍为纪念项目内容。公开可浏览不代表对作品及照片授予二次传播或商用许可；本仓库未默认附加整项目开源许可证。

<div align="center">

**Merry Christmas · 2026**

</div>
