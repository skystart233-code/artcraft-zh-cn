# ArtCraft 简体中文补丁

面向 **PhotoCraft、VectorCraft、DesignCraft Windows 桌面版**的社区汉化补充。补齐更新遗留的英文，逐项统一图层、蒙版、混合模式、文字、路径、描摹、框架和排版术语，尽量贴近 Adobe 用户熟悉的中文用法。

[下载补丁](../../releases/latest) · [术语表](terminology.tsv) · [验证记录](docs/validation.md) · [从源码构建](#从源码构建)

本项目是独立的社区修改，与 Adobe 或 ArtCraft 无隶属关系。

## 适用版本

| 软件 | 补丁对应版本 | 上游开源项目 |
|---|---|---|
| PhotoCraft | **0.24.4** | [storytold/photocraft](https://github.com/storytold/photocraft) |
| VectorCraft | **0.25.3** | [storytold/vectorcraft](https://github.com/storytold/vectorcraft) |
| DesignCraft | **0.22.0** | [storytold/designcraft](https://github.com/storytold/designcraft) |

版本必须匹配。上游程序将语言表编译在可执行文件内，因此本补丁通过替换对应版本的 GUI 可执行程序生效。官方更新可能覆盖本地修改；新版本需要重新适配，不能直接套用旧二进制补丁。

语言数据及确切源码、字体版本固定在 [manifest.json](manifest.json)。PhotoCraft 使用 [craft-i18n](https://github.com/storytold/craft-i18n) 的共享语言表，VectorCraft 使用应用内 TSV，DesignCraft 使用独立的中文补充查找表。

## 安装与恢复

1. 先安装表中对应版本的官方 Windows x64 软件。
2. 从 Releases 下载该软件的补丁 ZIP，核对 `SHA256SUMS.txt` 后解压。
3. 存储文档，正常关闭该软件。
4. 在解压目录打开 PowerShell，执行：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\Install.ps1
```

安装脚本会检查版本和校验值、备份原程序，然后替换 GUI 可执行文件。工作区、快捷键和用户文档不由此脚本修改。Windows 若要求写入安装目录的权限，请在管理员 PowerShell 中执行；脚本不会主动结束运行中的编辑器。

便携版或有多个安装位置时，显式指定目录：

```powershell
.\Install.ps1 -InstallDir 'D:\Apps\PhotoCraft'
```

恢复原版时，关闭软件后运行：

```powershell
.\Install.ps1 -Restore
```

原程序备份位于安装目录内的 `zh-cn-backups/<版本>/`。当软件已更新为不同版本时，脚本拒绝用旧备份覆盖它。

首次打开后，在软件首选项的界面语言中选择“简体中文”；已经选择中文的用户无需重复设置。

## 译文与覆盖范围

- 优先复用相同英文及上下文的上游开源中文。
- 其余条目采用机器辅助初稿；核心专业术语、菜单和占位符经过语义复核与纠正。
- 长提示和开发错误信息没有全部逐句复核，可能仍需调整。欢迎提交具体英文、所在面板和建议译文。
- 用户文档、图层名、预设名、命令 ID、RGB/CMYK、文件格式与技术名称保留为数据。
- 动态拼接文本、部分引擎错误、第三方插件和在线内容仍可能显示英文。

汉化没有增加软件尚未实现的编辑功能。文件兼容性和编辑能力以各软件当前实现为准。

没有提取或复制 Adobe 程序中的语言资源、图标、字体或其他安装资产。公开帮助文档仅用于核对常用专业术语，参考链接见 [NOTICE](NOTICE)。

## 从源码构建

需要 Windows x64、Python 3.12+、Rust 1.95.0 和 Visual Studio C++ 构建工具。首次构建会下载固定版本源码、字体及 Rust 依赖，可能耗时一小时以上，并占用较多磁盘空间；建议在空间充足的盘上构建。

```powershell
rustup toolchain install 1.95.0 --profile minimal
python .\scripts\validate.py
pwsh -NoProfile -File .\scripts\build.ps1
```

脚本校验输入压缩包的 SHA-256，在 `_work/` 中解压并应用语言表，编译结果放到 `dist/<软件>/`。MSVC 使用 UTF-8 读取生成的 C/C++ 文件，以支持中文项目路径。源码与依赖的锁定文件保持不变；release 构建关闭 LTO，使用 16 个 codegen units，并按上游 Windows 打包方式静态链接 C 运行库。

只构建一个软件：

```powershell
pwsh -NoProfile -File .\scripts\build.ps1 -Apps photocraft
```

本地修改构建没有上游发布者的数字签名。它与表中版本的应用代码保持一致，修改范围是语言表及 DesignCraft 的中文查找入口。

公开 Release 安装包由仓库的 **Windows release** 工作流生成，使用通用构建路径，并检查 x64 架构及额外 Visual C++ DLL 依赖。工作流只由仓库维护者手动运行：先创建草稿 Release，三个构建都成功后才公开附件。

## 更新与贡献

先核对新版本的英文键及上下文，再适配语言表、源码固定版本和压缩包校验值。`scripts/validate.py` 检查重复键、占位符、复数形式、菜单省略号、转义与当前静态扫描记录；静态记录不能代替新版本的实际界面检查。

请在 Issue 中注明软件、版本、操作路径和仍显示英文或译文不当的位置。提交修改前应运行校验，并在实际窗口中检查缺字和文字截断。

可搭配独立的 [DesignCraft 仿 Illustrator 工作区与快捷键主题包](https://github.com/skystart233-code/designcraft-illustrator-theme)。该预设与本汉化补丁分开维护，其原记录测试版本为 0.17.2；此处未验证它在 0.22.0 的全部映射。

## 许可

汉化数据与本项目脚本采用 **MIT OR Apache-2.0**。保留上游及复用译文的版权、许可与署名，见 `third-party/` 和 `NOTICE`。补丁包内包含相应程序与字体的许可文件。产品名称用于说明兼容对象与使用习惯。
