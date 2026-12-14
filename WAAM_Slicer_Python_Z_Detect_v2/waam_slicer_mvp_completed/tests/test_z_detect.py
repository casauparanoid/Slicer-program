import unittest
import re
from copy import deepcopy
from types import SimpleNamespace
from waam_slicer.config import DEFAULT_CONFIG
from waam_slicer.gcode import render_gcode, export_layer_gcode
from pathlib import Path
from tempfile import TemporaryDirectory

class DetectMode(unittest.TestCase):
    def setUp(self):
        self.cfg = deepcopy(DEFAULT_CONFIG)
        self.cfg['gcode'].update(z_mode='detect', z_detect_command='Z_DETECT')
        self.cfg['validation']['enforce_machine_limits'] = False
        self.points = [SimpleNamespace(layer_id=l, polygon_id=p, point_id=i, x=10+i, y=10+p, z=1.5*(l+1), offset_index=p, ring_type='OUTER') for l in range(3) for p in range(2) for i in range(3)]
    def test_xy_and_one_probe_per_layer(self):
        lines=render_gcode(self.points,self.cfg).splitlines()
        self.assertEqual(lines.count('Z_DETECT'),3)
        self.assertEqual(lines.count('ARC_ON'),6)
        active=False
        for line in lines:
            if line=='ARC_ON': active=True
            if line=='ARC_OFF': active=False
            if line=='Z_DETECT': self.assertFalse(active)
            if re.match(r'^G[01] ',line): self.assertNotRegex(line,r'\s[ZE][-+0-9]')
        for i,line in enumerate(lines):
            if line=='Z_DETECT':
                self.assertEqual(lines[i-3:i],['ARC_OFF','G4 P300','M400'])
                self.assertEqual(lines[i+1:i+3],['M400','G90'])
    def test_custom_macro(self):
        self.cfg['gcode']['z_detect_command']='MY_DETECT'
        self.assertEqual(render_gcode(self.points,self.cfg).splitlines().count('MY_DETECT'),3)
    def test_fixed_mode_preserved(self):
        self.cfg['gcode']['z_mode']='fixed'
        text=render_gcode(self.points,self.cfg)
        self.assertIn('G0 Z',text)
        self.assertNotIn('Z_DETECT',text)
    def test_incompatible_options(self):
        for section in ['wire_feed','adaptive_control','continuous_spiral']:
            cfg=deepcopy(self.cfg);cfg[section]['enabled']=True
            with self.assertRaises(ValueError): render_gcode(self.points,cfg)
        with self.assertRaises(ValueError): render_gcode(self.points,self.cfg,z_shifts={0:1})

    def test_default_mode(self):
        cfg = deepcopy(DEFAULT_CONFIG)
        cfg['validation']['enforce_machine_limits'] = False
        self.assertEqual(render_gcode(self.points, cfg).splitlines().count('Z_DETECT'), 3)

    def test_single_layer_export(self):
        with TemporaryDirectory() as td:
            p = export_layer_gcode(self.points, 1, self.cfg, Path(td) / 'one.gcode')
            lines = p.read_text().splitlines()
            self.assertEqual(lines.count('Z_DETECT'), 1)
            self.assertEqual(lines.count('ARC_ON'), 2)
            for line in lines:
                if re.match(r'^G[01] ', line): self.assertNotRegex(line, r'\s[ZE][-+0-9]')
