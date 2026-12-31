
from pathlib import Path
import ast
import pytest


def scan_secrets(filename):
    source = Path(filename).read_text(encoding="utf-8-sig")
    tree = ast.parse(source)
    findings = []

    sensitive = {
        "secret_key",
        "sms_api_key",
        "admin_password",
        "admin_key"
    }

    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                name = (
                    target.id if isinstance(target, ast.Name)
                    else target.attr if isinstance(target, ast.Attribute)
                    else ""
                )

                if (
                    name.lower() in sensitive
                    and isinstance(node.value, ast.Constant)
                    and isinstance(node.value.value, str)
                    and node.value.value
                ):
                    findings.append(name)

        if isinstance(node, ast.Constant):
            if node.value == "admin123":
                findings.append("hardcoded_admin_key")

    return findings


@pytest.mark.parametrize(
    "filename",
    ["original_app.py", "app.py"]
)
def test_no_hardcoded_secrets(filename):
    findings = scan_secrets(filename)
    assert not findings, f"Hardcoded secrets: {findings}"
