"""Fetch one AI-painted background to check the Cloudflare secrets: saves docs/bg-test.jpg."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kidsvideo import ROOT, backgrounds  # noqa: E402

p = backgrounds.fetch("a sunny Indian village courtyard with a big mango tree, a bright blue painted house and "
                      "colourful flower pots", "day", 1, ROOT / ".bgcache")
if not p:
    sys.exit("no background")
(ROOT / "docs" / "bg-test.jpg").write_bytes(p.read_bytes())
print("::notice title=Backgrounds::test background OK")
