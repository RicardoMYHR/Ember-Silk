# Ember Silk 柔性剥离

一套 Blender 几何节点方向性溶解工具。让薄片从边缘逐点翘起、向外膨胀并卷曲散开，支持静态网格和蒙皮角色。

> **官方免费获取与授权说明（请先阅读）**
> 本插件仅在个人网站 **[monsterk-vfx.icu](https://monsterk-vfx.icu/)** 与 **[GitHub 发布页](https://github.com/RicardoMYHR/Ember-Silk/releases)** 由作者免费提供。**如果你是通过其他渠道获得本插件，该副本属于盗卖或未授权转载，请勿购买，欢迎向作者举报。**
>
> 本插件及其安装包、源代码、节点组、预设、素材和文档**仅限个人学习、研究与非商业测试使用**。未经作者事先书面许可，**禁止任何商业使用、转售、代卖、盗卖、付费分发、公开转载、二次分发或冒充原创**。商业授权、团队使用、二次开发或侵权举报请联系作者（[B 站空间](https://space.bilibili.com/478046887) / [GitHub](https://github.com/RicardoMYHR/Ember-Silk)）。完整条款见 [LICENSE.md](LICENSE.md)，每个下载包内也附有同一份协议。

![原版与柔性剥离同步对照](Preview/Peel_Compare.png)

## 从这里开始

- [图文手册与技术原理（WPS / Word，42 页）](<Ember Silk 柔性剥离使用手册与技术原理.docx>)
- [Blender 操作指南](使用说明.md)
- [七幕效果预览](Preview/EmberVeil_Silk.mp4) 和 [剥离慢放对比](Preview/Peel_Compare.mp4)
- [UE 5.6 导入与材质说明](UE/导入说明.md)

用 Blender 5.3.1 打开 EmberVeil_Silk.blend，切换到「01 赤潮」，播放第 15 至 36 帧。要套用到自己的模型，可从磁盘安装 EmberSilk_Tools.zip，或从 Silk_Library.blend 追加节点组。

五套预设包括赤潮、霜裂、烬旋、星爆、归烬。角色和箭头场景演示离体姿态记录与手动切面。UE 目录含两条已烘焙缓存及配套材质。

![七幕效果总览](Preview/Overview.png)

## 授权与使用范围

- **官方免费渠道**：仅个人网站 [monsterk-vfx.icu](https://monsterk-vfx.icu/) 和 [GitHub 发布页](https://github.com/RicardoMYHR/Ember-Silk/releases)。其他渠道（网盘、群组、电商、付费下载站、二手交易等）获得的副本均属盗卖或未授权转载，请勿购买。
- **允许**：个人学习、研究、非商业测试和个人非商业项目；个人设备安装使用；为学习研究阅读和修改源代码（修改版本仍受本协议约束）。
- **禁止**：商业使用、出售、转售、代卖、付费分发、付费课程或教程捆绑、付费服务、外包接单交付、商业项目制作、企业内部生产使用。
- **禁止**：盗卖、倒卖、破解后倒卖、改名换皮、冒充原创；未经授权公开转载、上传、分发本插件的全部或部分文件；删除或遮盖版权、署名、授权说明；绕过授权确认措施。
- **需要商业授权**：商业使用、团队使用、二次开发后商业发布，请先联系作者取得书面许可。联系方式：[B 站空间](https://space.bilibili.com/478046887) / [GitHub Issues](https://github.com/RicardoMYHR/Ember-Silk/issues)。
- 完整法律条款以 [LICENSE.md](LICENSE.md) 为准（中文版本优先）。

Blender 中安装插件后，可在 3D 视图 N 面板的「Ember Silk → 关于与授权」中查看上述信息。
