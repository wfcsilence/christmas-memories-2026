# 版本迭代记录 · Christmas Memories 2026

> 本文依据十二个本地历史版本及其说明整理。V1–V4 为尚未接入个人相册和来信的场景/漫游阶段；V5 起完成叙事交互。版本号是创作过程，不是对 Git 提交时间的倒填。

| 版本 | 主题 | 主要进展 |
| --- | --- | --- |
| **V1** | 雪镇定景 | 确立冬日微缩小镇的整体地形、九个地标与相机、八段道路与雪橇停靠位置；形成空间样稿与自由漫游预览。 |
| **V2** | 灯火河湾 | 在初始场景中进一步充实地标建筑与河湾、灯光、道路几何；对道路净空和模型间距进行审看。 |
| **V3** | 冬夜漫游 | 九个景点可点选、八段路线完整实走，修正建筑/树冠/路灯/桥头干涉和相机位置；补充东港会展曲面与沿河细节。 |
| **V4** | 雪夜橱窗 | 过山车、索道、游乐设施加入真实动态，形成主路与环路；处理寺院台阶、共面问题、山脊及连续路线。 |
| **V5** | 雪橇来信 | 圣诞老人、双鹿雪橇及真实送礼流程接入；八本相册、35 个双页与星愿广场终章；声景和互动礼盒。 |
| **V6** | 圣诞礼物 | 独立礼物开场、景点专属纹章、地点说明与来信重读；增加完整 3D 与轻享页面，保留离线体验。 |
| **V7** | 冬日精修 | 角色和麋鹿细化、自然下车/转身、九站台阶与建筑门前接合；玫瑰园、寺院钟亭、波浪与优化画质。 |
| **V8** | 雪夜光影 | 三间区别化温室、林中观景亭、日照沙塑、冰河与统一海面；改进寺院、远近光晕、双页尺寸与信件排版。 |
| **V9** | 星灯圣诞 | 玻璃玫瑰暖房、植物与寺院间距、灯光泛光、松枝花环、道路入口；改进相册过渡。 |
| **V10** | 昼夜星愿 | 温室土壤与灯条、寺院双扇门、固定光源、白天/夜晚两套场景、山间烟花、礼物颜色一致与弯曲纸缘翻页。 |
| **V11** | 圣诞街灯 | 统一 42 盏路灯、8 组星灯花环、植物铭牌、码头救生与系缆设施；相册开封页稳定、信封两步开启。 |
| **V12** | 小镇烟火 | 重做圣诞老人、雪橇与麋鹿外形、各自两根独立缰绳；27 个烟囱开口冒白烟；东港喷泉挪至海滨，邮筒、雪人、胡桃夹子等小景重新布局；山脊新增 4 台旋转风机，7 处烟花非顺序同时绽放；加入明信片拍照与手机横屏适配；构建在线分资源加载版。 |

## V12 最终发布

- 全部网页图形与叙事都沿用最终 V12：一站一份回忆，而非展示性替换。
- 在线入口拆为完整 3D 和不加载模型的轻享版，按需加载照片。
- 移动设备竖持时将逻辑视口自动横向布局，桌面视图维持正常。
- 明信片截图支持景点漫游、相册及来信，保留圣诞邮戳、标题、署名。

V1–V11 的历史场景与交互已在线补录；V5 起统一引用当前已授权公开的相册与最终来信，不额外归档旧信稿或照片原件。各历史 Release 随附规范化离线包。

## V12.0.1 · 手机欢迎页布局补丁

- 手机横屏或竖持自动横屏时，欢迎页采用双栏身份与内容布局；主标题和旅程操作不再相互挤压，入口完整可见。
- 保留桌面欢迎页、全部相册和来信、模型与拍照功能。此补丁属于 V12，不新增作品迭代编号。

## 历史版本在线体验

[十二代历史展示页](https://wfcsilence.github.io/christmas-memories-2026/versions/) · 历史版本提交为补录，原有 V12.0.1 主站不会降级。

| 版本 | 在线 3D | 轻享 | 发布说明与下载 |
| --- | --- | --- | --- |
| V1 · 雪镇定景 | [体验](https://wfcsilence.github.io/christmas-memories-2026/versions/v1.0.0/) | — | [Release](https://github.com/wfcsilence/christmas-memories-2026/releases/tag/v1.0.0) |
| V2 · 灯火河湾 | [体验](https://wfcsilence.github.io/christmas-memories-2026/versions/v2.0.0/) | — | [Release](https://github.com/wfcsilence/christmas-memories-2026/releases/tag/v2.0.0) |
| V3 · 冬夜漫游 | [体验](https://wfcsilence.github.io/christmas-memories-2026/versions/v3.0.0/) | — | [Release](https://github.com/wfcsilence/christmas-memories-2026/releases/tag/v3.0.0) |
| V4 · 雪夜橱窗 | [体验](https://wfcsilence.github.io/christmas-memories-2026/versions/v4.0.0/) | — | [Release](https://github.com/wfcsilence/christmas-memories-2026/releases/tag/v4.0.0) |
| V5 · 雪橇来信 | [体验](https://wfcsilence.github.io/christmas-memories-2026/versions/v5.0.0/) | — | [Release](https://github.com/wfcsilence/christmas-memories-2026/releases/tag/v5.0.0) |
| V6 · 圣诞礼物 | [体验](https://wfcsilence.github.io/christmas-memories-2026/versions/v6.0.0/) | [轻享](https://wfcsilence.github.io/christmas-memories-2026/versions/v6.0.0/lite.html) | [Release](https://github.com/wfcsilence/christmas-memories-2026/releases/tag/v6.0.0) |
| V7 · 冬日精修 | [体验](https://wfcsilence.github.io/christmas-memories-2026/versions/v7.0.0/) | [轻享](https://wfcsilence.github.io/christmas-memories-2026/versions/v7.0.0/lite.html) | [Release](https://github.com/wfcsilence/christmas-memories-2026/releases/tag/v7.0.0) |
| V8 · 雪夜光影 | [体验](https://wfcsilence.github.io/christmas-memories-2026/versions/v8.0.0/) | [轻享](https://wfcsilence.github.io/christmas-memories-2026/versions/v8.0.0/lite.html) | [Release](https://github.com/wfcsilence/christmas-memories-2026/releases/tag/v8.0.0) |
| V9 · 星灯圣诞 | [体验](https://wfcsilence.github.io/christmas-memories-2026/versions/v9.0.0/) | [轻享](https://wfcsilence.github.io/christmas-memories-2026/versions/v9.0.0/lite.html) | [Release](https://github.com/wfcsilence/christmas-memories-2026/releases/tag/v9.0.0) |
| V10 · 昼夜星愿 | [体验](https://wfcsilence.github.io/christmas-memories-2026/versions/v10.0.0/) | [轻享](https://wfcsilence.github.io/christmas-memories-2026/versions/v10.0.0/lite.html) | [Release](https://github.com/wfcsilence/christmas-memories-2026/releases/tag/v10.0.0) |
| V11 · 圣诞街灯 | [体验](https://wfcsilence.github.io/christmas-memories-2026/versions/v11.0.0/) | [轻享](https://wfcsilence.github.io/christmas-memories-2026/versions/v11.0.0/lite.html) | [Release](https://github.com/wfcsilence/christmas-memories-2026/releases/tag/v11.0.0) |
| V12 · 小镇烟火 | [体验](https://wfcsilence.github.io/christmas-memories-2026/) | [轻享](https://wfcsilence.github.io/christmas-memories-2026/lite.html) | [Release](https://github.com/wfcsilence/christmas-memories-2026/releases/tag/v12.0.1) |
