# RGBI & KeyRate Data Collector

A Python utility designed to collect, process, and merge financial data from the **Central Bank of Russia (CBR)** and the **Moscow Exchange (MOEX)**.

The tool fetches the historical Central Bank Key Rate via web parsing and the RGBI (Russian Government Bond Index) history via the MOEX ISS API. It then aligns the dates and provides a cleaned dataset for analysis.

## Features

* **CBR Integration**: Scrapes historical Key Rate data directly from [cbr.ru](https://www.cbr.ru/hd_base/KeyRate/).
* **MOEX Integration**: Fetches RGBI index history using the official MOEX ISS API.
* **Data Alignment**: Automatically handles date formatting and missing value interpolation (forward-filling) to ensure a continuous time series.
* **CLI Support**: Full command-line interface for easy automation.

---

## Installation

This package is distributed as source code. You can install it directly or build distribution files (`.whl` or `.tar.gz`).

### Option 1: Install from Source (Recommended for Developers)

1. Clone or navigate to the project directory.
2. Install using `pip`:
```bash
pip install .

```



### Option 2: Build and Install Wheel/Tarball

If you need to distribute the package to another machine, build the artifacts using `build`:

1. Install the build tool: `pip install build`
2. Run the build command:
```bash
python -m build

```


*This will create a `dist/` folder containing both `.whl` and `.tar.gz` files.*
3. Install the generated wheel:
```bash
pip install dist/rgbi_vs_cbkeyrate-0.1.0-py3-none-any.whl

```



---

## Usage

After installation, the tool is available via the `rgbi-keyrate` command. One can indicate path where the tool will create a "data" catalog with final file (or files) using the "-o" key. By default it will create "rgbi_keyrate/data" catalog in your home directory. The final file name is "rgbi_cbkeyrate.csv". You also can save intermediate files with rgbi and keyrate history, indicating the "-k" key.

### Basic Command

```bash
rgbi-keyrate -o /path/where/to/create/data/directory

```

### CLI Arguments

| Key | Long Flag | Description |
| --- | --- | --- |
| `-o` | `--output_path` | **Optional.** The path where the "data" catalog will be created with final merged CSV file in it. Defaults to your home directory if not provided. |
| `-k` | `--keep_tmpfiles` | **Optional.** If present, the tool will not delete the intermediate raw files downloaded from CBR and MOEX. |
| `-h` | `--help` | Shows the help message and exits. |

### Example

To run the collection and keep the raw files for debugging:

```bash
rgbi-keyrate --output_path ~/Desktop/ --keep_tmpfiles

```

---

## Data Sources

* **Key Rate**: [CBR Key Rate History](https://www.cbr.ru/hd_base/KeyRate/)
* **RGBI Index**: [MOEX Informational Statistical Server (ISS)](https://iss.moex.com/)

---

## Requirements

* Python 3.8+
* `pandas`
* `requests`
* `beautifulsoup4`