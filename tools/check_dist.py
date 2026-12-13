"""Allowlist the exact release files and compare to checkout bytes."""

import hashlib
import tarfile
import tomllib
from pathlib import Path
from zipfile import ZipFile


def require(check, reason):
    if not check:
        raise SystemExit(reason)


root = Path("dist")
version = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf8"))["project"][
    "version"
]
base = "sansbarrier-" + version
wheel = root / (base + "-py3-none-any.whl")
sdist = root / (base + ".tar.gz")
require(set(root.iterdir()) == {wheel, sdist}, "Unexpected dist contents")
files = ["__init__.py", "_shape.py", "adapters.py", "metrics.json"]
package = {"sansbarrier/" + n: Path("src/sansbarrier", n) for n in files}
info = base + ".dist-info/"
with ZipFile(wheel) as z:
    allowed = {
        **package,
        **{info + "licenses/" + n: Path(n) for n in ["LICENSE", "THIRD_PARTY.md"]},
    }
    names = set(allowed) | {info + n for n in ["METADATA", "WHEEL", "RECORD"]}
    require(sorted(z.namelist()) == sorted(names), "Unexpected wheel contents")
    for n, p in allowed.items():
        require(z.read(n) == p.read_bytes(), n)
with tarfile.open(sdist) as z:
    expected = {
        "LICENSE",
        "THIRD_PARTY.md",
        "CHANGELOG.md",
        "README.md",
        "CONTRIBUTING.md",
        "SECURITY.md",
        "pyproject.toml",
        ".gitignore",
        "docs/RELEASE.md",
        "docs/TESTING.md",
        "examples/read_document.py",
        "tests/test_api.py",
        "tests/test_shapes.py",
        "tests/test_official.py",
        "tools/benchmark.py",
        "tools/check_dist.py",
        "tools/measure.py",
    } | {"src/" + x for x in package}
    require(
        sorted(z.getnames()) == sorted(base + "/" + p for p in expected | {"PKG-INFO"}),
        "Unexpected sdist contents",
    )
    for m in z:
        require(m.isfile(), m.name)
        name = m.name.split("/", 1)[1]
        if name != "PKG-INFO":
            require(z.extractfile(m).read() == Path(name).read_bytes(), name)
for p in (wheel, sdist):
    print(p.name, hashlib.sha256(p.read_bytes()).hexdigest())
