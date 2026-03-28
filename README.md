# MacCleaner - MacOS 一键清理工具

MacCleaner 是一个用 Python 实现的 MacOS 系统清理命令行工具，可以帮助您一键清理系统缓存、日志文件和临时文件，释放磁盘空间。

## 功能特性

- 🔧 **一键清理**：快速清理常见的系统垃圾文件
- 📊 **磁盘统计**：显示清理前后的磁盘使用情况对比
- 📝 **操作日志**：记录清理过程的详细日志
- ⚡ **安全可靠**：只清理安全的缓存和日志文件
- 🚀 **全局命令**：可作为全局命令直接使用

## 安装方法

1. 克隆或下载项目到本地
2. 在项目目录中运行以下命令：
   ```bash
   pip install -e .
   ```

## 使用方法

安装完成后，您可以在任何地方使用 `maccleaner` 命令：

```bash
# 显示帮助信息
maccleaner --help

# 显示版本号
maccleaner --version

# 执行清理（会显示确认提示）
maccleaner

# 跳过确认直接清理
maccleaner --yes
```

## 清理内容

工具会清理以下目录的内容：
- 用户缓存目录 (~/Library/Caches)
- 系统缓存目录 (/Library/Caches)
- 用户日志目录 (~/Library/Logs)
- 系统日志目录 (/Library/Logs)
- 临时目录 (/private/tmp)
- 回收站 (~/.Trash)
- 浏览器缓存 (Chrome, Safari, Firefox)

## 日志文件

清理日志会保存到 `~/.maccleaner.log`（如果无法写入则保存到当前目录的 `maccleaner.log`）。

## 注意事项

- 某些系统目录可能需要 sudo 权限才能完全清理
- 建议定期运行以保持系统清洁
- 工具不会删除用户的个人数据文件
