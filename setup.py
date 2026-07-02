from setuptools import setup, find_packages

setup(
    name="system-metrics-collector",
    version="0.1.6",
    packages=find_packages(),
    install_requires=[
        "psutil",
        "PyYAML",
    ],
    entry_points={
        'console_scripts': [
            'metrics-collector=collector.main:run_collector',
        ],
    },
    author="Misael Cruz and Tejaswi Yadav Gundeboina",
    description="A system metrics collector",
)