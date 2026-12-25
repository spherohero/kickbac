"""Guard the narrow native acquisition CI, not a native build substitute."""

import re
from pathlib import Path


def test_ios_project_uses_its_declared_compatible_preferred_format():
    root = Path(__file__).resolve().parents[2]
    project = (root / "ios/KickBAC.xcodeproj/project.pbxproj").read_text()
    actual = re.search(r"\bobjectVersion = (\d+);", project)
    preferred = re.search(r"\bpreferredProjectObjectVersion = (\d+);", project)
    assert actual is not None and preferred is not None
    assert actual.group(1) == preferred.group(1) == "77"
