from setuptools import setup, find_packages

setup(
    name="berlin-trail-runners",
    version="0.1.0",
    description="Running tools for pace strategy, GPX analysis, and race planning",
    author="Berlin Trail Runners",
    packages=find_packages(),
    install_requires=[
        "gpxpy>=1.5.0",
        "geopy>=2.3.0",
        "python-dateutil>=2.8.0",
    ],
    python_requires=">=3.7",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)