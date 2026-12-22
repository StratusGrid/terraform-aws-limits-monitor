"""Offline upgrade check. Pass a local Terraform provider mirror as the argument."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
ADDRESS = "module.aws_limits.aws_cloudformation_stack.limit_monitor_slack"
PROVIDER = 'provider["registry.terraform.io/hashicorp/aws"]'
# Canonical JSON of https://s3.amazonaws.com/solutions-reference/limit-monitor/v5.3.5/limit-monitor.template
UPSTREAM = "216377b20bcd1bbb24c83fd2126d9cf47263a6787d9be12013c81211cffe13d0"


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def baseline(body):
    assert len(body.encode()) <= 51200
    template = json.loads(body)
    props = template["Resources"]["SummaryDDB"]["Properties"]
    assert props.pop("DeletionProtectionEnabled") is True
    original = canonical(template)
    assert hashlib.sha256(original.encode()).hexdigest() == UPSTREAM
    # Match the provider's Go JSON encoding in refreshed state.
    return original.replace("<", r"\u003c").replace(">", r"\u003e").replace("&", r"\u0026")


def upgrade(work, mirror):
    def tf(*args):
        return subprocess.check_output(
            ["terraform", *args], cwd=work, text=True,
            env={"PATH": os.environ["PATH"], "HOME": str(work),
                 "CHECKPOINT_DISABLE": "1", "AWS_EC2_METADATA_DISABLED": "true"},
        )

    def plan():
        tf("plan", "-refresh=false", "-input=false", "-out=plan")
        changes = json.loads(tf("show", "-json", "plan"))["resource_changes"]
        assert [c["address"] for c in changes] == [ADDRESS]
        return changes[0]["change"]

    (work / "main.tf").write_text("""
provider "aws" {
  region                      = "us-east-1"
  access_key                  = "offline"
  secret_key                  = "offline"
  skip_credentials_validation = true
  skip_requesting_account_id  = true
  skip_metadata_api_check     = true
  skip_region_validation      = true
}
module "aws_limits" {
  source       = "./monitor"
  email        = "test@example.com"
  accountlist  = jsonencode("123456789012")
  slackchannel = "/test/channel"
  slackhookurl = "/test/hook"
}
""")
    module = work / "monitor"
    module.mkdir()
    old_files = subprocess.check_output(
        ["git", "ls-tree", "--name-only", "v1.2.1"], cwd=ROOT, text=True
    ).splitlines()
    for name in old_files:
        if name.endswith(".tf"):
            (module / name).write_bytes(subprocess.check_output(
                ["git", "show", f"v1.2.1:{name}"], cwd=ROOT
            ))
    tf("init", "-backend=false", "-input=false", f"-plugin-dir={mirror}")
    tf("validate")
    attrs = plan()["after"]
    assert attrs["name"] == "limit-monitor"
    assert attrs["template_url"].endswith("/latest/limit-monitor.template")
    # Model a refreshed URL-based stack. No apply or production state required.
    attrs["id"] = "arn:aws:cloudformation:us-east-1:123456789012:stack/limit-monitor/00000000-0000-0000-0000-000000000001"
    pinned = ROOT / "templates/limit-monitor-v5.3.5.json"
    attrs["template_body"] = baseline(canonical(json.loads(pinned.read_text())))
    attrs["outputs"] = {key: "test" for key in json.loads(attrs["template_body"]).get("Outputs", {})}
    state = {"version": 4, "resources": [{
        "module": "module.aws_limits", "mode": "managed", "provider": PROVIDER,
        "type": "aws_cloudformation_stack", "name": "limit_monitor_slack",
        "instances": [{"schema_version": 0, "attributes": attrs}],
    }]}
    (work / "terraform.tfstate").write_text(json.dumps(state))
    old = plan()
    assert old["actions"] == ["no-op"], old["actions"]
    for path in module.glob("*.tf"):
        path.unlink()
    for path in ROOT.glob("*.tf"):
        shutil.copy(path, module)
    shutil.copytree(ROOT / "templates", module / "templates")
    tf("validate")
    change = plan()
    assert change["actions"] == ["update"], change["actions"]
    before, after = change["before"], change["after"]
    assert after["template_url"] is None
    assert baseline(after["template_body"]) == before["template_body"]
    keys = set(before) | set(after)
    diff = {key for key in keys if before.get(key) != after.get(key)}
    # Provider 5 marks computed stack outputs unknown during an update.
    if change["after_unknown"].get("outputs") is True:
        diff.discard("outputs")
    assert diff == {"template_url", "template_body"}, diff
    version = json.loads(tf("version", "-json"))["provider_selections"]["registry.terraform.io/hashicorp/aws"]
    print(f"PASS aws {version}: v1.2.1 no-op, one in-place update, "
          f"only SummaryDDB protection changed ({len(after['template_body'].encode())} bytes)")


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Run without Python optimization to enable assertions")
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 tests/upgrade.py .terraform/providers")
    with tempfile.TemporaryDirectory() as directory:
        upgrade(Path(directory), Path(sys.argv[1]).resolve())
