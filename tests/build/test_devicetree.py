"""Interrupt providers must stay resolvable by XNU in the generated ADT."""
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts'))
from unixnu.devicetree import generate
from unixnu.util import Error, tool

TREE = '''/dts-v1/;
/ {
    model = "Test";
    compatible = "test,board";
    #address-cells = <2>;
    #size-cells = <2>;
    %(root)s
    memory@80000000 { device_type = "memory"; reg = <0 0x80000000 0 0x40000000>; };
    cpus {
        #address-cells = <1>;
        #size-cells = <0>;
        timebase-frequency = <19200000>;
        cpu@0 { reg = <0>; compatible = "arm,armv8"; };
    };
    soc {
        #address-cells = <2>;
        #size-cells = <2>;
        ranges;
        intc: interrupt-controller@17000000 {
            compatible = "arm,gic-v3";
            reg = <0 0x17000000 0 0x10000>;
            %(intc)s
        };
        clock: clock-controller@10000000 {
            compatible = "test,clock";
            unixnu,adt-name = "clock";
            #clock-cells = <1>;
            reg = <0 0x10000000 0 0x1000>;
        };
        uart@11000000 {
            compatible = "test,uart";
            unixnu,adt-name = "uart";
            reg = <0 0x11000000 0 0x1000>;
            clocks = <&clock 0>;
            %(uart)s
        };
    };
};
'''
PROVIDER = 'interrupt-controller; unixnu,adt-name = "intc"; #interrupt-cells = <3>;'
MODES = {
    'explicit': ('', 'interrupt-parent = <&intc>; interrupts = <0 42 4>;'),
    'inherited': ('interrupt-parent = <&intc>;', 'interrupts = <0 42 4>;'),
    'parent-only': ('', 'interrupt-parent = <&intc>;'),
}
DEFECTS = {
    'unexported': 'interrupt-controller; #interrupt-cells = <3>;',
    'disabled': PROVIDER + ' status = "disabled";',
    'missing-cells': 'interrupt-controller; unixnu,adt-name = "intc";',
    'zero-cells': 'interrupt-controller; unixnu,adt-name = "intc"; #interrupt-cells = <0>;',
    'not-a-controller': 'unixnu,adt-name = "intc"; #interrupt-cells = <3>;',
}


def adt(blob):
    """Map each ADT node path to its properties."""
    nodes = {}

    def walk(offset, parent):
        count, children = struct.unpack_from('<II', blob, offset)
        offset += 8
        properties = {}
        for _ in range(count):
            key, length = struct.unpack_from('<32sI', blob, offset)
            offset += 36
            properties[key.rstrip(b'\0').decode()] = blob[offset:offset + length]
            offset += -(-length // 4) * 4
        name = properties['name'].rstrip(b'\0').decode()
        path = f'{parent}/{name}'
        nodes[path] = properties
        for _ in range(children):
            offset = walk(offset, path)
        return offset

    walk(0, '')
    return nodes


def build(mode, provider=PROVIDER, uart=None):
    root, default = MODES[mode]
    uart = default if uart is None else uart
    with tempfile.TemporaryDirectory() as directory:
        source, output = Path(directory) / 'test.dts', Path(directory) / 'test.dtb'
        source.write_text(TREE % dict(root=root, intc=provider, uart=uart))
        subprocess.run([tool('dtc', 'brew install dtc'), '-q', '-I', 'dts', '-O', 'dtb', '-o', output, source], check=True)
        return generate(output, {})


class InterruptProviderTests(unittest.TestCase):
    def test_exported_provider_resolves(self):
        for mode in MODES:
            with self.subTest(mode=mode):
                nodes = adt(build(mode))
                handle = nodes['/device-tree/arm-io/intc']['AAPL,phandle']
                self.assertEqual(handle, nodes['/device-tree/arm-io/intc']['phandle'])
                self.assertEqual(nodes['/device-tree/arm-io/uart']['interrupt-parent'], handle)
                self.assertIn('phandle', nodes['/device-tree/arm-io/clock'])
                self.assertNotIn('AAPL,phandle', nodes['/device-tree/arm-io/clock'])

    def test_unresolvable_provider_is_rejected(self):
        for mode in MODES:
            for defect, provider in DEFECTS.items():
                with self.subTest(mode=mode, defect=defect), self.assertRaisesRegex(Error, 'interrupt provider'):
                    build(mode, provider)

    def test_specifier_width_is_checked(self):
        with self.assertRaisesRegex(Error, 'interrupt specifier is invalid'):
            build('explicit', uart='interrupt-parent = <&intc>; interrupts = <0 42>;')
        with self.assertRaisesRegex(Error, 'interrupt specifier is invalid'):
            build('explicit', uart='interrupt-parent = <&intc>; interrupts;')

    def test_interrupt_parent_is_one_phandle(self):
        with self.assertRaisesRegex(Error, 'interrupt-parent requires one cell'):
            build('parent-only', uart='interrupt-parent = <&intc &intc>;')


if __name__ == '__main__':
    unittest.main()
