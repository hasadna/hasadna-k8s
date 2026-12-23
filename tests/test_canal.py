import subprocess
from pathlib import Path

import yaml


APPS = Path(__file__).resolve().parents[1] / "apps"


def render(app, template, *args):
    manifest = subprocess.check_output(
        ["helm", "template", app, ".", "--show-only", f"templates/{template}", *args],
        cwd=APPS / app,
    )
    return yaml.safe_load(manifest)


def test_canal_uses_kamatera_lan():
    config = render("cluster-admin", "rke2-canal-helm-chart-config.yaml", "-f", "values-hasadna.yaml")
    assert config["kind"] == "HelmChartConfig"
    assert config["metadata"]["namespace"] == "kube-system"
    assert config["metadata"]["name"] == "rke2-canal"
    values = yaml.safe_load(config["spec"]["valuesContent"])
    assert values["egressGateway"]["enabled"] is True
    assert values["flannel"]["iface"] == "eth1"
    assert values["flannel"]["mtu"] == 1500


def test_ceph_stays_on_the_pod_network():
    cluster = render("storage", "cluster.yaml", "--namespace", "rook-ceph")
    assert cluster["kind"] == "CephCluster"
    network = cluster["spec"]["network"]
    assert not network.get("provider")
    assert not network.get("hostNetwork")
