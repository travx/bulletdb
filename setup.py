from setuptools import setup, find_packages

setup(
    name="bulletdb",
    version="1.0.0",
    description="Ballistic coefficient database for rifle and handgun bullets (G1/G7 drag models)",
    packages=find_packages(),
    package_data={"bulletdb": ["data/*.json"]},
    install_requires=[],
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "bulletdb=bulletdb.cli:main",
        ],
    },
)
