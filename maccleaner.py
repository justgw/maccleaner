#!/usr/bin/env python3
import os
import sys
import shutil
import logging
import argparse
from datetime import datetime
import subprocess

class MacCleaner:
    def __init__(self, log_file=None):
        self.home_dir = os.path.expanduser("~")
        self.log_file = log_file or os.path.join(self.home_dir, ".maccleaner.log")
        self.setup_logging()
        self.cleanup_paths = self.get_cleanup_paths()

    def setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.log_file),
                logging.StreamHandler(sys.stdout)
            ]
        )
        self.logger = logging.getLogger(__name__)

    def get_cleanup_paths(self):
        paths = {
            "user_cache": os.path.join(self.home_dir, "Library", "Caches"),
            "user_logs": os.path.join(self.home_dir, "Library", "Logs"),
            "system_cache": "/Library/Caches",
            "system_logs": "/Library/Logs",
            "trash": os.path.join(self.home_dir, ".Trash"),
            "downloads": os.path.join(self.home_dir, "Downloads"),
            "browser_cache": os.path.join(self.home_dir, "Library", "Caches", "Google", "Chrome"),
            "safari_cache": os.path.join(self.home_dir, "Library", "Caches", "com.apple.Safari"),
            "mail_downloads": os.path.join(self.home_dir, "Library", "Containers", "com.apple.mail", "Data", "Library", "Mail Downloads"),
            "spotlight": "/private/var/folders",
            "xcode_derived": os.path.join(self.home_dir, "Library", "Developer", "Xcode", "DerivedData"),
            "xcode_archives": os.path.join(self.home_dir, "Library", "Developer", "Xcode", "Archives"),
            "ios_backups": os.path.join(self.home_dir, "Library", "Application Support", "MobileSync", "Backup"),
            "ios_logs": os.path.join(self.home_dir, "Library", "Logs", "CrashReporter", "MobileDevice")
        }
        return paths

    def get_directory_size(self, path):
        total_size = 0
        try:
            for dirpath, dirnames, filenames in os.walk(path):
                for filename in filenames:
                    file_path = os.path.join(dirpath, filename)
                    try:
                        if not os.path.islink(file_path):
                            total_size += os.path.getsize(file_path)
                    except (OSError, PermissionError):
                        continue
        except (OSError, PermissionError):
            pass
        return total_size

    def format_size(self, size_bytes):
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.2f} KB"
        elif size_bytes < 1024 * 1024 * 1024:
            return f"{size_bytes / (1024 * 1024):.2f} MB"
        else:
            return f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"

    def get_total_size(self):
        total_size = 0
        for path_name, path in self.cleanup_paths.items():
            if os.path.exists(path):
                total_size += self.get_directory_size(path)
        return total_size

    def clean_path(self, path, path_name):
        cleaned_size = 0
        if not os.path.exists(path):
            self.logger.info(f"路径不存在: {path_name} - {path}")
            return 0

        self.logger.info(f"开始清理: {path_name} - {path}")
        
        try:
            if os.path.isdir(path):
                for item in os.listdir(path):
                    item_path = os.path.join(path, item)
                    try:
                        item_size = self.get_directory_size(item_path)
                        if os.path.isfile(item_path) or os.path.islink(item_path):
                            os.unlink(item_path)
                            cleaned_size += item_size
                        elif os.path.isdir(item_path):
                            shutil.rmtree(item_path)
                            cleaned_size += item_size
                        self.logger.info(f"已删除: {item_path} ({self.format_size(item_size)})")
                    except (OSError, PermissionError) as e:
                        self.logger.warning(f"无法删除 {item_path}: {e}")
            else:
                item_size = os.path.getsize(path)
                os.unlink(path)
                cleaned_size += item_size
                self.logger.info(f"已删除: {path} ({self.format_size(item_size)})")
        except (OSError, PermissionError) as e:
            self.logger.error(f"清理 {path} 时出错: {e}")
        
        return cleaned_size

    def clean_all(self):
        self.logger.info("=" * 60)
        self.logger.info("开始 macOS 清理工具")
        self.logger.info("=" * 60)
        
        pre_clean_size = self.get_total_size()
        self.logger.info(f"清理前总大小: {self.format_size(pre_clean_size)}")
        
        total_cleaned = 0
        for path_name, path in self.cleanup_paths.items():
            cleaned = self.clean_path(path, path_name)
            total_cleaned += cleaned
        
        post_clean_size = self.get_total_size()
        freed_space = pre_clean_size - post_clean_size
        
        self.logger.info("=" * 60)
        self.logger.info("清理完成")
        self.logger.info("=" * 60)
        self.logger.info(f"清理前总大小: {self.format_size(pre_clean_size)}")
        self.logger.info(f"清理后总大小: {self.format_size(post_clean_size)}")
        self.logger.info(f"释放空间: {self.format_size(freed_space)}")
        self.logger.info(f"日志文件位置: {self.log_file}")
        
        return {
            "pre_clean_size": pre_clean_size,
            "post_clean_size": post_clean_size,
            "freed_space": freed_space
        }

    def list_cleanup_paths(self):
        print("\n可清理的路径:")
        print("-" * 80)
        for path_name, path in self.cleanup_paths.items():
            size = self.get_directory_size(path) if os.path.exists(path) else 0
            status = "存在" if os.path.exists(path) else "不存在"
            print(f"{path_name:<20} {status:<10} {self.format_size(size):>12} {path}")
        print("-" * 80)

def main():
    parser = argparse.ArgumentParser(description="macOS 一键清理工具")
    parser.add_argument("-l", "--list", action="store_true", help="列出所有可清理的路径")
    parser.add_argument("-c", "--clean", action="store_true", help="执行清理操作")
    parser.add_argument("--log", help="指定日志文件路径")
    
    args = parser.parse_args()
    
    cleaner = MacCleaner(log_file=args.log)
    
    if args.list:
        cleaner.list_cleanup_paths()
    elif args.clean:
        cleaner.clean_all()
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
