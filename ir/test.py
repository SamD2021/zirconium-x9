"""Hardware-independent regression checks for the image boundary and report."""
from pathlib import Path
import runpy
import shutil
import subprocess
import os
import tempfile
import unittest

repo = Path(__file__).resolve().parents[1]
sensor = runpy.run_path(str(repo / "scripts/x9"))["sensor"]


class CameraTests(unittest.TestCase):
    def test_states(self):
        with tempfile.TemporaryDirectory() as d:
            acpi = Path(d, "TBE20A1:00")
            led = Path(d, "led")

            def check(errors=()):
                return sensor(acpi, led, "vd55g1", [], errors)["state"]

            self.assertEqual(check(), "missing")
            node = acpi / "physical_node"
            node.mkdir(parents=True)
            self.assertEqual(check(), "unbound")
            self.assertEqual(check(["vd55g1 1-0010: Sensor reset failed"]), "failed")
            (node / "driver").symlink_to("/sys/bus/i2c/drivers/vd55g1")
            led.mkdir()
            self.assertEqual(check(), "bound")
            graph = ['- entity 1: vd55g1 1-0010 (1 pad)', '<- "vd55g1 1-0010":0 [ENABLED]']
            data = sensor(acpi, led, "vd55g1", graph, [])
            self.assertTrue(data["linked"] and data["entity"] and data["privacy_led"])

    def test_variants_including_switch_back(self):
        with tempfile.TemporaryDirectory() as d:
            work = Path(d)
            for name in ("overlay", "ir", "scripts", "relay", "native-kernel"):
                shutil.copytree(repo / name, work / name, symlinks=True)
            upstream = work / "upstream/zirconium"
            upstream.mkdir(parents=True)
            for filename in ("mkosi.conf", "Justfile"):
                (upstream / filename).touch()
            for variant in ("x9-next", "stable", "camera"):
                subprocess.run([work / "scripts/prepare"], check=True,
                               env=dict(os.environ, BUILD_VARIANT=variant,
                                        X9_SKIP_RELAY_FETCH="1"))
                profile = work / ".build/zirconium/mkosi.profiles/x9-camera-experimental"
                tree = profile / "mkosi.extra/usr"
                enabled = variant == "x9-next"
                self.assertEqual((tree / "bin/x9").exists(), enabled)
                self.assertEqual((tree / "lib/zirconium-x9/features/ir-lab").exists(), enabled)
                self.assertEqual("Packages=kernel-" in (profile / "mkosi.conf").read_text(), enabled)
                self.assertFalse(list(tree.rglob("*.ko")))
                self.assertFalse(list(tree.rglob("*.pem")))


if __name__ == "__main__":
    unittest.main()
