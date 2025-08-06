from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="airtable-applicant-management",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="A Python-based system for managing applicant data in Airtable",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/airtable-applicant-management",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.7",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "compress-applicants=compress:main",
            "decompress-applicants=decompress:main",
            "shortlist-candidates=shortlist:main",
        ],
    },
) 