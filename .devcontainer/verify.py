"""Smoke checks for the configured development container; no persistent output."""

import importlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

assert sys.version_info[:2] == (3, 14), sys.version
print(f"Python: {sys.version.split()[0]}", flush=True)

config = json.loads(Path(".devcontainer/devcontainer.json").read_text())
interpreter = config["customizations"]["vscode"]["settings"][
    "python.defaultInterpreterPath"
]
assert Path(interpreter).resolve() == Path(sys.executable).resolve()

install = Path(".devcontainer/Dockerfile").read_text().split("RUN dnf install", 1)[1]
# Docker ignores full-line comments inside continued instructions.
install = "\n".join(
    line for line in install.splitlines() if not line.lstrip().startswith("#")
)
packages = [
    word
    for word in install.split("&&", 1)[0].replace("\\", " ").split()
    if not word.startswith("-")
]
for package in packages:
    subprocess.run(
        ["rpm", "-q", "--whatprovides", package], check=True, stdout=subprocess.DEVNULL
    )
print(f"All {len(packages)} system packages are installed", flush=True)

# Keep import checks aligned with the environment specification.
import yaml

specification = yaml.safe_load(
    Path(".devcontainer/environments/python3.14.yaml").read_text()
)
import_names = {
    "python-kaleido": "kaleido",
    "scikit-learn": "sklearn",
    "beautifulsoup4": "bs4",
    "pillow": "PIL",
    "python-docx": "docx",
    "pyyaml": "yaml",
    "python-build": "build",
    "vl-convert-python": "vl_convert",
}
modules = []
for dependency in specification["dependencies"]:
    package = dependency.split("::")[-1].split("=")[0]
    if package not in {"python", "ruff"}:
        modules.append(import_names.get(package, package.replace("-", "_")))
for module in modules:
    importlib.import_module(module)
subprocess.run([str(Path(sys.executable).with_name("ruff")), "--version"], check=True)
print(f"All {len(modules)} package imports passed", flush=True)

import duckdb
import ipywidgets
import matplotlib
import pandas as pd
import plotly.graph_objects as go
from docx import Document
from jupyter_client import KernelManager
from PIL import Image

matplotlib.use("Agg")
import matplotlib.pyplot as plt

assert ipywidgets.IntSlider(value=3).value == 3
print(f"ipywidgets {ipywidgets.__version__}: widget creation passed", flush=True)

with tempfile.TemporaryDirectory(prefix="devcontainer-verify-") as directory:
    output = Path(directory)
    frame = pd.DataFrame({"value": [1, 2, 3]})
    frame.to_excel(output / "data.xlsx", index=False)
    assert pd.read_excel(output / "data.xlsx").equals(frame)
    frame.to_parquet(output / "data.parquet", index=False)
    assert pd.read_parquet(output / "data.parquet").equals(frame)
    with duckdb.connect() as connection:
        connection.register("sample", frame)
        assert connection.sql("select sum(value) from sample").fetchall() == [(6,)]
    document = Document()
    document.add_paragraph("Verification")
    document.save(output / "document.docx")
    assert Document(output / "document.docx").paragraphs[0].text == "Verification"
    plt.plot([1, 2, 3])
    plt.savefig(output / "matplotlib.png")
    plt.close()
    figure = go.Figure(go.Scatter(y=[1, 2, 3]))
    for extension in ("png", "svg", "pdf"):
        path = output / f"plotly.{extension}"
        figure.write_image(path)
        assert path.stat().st_size > 100
    with Image.open(output / "plotly.png") as image:
        image.verify()
    print(
        "Excel, Parquet, SQL, Word, Matplotlib, and Plotly exports passed", flush=True
    )

    manager = KernelManager()
    try:
        manager.start_kernel(cwd=directory)
        client = manager.blocking_client()
        client.start_channels()
        try:
            client.wait_for_ready(timeout=30)
            result = client.execute_interactive(
                "import sys, ipywidgets; assert sys.version_info[:2] == (3, 14)",
                timeout=30,
            )
            assert result["content"]["status"] == "ok", result["content"]
        finally:
            client.stop_channels()
    finally:
        if manager.has_kernel:
            manager.shutdown_kernel(now=True)
print("Jupyter kernel startup and execution passed", flush=True)
print("Verification passed; visual notebook widget behavior needs a manual check.")
