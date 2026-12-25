#!/usr/bin/env python
from setuptools import find_packages
from setuptools import setup


setup(
    name='musicxmlconverter',
    version='1.2.1',
    author='Burak Uyar',
    author_email='burakuyar@gmail.com',
    license='agpl 3.0',
    description=(
        'Tool for generating a MusicXML file from SymbTr txt and mu2 files.'
    ),
    url='https://github.com/burakuyar/MusicXMLConverter',
    packages=find_packages(),
    install_requires=[
        "numpy>=1.9.0; python_version<'3'",
        "lxml>=3.6.0,<5.1; python_version<'3'",
        "lxml>=4.9.3; python_version>='3'",
    ],
    python_requires=(
        '>=2.7, !=3.0.*, !=3.1.*, !=3.2.*, !=3.3.*, !=3.4.*, !=3.5.*, '
        '!=3.6.*, !=3.7.*'
    ),
    classifiers=[
        'License :: OSI Approved :: GNU Affero General Public License v3',
        'Programming Language :: Python :: 2',
        'Programming Language :: Python :: 2.7',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
    ],
    include_package_data=True,
)
