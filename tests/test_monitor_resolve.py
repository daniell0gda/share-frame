import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from sf_core import resolve_monitor, selection_for, stable_id

DP2 = {"name": "DP-2", "description": "Dell Inc. Dell U4919DW 74RZWP2", "make": "Dell Inc.",
       "model": "Dell U4919DW", "serial": "74RZWP2", "width": 5120, "height": 1440,
       "scale": 1, "transform": 0, "focused": True, "disabled": False}
HDMI = dict(DP2, name="HDMI-A-1", description="LG Electronics LG HDR 4K 1", focused=False)
GEOM = (1482, 23, 2086, 1395)


class ResolveTest(unittest.TestCase):
    def test_connector_still_works(self):
        self.assertEqual(resolve_monitor("DP-2", [DP2])[0]["name"], "DP-2")

    def test_dead_connector_falls_back_to_focused(self):
        m, why = resolve_monitor("DP-1", [DP2])
        self.assertEqual((m["name"], why), ("DP-2", "focused"))

    def test_dead_connector_falls_back_to_first_when_none_focused(self):
        m, why = resolve_monitor("DP-9", [dict(HDMI, focused=False)])
        self.assertEqual((m["name"], why), ("HDMI-A-1", "first-enabled"))

    def test_description_survives_port_change(self):
        m, why = resolve_monitor("desc:Dell Inc. Dell U4919DW 74RZWP2", [HDMI, DP2])
        self.assertEqual((m["name"], why), ("DP-2", "description"))

    def test_stable_id_prefers_description(self):
        self.assertEqual(stable_id(DP2), "desc:Dell Inc. Dell U4919DW 74RZWP2")

    def test_selection_never_names_dead_monitor(self):
        self.assertEqual(selection_for("DP-9", GEOM, [DP2]), ("DP-2", GEOM))

    def test_region_clamped_to_monitor(self):
        small = dict(DP2, width=1920, height=1080)
        name, g = selection_for("DP-2", (1500, 900, 800, 600), [small])
        self.assertEqual(name, "DP-2")
        self.assertLessEqual(g[0] + g[2], 1920); self.assertLessEqual(g[1] + g[3], 1080)

    def test_no_monitors(self):
        self.assertEqual(selection_for("DP-2", GEOM, []), (None, None))


if __name__ == "__main__":
    unittest.main()
