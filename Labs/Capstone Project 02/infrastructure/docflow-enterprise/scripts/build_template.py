"""Regenerate the self-contained CloudFormation template from source."""
from pathlib import Path
import textwrap

root = Path(__file__).resolve().parents[1]
template = (root / "template.base.yaml").read_text()
for name in ("api", "worker", "dispatcher"):
    code = (root / "src" / (name + ".py")).read_text().rstrip()
    template = template.replace("__" + name.upper() + "__", textwrap.indent(code, " " * 10))
target = root / "template.yaml"
target.write_text(template + "\n")
size = target.stat().st_size
print("Template generated:", size, "bytes")
if size > 51200:
    raise SystemExit("Template exceeds CloudFormation inline body limit (51,200 bytes)")
