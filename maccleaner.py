#!/usr/bin/env python3
"""
MacCleaner - 一键清理MacOS系统的命令行工具
功能包括：清理缓存文件、日志文件、临时文件等
"""

import os
import shutil
import logging
import argparse
import datetime
import subprocess
from typing import List, Tuple
from pathlib import Path

# 配置日志
LOG_FILE = os.path.expanduser("~/.maccleaner.log")
# 尝试创建日志文件，如果失败则使用当前目录的日志文件
try:
    # 测试是否有权限写入用户主目录
    with open(LOG_FILE, 'a') as f:
        pass
except (PermissionError, OSError):
    LOG_FILE = os.path.join(os.getcwd(), "maccleaner.log")

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class MacCleaner:
    def __init__(self):
        self.user_home = os.path.expanduser("~")
        self.cleaned_size = 0
        self.dirs_to_clean = [
            # 用户缓存目录
            os.path.join(self.user_home, "Library", "Caches"),
            # 系统缓存目录
            "/Library/Caches",
            # 用户日志目录
            os.path.join(self.user_home, "Library", "Logs"),
            # 系统日志目录
            "/Library/Logs",
            # 临时目录
            "/private/tmp",
            # 用户临时目录
            os.path.join(self.user_home, ".Trash"),
            # 浏览器缓存
            os.path.join(self.user_home, "Library", "Caches", "Google", "Chrome"),
            os.path.join(self.user_home, "Library", "Caches", "com.apple.Safari"),
            os.path.join(self.user_home, "Library", "Caches", "Firefox"),
            # 下载目录（可选）
            # os.path.join(self.user_home, "Downloads"),
        ]

    def get_disk_usage(self, path: str = "/") -> Tuple[int, int, int]:
        """获取指定路径的磁盘使用情况"""
        stat = shutil.disk_usage(path)
        return stat.total, stat.used, stat.free

    def format_size(self, size_bytes: int) -> str:
        """将字节转换为人类可读的格式"""
        if size_bytes == 0:
            return "0 B"
        size_names = ["B", "KB", "MB", "GB", "TB"]
        from math import log
        i = int(log(size_bytes, 1024))
        p = 1024 ** i
        s = round(size_bytes / p, 2)
        return f"{s} {size_names[i]}"

    def get_directory_size(self, path: str) -> int:
        """计算目录的总大小"""
        total_size = 0
        for dirpath, dirnames, filenames in os.walk(path):
            for f in filenames:
                fp = os.path.join(dirpath, f)
                if not os.path.islink(fp):
                    try:
                        total_size += os.path.getsize(fp)
                    except (PermissionError, OSError):
                        continue
        return total_size

    def clean_directory(self, path: str) -> int:
        """清理指定目录的内容"""
        cleaned_size = 0
        if not os.path.exists(path):
            logger.warning(f"目录不存在: {path}")
            return 0

        try:
            for item in os.listdir(path):
                item_path = os.path.join(path, item)
                try:
                    if os.path.isfile(item_path) or os.path.islink(item_path):
                        size = os.path.getsize(item_path)
                        os.unlink(item_path)
                        cleaned_size += size
                        logger.debug(f"删除文件: {item_path} ({self.format_size(size)})")
                    elif os.path.isdir(item_path):
                        size = self.get_directory_size(item_path)
                        shutil.rmtree(item_path)
                        cleaned_size += size
                        logger.debug(f"删除目录: {item_path} ({self.format_size(size)})")
                except (PermissionError, OSError, IsADirectoryError) as e:
                    logger.warning(f"无法删除 {item_path}: {e}")
                    continue
        except PermissionError:
            logger.warning(f"没有权限访问目录: {path}")
        
        return cleaned_size

    def run(self):
        """运行清理过程"""
        logger.info("=" * 60)
        logger.info("MacCleaner 一键清理工具启动")
        logger.info("=" * 60)

        # 显示清理前的磁盘使用情况
        total, used_before, free_before = self.get_disk_usage()
        logger.info(f"磁盘总大小: {self.format_size(total)}")
        logger.info(f"清理前 - 已使用: {self.format_size(used_before)}, 可用: {self.format_size(free_before)}")
        logger.info("-" * 60)

        # 执行清理
        total_cleaned = 0
        for dir_path in self.dirs_to_clean:
            logger.info(f"正在清理: {dir_path}")
            cleaned = self.clean_directory(dir_path)
            total_cleaned += cleaned
            if cleaned > 0:
                logger.info(f"  清理了: {self.format_size(cleaned)}")

        # 显示清理后的磁盘使用情况
        total, used_after, free_after = self.get_disk_usage()
        logger.info("-" * 60)
        logger.info(f"清理后 - 已使用: {self.format_size(used_after)}, 可用: {self.format_size(free_after)}")
        logger.info(f"总共清理了: {self.format_size(total_cleaned)}")
        logger.info("=" * 60)
        logger.info("清理完成！")
        logger.info(f"详细日志已保存到: {LOG_FILE}")

def main():
    parser = argparse.ArgumentParser(description='MacCleaner - 一键清理MacOS系统')
    parser.add_argument('-v', '--version', action='version', version='MacCleaner v1.0.0')
    parser.add_argument('-y', '--yes', action='store_true', help='跳过确认直接清理')
    
    args = parser.parse_args()
    
    if not args.yes:
        response = input("是否开始清理系统缓存和日志文件？(y/N): ")
        if response.lower() not in ['y', 'yes']:
            print("操作已取消")
            return
    
    cleaner = MacCleaner()
    cleaner.run()

if __name__ == "__main__":
    main()
