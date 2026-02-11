# Copyright (c) 2025 DroidUp, Inc.  All rights reserved.
#
# Downloading, reproducing, distributing or otherwise using the SDK Software
# is subject to the terms and conditions of the DroidUp Software
# Development Kit License (20250917-DROIDUPSDK-SL).

import os
import importlib.resources
import setuptools.command.build_py
from setuptools import Command, find_namespace_packages

try:
    SDK_VERSION = os.environ['DROIDUP_SDK_VERSION']
except KeyError:
    print('Do not run setup.py directly - use wheels.py to build API wheels')
    raise


class BuildPy(setuptools.command.build_py.build_py, object):
    """Grabs and overwrites the package directory."""

    def finalize_options(self):
        build = self.distribution.get_command_obj('build')
        self.build_base = os.path.join(build.build_base, 'protos', 'droidup')
        self.distribution.package_dir['droidup'] = self.build_base
        super(BuildPy, self).finalize_options()

    def run(self):
        self.run_command('build_protos')
        super(BuildPy, self).run()


class proto_build(Command, object):

    user_options = [('build-base=', 'b', 'Directory to compile protobufs into')]
    """Compiles protobufs into pb2.py files."""

    def __init__(self, dist):
        super(proto_build, self).__init__(dist)

    def finalize_options(self):
        if self.build_base is None:
            try:
                self.build_base = self.distribution.package_dir['droidup'] + '/..'
            except:
                raise Exception('Must specify build-base for solitary build_protos action')

    def initialize_options(self):
        self.build_base = None

    def run(self):
        try:
            # Added in Python 3.4
            import pathlib
        except ImportError:
            # Try to grab pathlib2, which should have been grabbed as part of install dependencies.
            import pathlib2 as pathlib

        from grpc_tools import protoc

        def make_init(directory, do_pkg_extension=False):
            pkg = pathlib.Path(directory)
            init_file = pkg.joinpath('__init__.py')
            if not init_file.exists():
                pkg.mkdir(parents=True, exist_ok=True)
                init_file.touch()
            if do_pkg_extension:
                with open(str(init_file), 'w') as f:
                    f.write("__path__ = __import__('pkgutil').extend_path(__path__, __name__)")

        root = os.getcwd()
        os.chdir(root)

        output_dir = self.build_base
        make_init(os.path.join(root, output_dir, 'droidup'), do_pkg_extension=True)
        protos_root = os.path.join(root, 'droidup')
        proto_ref = importlib.resources.files('grpc_tools') / '_proto'
        with importlib.resources.as_file(proto_ref) as proto_path:
            for cwd, dirs, files in os.walk(protos_root):
                cwd_relative_to_root = cwd[len(root) + 1:]
                for d in dirs:
                    make_init(os.path.join(root, output_dir, cwd_relative_to_root, d),
                              do_pkg_extension=True)

                for f in files:
                    if not f.endswith('.proto'):
                        continue
                    file_relative_to_root = os.path.join(cwd_relative_to_root, f)
                    # the protoc.main discards the first argument, assuming it's the program.
                    args = ('garbage', file_relative_to_root, "--python_out=" + output_dir,
                            "--grpc_python_out=" + output_dir, "-I.", "-I" + str(proto_path))
                    if self.verbose:
                        print('Building {}'.format(f))
                    protoc.main(args)


with open("README.md", "r") as fh:
    long_description = fh.read()


def add_pathlib_version(requirements_list):
    """Determines what, if any, version of pathlib needs to be installed for setup."""
    return requirements_list


setuptools.setup(
    name="droidup-api",
    version=SDK_VERSION,
    author="DroidUp",
    author_email="support@droidup.com",
    description="DroidUp API definition of protobuf messages",
    install_requires=["protobuf==5.26.1", "grpcio==1.65.4", "grpcio-tools==1.65.4"],
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://www.droidup.com/",
    project_urls={
        "Documentation": "https://www.droidup.com/",
        "Source": "https://github.com/vipdroid/droidup-sdk/",
    },
    # Walk the immediate subdir 'droidup' and build python package names out of the result.
    packages=[subdir[0].replace(os.path.sep, '.') for subdir in os.walk('droidup')],
    # Gets populated in our BuildPy.
    package_dir={},
    classifiers=[
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "License :: Other/Proprietary License",
        "Operating System :: OS Independent",
    ],
    cmdclass={
        'build_protos': proto_build,
        'build_py': BuildPy,
    })
