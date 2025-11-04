from setuptools import setup, find_packages

with open('README.md', 'r', encoding='utf-8') as f:
    long_description = f.read()

setup(
    name='pygit',
    version='0.1.0',
    packages=find_packages(),
    entry_points={
        'console_scripts': [
            'pygit=pygit.__main__:main',
        ],
    },
    python_requires='>=3.6',
    author='PyGit Contributors',
    description='A Git implementation from scratch in Python',
    long_description=long_description,
    long_description_content_type='text/markdown',
    url='https://github.com/yourusername/pygit',
    classifiers=[
        'Development Status :: 3 - Alpha',
        'Intended Audience :: Developers',
        'Intended Audience :: Education',
        'Topic :: Software Development :: Version Control',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.6',
        'Programming Language :: Python :: 3.7',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
    ],
    keywords='git version-control vcs educational',
)
