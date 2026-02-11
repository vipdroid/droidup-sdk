# Copyright (c) 2025 DroidUp, Inc.  All rights reserved.
#
# Downloading, reproducing, distributing or otherwise using the SDK Software
# is subject to the terms and conditions of the DroidUp Software
# Development Kit License (20250917-DROIDUPSDK-SL).

import os
import setuptools

try:
    SDK_VERSION = os.environ['DROIDUP_SDK_VERSION']
except KeyError:
    print('Do not run setup.py directly - use wheels.py to build API wheels')
    raise

with open("README.md", "r") as fh:
    long_description = fh.read()

def get_requirements():
    # requirements with versions extracted from DROIDUP's internal requirements.
    reqs = [
        'droidup-api=={}'.format(SDK_VERSION),
    ]
    reqs += [
        'grpcio==1.65.4',
    ]

    return reqs


setuptools.setup(
    name="droidup-client",
    version=SDK_VERSION,
    author="DroidUp",
    author_email="support@droidup.com",
    description="DroidUp API definition of protobuf messages",
    install_requires=get_requirements(),
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://www.droidup.com/",
    project_urls={
        "Documentation": "https://www.droidup.com/",
        "Source": "https://github.com/vipdroid/droidup-sdk/",
    },
    packages=setuptools.find_packages('src'),
    package_dir={'': 'src'},
    package_data={'': ['*.pem']},
    python_requires=">=3.8",
    classifiers=[
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "License :: Other/Proprietary License",
        "Operating System :: OS Independent",
    ])
