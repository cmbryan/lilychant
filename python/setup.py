"""Setup script for LilyChant Python port."""
from setuptools import setup, find_packages

setup(
    name='lilychant',
    version='1.0.0',
    description='LilyChant parser and code generator (Python port)',
    author='LilyChant Contributors',
    packages=find_packages(),
    install_requires=[
        'lark>=1.1.0',
    ],
    entry_points={
        'console_scripts': [
            'lilychant=lilychant.main:main',
        ],
    },
    python_requires='>=3.7',
)
