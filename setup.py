#!/usr/bin/env python
# -*- coding: utf-8 -*-
# ######### COPYRIGHT #########
# Credits
# #######
#
# Copyright(c) 2015-2025
# ----------------------
#
# * `LabEx Archimède <http://labex-archimede.univ-amu.fr/>`_
# * `Laboratoire d'Informatique Fondamentale <http://www.lif.univ-mrs.fr/>`_
#   (now `Laboratoire d'Informatique et Systèmes <http://www.lis-lab.fr/>`_)
# * `Institut de Mathématiques de Marseille <http://www.i2m.univ-amu.fr/>`_
# * `Université d'Aix-Marseille <http://www.univ-amu.fr/>`_
#
# This software is a port from LTFAT 2.1.0 :
# Copyright (C) 2005-2025 Peter L. Soendergaard <peter@sonderport.dk>.
#
# Contributors
# ------------
#
# * Denis Arrivault <contact.dev_AT_lis-lab.fr>
# * Florent Jaillet <contact.dev_AT_lis-lab.fr>
#
# Description
# -----------
#
# ltfatpy is a partial Python port of the
# `Large Time/Frequency Analysis Toolbox <http://ltfat.sourceforge.net/>`_,
# a MATLAB®/Octave toolbox for working with time-frequency analysis and
# synthesis.
#
# Version
# -------
#
# * ltfatpy version = 1.1.2
# * LTFAT version = 2.1.0
#
# Licence
# -------
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
# ######### COPYRIGHT #########

import sys
import os
import re
import shutil
import subprocess
from pathlib import Path

# Always prefer setuptools over distutils
from setuptools import setup, Extension, Command
from setuptools.command.sdist import sdist

# Test if Cython is installed
USE_CYTHON = True
try:
    from Cython.Distutils import build_ext
except ImportError:
    USE_CYTHON = False
    from setuptools.command.build_ext import build_ext

USE_COPYRIGHT = True
try:
    from copyright import writeStamp
except ImportError:
    USE_COPYRIGHT = False


###################
# Get ltfat version
####################
def get_version():
    v_text = open('VERSION').read().strip()
    v_text_formted = '{"' + v_text.replace('\n', '","').replace(':', '":"')
    v_text_formted += '"}'
    v_dict = eval(v_text_formted)
    return v_dict["ltfatpy"]


########################
# Set ltfat __version__
########################
def set_version(ltfat_dir, VERSION):
    filename = os.path.join(ltfat_dir, '__init__.py')
    buf = ""
    for line in open(filename, "rb"):
        if not line.decode("utf8").startswith("__version__ ="):
            buf += line.decode("utf8")
    f = open(filename, "wb")
    f.write(buf.encode("utf8"))
    f.write(('__version__ = "%s"\n' % VERSION).encode("utf8"))


def remove_generated_c_file():
    for dirpath, _, filenames in os.walk('.'):
        for filename in filenames:
            if filename.endswith('.c'):
                full_path = os.path.join(dirpath, filename)
                pyx_path = full_path[:-2] + '.pyx'
                if os.path.exists(pyx_path):
                    os.remove(full_path)


#################
# CMake function
#################
def find_cmake():
    """Find the cmake executable, preferring the native arm64 version on Apple Silicon."""
    # Prefer /opt/homebrew/bin/cmake (arm64 native) over /usr/local/bin/cmake (x86_64/Rosetta)
    candidates = ['/opt/homebrew/bin/cmake', shutil.which('cmake')]
    for cmake in candidates:
        if cmake and os.path.isfile(cmake):
            return cmake
    return None


def run_cmake(root_dir):
    """ Runs CMake to determine configuration for this build """
    cmake = find_cmake()
    if cmake is None:
        print("CMake is required to build ltfatpy")
        print("Please install cmake version >= 3.15 and re-run setup")
        sys.exit(-1)
    print("Configuring ltfatpy build with CMake.... ")
    print("Root dir : " + root_dir)
    new_dir = os.path.join(root_dir, 'build')
    os.makedirs(new_dir, exist_ok=True)
    os.chdir(new_dir)
    try:
        subprocess.run([cmake, '..'], check=True)
    except subprocess.CalledProcessError:
        print("Error while running cmake")
        print("run 'setup.py build --help' for build options")
        print("You may also try editing the settings in CMakeLists.txt file " +
              "and re-running setup")
        sys.exit(-1)


