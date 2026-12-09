适配 PhotoCraft **0.24.4**、VectorCraft **0.25.3**、DesignCraft **0.22.0** 的 Windows x64 简体中文补充。

- 补充更新遗留的译文，统一常用图像编辑、矢量绘图和排版术语。
- 发布数据保留上游许可证、署名及机器辅助译稿的覆盖说明。
- Windows 安装包由固定源码与字体构建，校验下载输入、程序版本、x64 架构、运行库依赖及补丁 SHA-256。
- 安装前请存储文档并关闭相应软件。运行包内 `Install.ps1` 安装，`Install.ps1 -Restore` 恢复原程序。
- 已更新到其他应用版本时，请勿套用本补丁。

请下载与软件名称对应的 ZIP，并核对 `SHA256SUMS.txt`。汉化的静态覆盖与本地文件操作验证见仓库 `docs/validation.md`。

长提示仍包含机器辅助译稿，动态拼接文本、部分引擎错误、插件和在线内容可能显示英文。汉化不改变软件现有功能与文件兼容性。

三个实际发布载荷已下载至 Windows 本机完成保存、关闭与重开验证，并核对 ZIP、载荷及 GitHub 资产摘要；本机安装哈希与发布载荷一致。[验证记录](https://github.com/skystart233-code/artcraft-zh-cn/blob/main/docs/validation.md)。
