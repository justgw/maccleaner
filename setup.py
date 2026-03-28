#!/usr/bin/env python3
from setuptools import setup, find_packages

setup(
    name='maccleaner',
    version='1.0.0',
    description='macOS 一键清理工具',
    author='MacCleaner',
    packages=find_packages(),
    py_modules=['maccleaner'],
    install_requires=[],
    entry_points={
        'console_scripts': [
            'maccleaner=maccleaner:main',
        ],
    },
    classifiers=[
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.7',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Operating System :: MacOS',
        'License :: OSI Approved :: MIT License',
        'Intended Audience :: End Users/Desktop',
        'Topic :: System :: Systems Administration',
        'Topic :: Utilities',
    ],
    python_requires='>=3.7',
    keywords='macos cleaner cleanup disk-space maintenance',
    url='https://github.com/yourusername/maccleaner',
    license='MIT',
)