###################
# CLEAN CMAKE CACHE
###################
def clean_stale_cmake_cache():
    cmake_cache = Path("build/CMakeCache.txt")
    if cmake_cache.exists():
        with cmake_cache.open("r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
            if "CMAKE_HOME_DIRECTORY" in content:
                match = re.search(r"CMAKE_HOME_DIRECTORY:INTERNAL=(.*)", content)
                if match:
                    recorded_source = os.path.abspath(match.group(1))
                    actual_source = os.path.abspath(".")
                    if recorded_source != actual_source:
                        print("Detected stale CMake cache (was: {})".format(recorded_source))
                        print("Removing 'build/' to avoid CMake path conflict.")
                        shutil.rmtree("build", ignore_errors=True)


#################
# make function
#################
def run_make(root_dir):
    """ Runs make to build ltfatpy libraries """
    print("Building ltfatpy libraries.... ")
    build_dir = os.path.join(root_dir, 'build')
    os.chdir(build_dir)
    try:
        subprocess.run(['make'], check=True)
    except subprocess.CalledProcessError:
        print("Error while running make")
        print("run 'setup.py build --help' for build options")
        print("You may also try editing the settings in CMakeLists.txt file " +
              "and re-running setup")
        sys.exit(-1)


#######################
# make install function
#######################
def run_make_install(root_dir):
    """ Runs make install to install ltfatpy libraries """
    print("Installing ltfatpy libraries.... ")
    build_dir = os.path.join(root_dir, 'build')
    os.chdir(build_dir)
    try:
        subprocess.run(['make', 'install'], check=True)
    except subprocess.CalledProcessError:
        print("Error while running make install")
        print("run 'setup.py build --help' for build options")
        print("You may also try editing the settings in CMakeLists.txt file " +
              "and re-running setup")
        sys.exit(-1)


#########################
# Custom 'build_ext' command
#########################
class m_build_ext(build_ext):
    def run(self):
        if USE_CYTHON:
            remove_generated_c_file()
        root_dir = os.path.dirname(os.path.abspath(__file__))
        cur_dir = os.getcwd()
        run_cmake(root_dir)
        run_make(root_dir)
        run_make_install(root_dir)
        os.chdir(cur_dir)
        build_ext.run(self)


##########################
# File path read command
##########################
def read(*paths):
    """Build a file path from *paths* and return the contents."""
    with open(os.path.join(*paths), 'r', encoding='utf-8') as f:
        return f.read()


#####################################
# Directory pyx files scan command
#####################################
def findpyxfiles(directory, files=[]):
    """scan a directory for pyx extension files."""
    for filename in os.listdir(directory):
        path = os.path.join(directory, filename)
        if os.path.isfile(path) and path.endswith(".pyx"):
            files.append(path.replace(os.path.sep, ".")[:-4])
        elif os.path.isdir(path):
            findpyxfiles(path, files)
    return files


#################
# Extension maker
#################
def makeExtension(extName, fileExt, lib_dir, path_includes):
    """Generate an Extension object from its dotted name."""
    extPath = extName.replace(".", os.path.sep) + fileExt
    print("Found " + extName + " extension...")
    return Extension(
        extName,
        [extPath],
        language="c",
        include_dirs=path_includes,
        extra_compile_args=['-O3'],
        libraries=["fftw3", "fftw3f", "m", "openblas"],
        library_dirs=["/opt/homebrew/lib", "/opt/homebrew/opt/openblas/lib"],
        extra_objects=[os.path.join(lib_dir, "libltfat.a"),
                       os.path.join(lib_dir, "libltfatf.a")],
        )


######################
# Custom clean command
######################
class m_clean(Command):
    """Remove build directories, and compiled file in the source tree"""
    description = "remove build artifacts"
    user_options = [
        ('all', 'a', 'remove all build output, not just temporary by-products'),
    ]
    boolean_options = ['all']

    def initialize_options(self):
        self.all = None

    def finalize_options(self):
        pass

    def run(self):
        if os.path.exists('build'):
            shutil.rmtree('build')
        if os.path.exists('doc' + os.path.sep + '_build'):
            shutil.rmtree('doc' + os.path.sep + '_build')
        for dirpath, dirnames, filenames in os.walk('.'):
            for filename in filenames:
                if (filename.endswith('.so') or
                        filename.endswith('.pyd') or
                        filename.endswith('.dll') or
                        filename.endswith('.pyc')):
                    os.unlink(os.path.join(dirpath, filename))
            for dirname in dirnames:
                if dirname == '__pycache__':
                    shutil.rmtree(os.path.join(dirpath, dirname))


##############################
# Custom sdist command
##############################
class m_sdist(sdist):
    """ Build source package

    WARNING : The stamping must be done on an default utf8 machine !
    """

    def run(self):
        if USE_COPYRIGHT:
            writeStamp()
            sdist.run(self)
        else:
            sdist.run(self)


####################
# Setup method
####################
def setup_package():
    """ Setup function"""
    clean_stale_cmake_cache()
    VERSION = get_version()
    path_includes = [
        '.',
        './ltfatpy/comp',
        '/opt/homebrew/include',
        '/opt/homebrew/opt/openblas/include',
    ]

    lib_dir = os.path.join('ltfat_C_kernel', 'lib')
    ltfat_dir = 'ltfatpy'
    set_version(ltfat_dir, get_version())
    extNames = findpyxfiles(ltfat_dir)

    if USE_CYTHON:
        fileExt = ".pyx"
        print("Cython Used")
    else:
        fileExt = ".c"
        print("Without Cython")
    include_package_data = True
    extras_require = {
        'test': ['pytest', 'coverage'],
        'doc': ["sphinx", "numpydoc", "sphinx_gallery", "matplotlib", "sphinx_rtd_theme"]}

    extensions = [makeExtension(name, fileExt, lib_dir, path_includes) for name in extNames]

    setup(name="ltfatpy",
          version=VERSION,
          long_description=(read('README.rst') + '\n\n' +
                            read('HISTORY.rst') + '\n\n' +
                            read('AUTHORS.rst')),
          package_data={'ltfatpy.signals': ['*.wav'],
                        'ltfatpy.comp': ['*.pxd'],
                        'ltfatpy.tests.datasets': ['*.mat']},
          ext_modules=extensions,
          compiler_directives={'language_level': "3"},
          include_package_data=include_package_data,
          extras_require=extras_require,
          cmdclass={'build_ext': m_build_ext,
                    'clean': m_clean, 'sdist': m_sdist},
          )


if __name__ == "__main__":
    setup_package()
