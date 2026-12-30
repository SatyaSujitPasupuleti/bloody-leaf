"""Exercise the Blood reader in an unshown AppKit window with an isolated store."""
from pathlib import Path
import shutil
import subprocess
import tempfile

root = Path(__file__).resolve().parent.parent
html = (root / "Source/index.html").read_text()
assert "<script" not in html.lower() and "onclick=" not in html.lower()
assert "script-src 'none'" in html
assert "c_sources" not in (root / "Source/package.blood").read_text()
with tempfile.TemporaryDirectory(prefix="leaf-reader-") as temp:
    app = Path(temp)
    src = app / "Source"
    shutil.copytree(root / "Source", src)
    shutil.copy(root / "build.sh", app)
    shutil.copy(root / "Eval/reader.m", src)
    manifest = src / "package.blood"
    manifest.write_text(manifest.read_text().replace(
        "macos: Link {", 'macos: Link {\n            c_sources: ["reader.m"]'
    ).replace('frameworks: [', 'frameworks: ["WebKit", ').replace(
        "symbols: [", 'symbols: ["test_defaults", "probe_reader", "setActivationPolicy:", '
    ))
    file = src / "launch.blood"
    code = file.read_text().replace("priv extern service Launch {", '''priv extern service Launch {
    fn defaults_suite() -> u64 = "test_defaults"
    fn probe(owner: u64) = "probe_reader"
    @objc("setActivationPolicy:") fn prohibit(app: View, value: i64) -> bool''')
    code = code.replace("Launch.standard(Launch.defaults()).raw", "Launch.defaults_suite()")
    code = code[:code.index("        Kit.append(sources")] + code[code.index("        sources.raw"):]
    code = code[:code.index("        let env =", code.index("pub fn launch("))] + '''        let _ = Launch.prohibit(app,2)
        Launch.hide(window,0)
        Launch.probe(raw)
        start_web(owner)
    }
}

''' + code[code.index("priv fn launch_handlers"):]
    assert all(x not in code for x in ["Launch.activate(", "App.show(", "iCloud~", "Launch.standard(", "Shelf.scan("])
    file.write_text(code)
    subprocess.run(["bash", app / "build.sh"], check=True, cwd=app)
    subprocess.run([app / "Leaf.app/Contents/MacOS/Leaf"], cwd=app, timeout=20, check=True)
