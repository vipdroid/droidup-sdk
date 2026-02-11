# Copyright (c) 2025 DroidUp, Inc.  All rights reserved.
import os
from setuptools import setup, find_packages

try:
    SDK_VERSION = os.environ['DROIDUP_SDK_VERSION']
except KeyError:
    print('Do not run setup.py directly - use wheels.py to build API wheels')
    raise

with open("README.md", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="droidup-fsm",
    version=SDK_VERSION,
    author="DroidUp",
    author_email="support@droidup.com",
    description="DroidUp Robot Finite State Machine Framework",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://www.droidup.com/",
    project_urls={
        "Source": "https://github.com/vipdroid/droidup-sdk",
    },
    package_dir={"": "src"},
    packages=find_packages("src"),
    include_package_data=True,
    install_requires=[
        f"droidup-client=={SDK_VERSION}",   # 必须依赖 client
    ],
    python_requires=">=3.8",               # 明确只支持 3.10+
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "License :: Other/Proprietary License",
        "Operating System :: OS Independent",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries",
    ],
    keywords="droidup robot fsm state-machine hot-reload",
)