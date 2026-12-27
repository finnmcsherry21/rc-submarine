"""Single source for BOM.md and bom.csv. Prices were read from the linked pages on 2026-12-27 (US dollars, no shipping or tax)."""
import csv, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BR = 'https://bluerobotics.com/store/'; AZ = 'https://www.amazon.com/dp/'; MC = 'https://macdonaldindustrial.com/product/'; DIN = '-metric-socket-head-cap-screw-a2-stainless-steel-din-912-full-thread/'
TUBE = BR+'watertight-enclosures/locking-series/'; TOOL = BR+'cables-connectors/tools/'; SUP = BR+'watertight-enclosures/enclosure-tools-supplies/'
# section, item, part number, need (text), order qty (packs), unit price, url, use
BUY = [
 ('Pressure hull', '3 in cast acrylic locking tube, 240 mm', 'BR-102649-240', '1', 1, 200.00, TUBE+'wte-locking-tube-r1-vp/', 'Pressure hull, rated 150 m'),
 ('Pressure hull', '3 in locking flange, with cord and O-rings', 'BR-100647', '2', 2, 44.00, TUBE+'wte-flange-vp/', 'Both tube ends, double radial O-ring'),
 ('Pressure hull', '3 in aluminum end cap, 7 x M10', 'BR-100949-007', '1', 1, 20.00, TUBE+'wte-end-cap-vp/', 'Aft bulkhead'),
 ('Pressure hull', '3 in polycarbonate dome', 'BR-101059', '1', 1, 38.00, TUBE+'wte-end-cap-vp/', 'Camera window'),
 ('Penetrators', 'WetLink penetrator M10-7.5mm-HC', 'BR-100870-175', '5', 5, 15.00, BR+'cables-connectors/penetrators/wlp-vp/', '4 thruster cables and the tether'),
 ('Penetrators', 'WetLink blank M10', 'BR-100434-010', '1', 1, 7.00, BR+'cables-connectors/wlp-blank/', 'Spare port'),
 ('Penetrators', 'M10 enclosure vent and plug', 'BR-100783', '1', 1, 14.00, SUP+'vent-asm-r1/', 'Vent and vacuum port'),
 ('Tether and backup link', 'Fathom ROV tether, 4 pair 26 AWG, 7.6 mm, per metre', 'BR-100987', '10 m', 10, 9.00, BR+'cables-connectors/cables/fathom-rov-tether-by-the-meter/', 'Ethernet on pairs 1 and 2, backup serial on pairs 3 and 4'),
 ('Tether and backup link', 'CP2102 USB to serial adapter, 3.3 V', 'CP2102', '1', 1, 5.99, AZ+'B0GRGLQXC6', 'Surface end of the backup serial link'),
 ('Tether and backup link', 'RJ45 plugs and crimp tool kit', '', '2 plugs', 1, 19.99, 'https://www.walmart.com/ip/21211051016', 'Tether ends'),
 ('Propulsion', 'APISQUEEN U2 mini thruster', 'U2 mini', '4', 4, 32.00, 'https://www.underwaterthruster.com/products/apisqueen-u2-mini-underwater-thruster-2-1kg-thrust-16v-130w', '2 horizontal, 2 vertical'),
 ('Propulsion', 'Basic ESC 30 A', 'BESC30-R3', '4', 4, 44.00, BR+'thrusters/speed-controllers/besc30-r3/', 'One per thruster'),
 ('Power', 'Samsung 30Q 18650 cell', 'INR18650-30Q', '6', 6, 4.99, 'https://www.18650batterystore.com/products/samsung-30q', '3S2P pack'),
 ('Power', '3S 20 A battery protection board, 4 pack', 'generic', '1', 1, 5.99, AZ+'B0BC75H2F7', 'Pack protection and balance'),
 ('Power', 'Pure nickel strip and insulating tape', 'generic', '1', 1, 7.49, AZ+'B0B23T3LP4', 'Cell links'),
 ('Power', 'Handheld 18650 spot welder', 'generic', '1', 1, 31.99, AZ+'B0F5MD48YF', 'Cell links; do not solder on cells'),
 ('Power', '12.6 V 3 A lithium charger', 'generic', '1', 1, 16.90, AZ+'B096ZJ28MZ', 'Charging with the sled out of the hull'),
 ('Power', 'Keystone 3568 mini blade fuse holder', '3568-20', '3', 3, 1.45, 'https://www.digikey.com/en/products/detail/keystone-electronics/3568-20/9921801', 'F1 thrusters, F2 Pi rail, F3 ESP32 rail'),
 ('Power', 'Mini blade fuse kit, 120 pieces', 'generic', '15 A x1, 3 A x2', 1, 8.09, AZ+'B0DHCCWKCC', 'F1 15 A, F2 and F3 3 A; the rest are spares'),
 ('Power', 'SB560 Schottky diode, 60 V 5 A', 'SB560-T', '2', 2, 0.97, 'https://www.digikey.com/en/products/detail/diodes-incorporated/SB560-T/1934262', 'D1 and D2, keep each logic rail up in a sag'),
 ('Electronics', 'Raspberry Pi Zero 2 W', 'SC1146', '1', 1, 17.25, 'https://www.pishop.us/product/raspberry-pi-zero-2-w/', 'Video and Ethernet link'),
 ('Electronics', 'Raspberry Pi Camera Module 3 Wide', 'SC0873', '1', 1, 38.50, 'https://www.pishop.us/product/raspberry-pi-camera-module-3-wide/', 'Forward camera'),
 ('Electronics', 'Pi Zero camera cable, 22 to 15 pin, 300 mm', 'generic', '1', 1, 4.99, AZ+'B07H3L3LM2', 'The path in the CAD is about 215 mm'),
 ('Electronics', 'W5500 SPI Ethernet module', 'W5500', '1', 1, 9.49, AZ+'B0FZ8T1RBL', 'Pi to tether'),
 ('Electronics', 'microSD card, 32 GB', 'generic', '1', 1, 22.99, AZ+'B0HKPVDF2T', 'Pi storage'),
 ('Leak detection', 'SOS leak sensor with 4 probes', 'BR-101072', '1', 1, 38.00, BR+'sensors-cameras/leak-sensor/sos-leak-sensor/', 'Channel A, one probe at each end'),
 ('Wet fasteners (A2 stainless)', 'M3x12 socket head screw', 'DIN 912', '22', 25, 0.15, MC+'m3-0-5x12mm'+DIN, 'Flanges, keel, sail, tether clamp'),
 ('Wet fasteners (A2 stainless)', 'M3x16 socket head screw', 'DIN 912', '16', 20, 0.16, MC+'m3-0-5x16mm'+DIN, 'Side plates and thrusters'),
 ('Wet fasteners (A2 stainless)', 'M3x20 socket head screw', 'DIN 912', '3', 5, 0.15, MC+'m3-0-5x20mm'+DIN, 'Tether saddle cap'),
 ('Wet fasteners (A2 stainless)', 'M4x14 socket head screw', 'DIN 912', '8', 10, 0.26, MC+'m4-0-7x14mm'+DIN, 'Clamp rings to side plates'),
 ('Wet fasteners (A2 stainless)', 'M4x18 socket head screw', 'DIN 912', '4', 5, 0.21, MC+'m4-0-7x18mm'+DIN, 'Upper to lower clamp rings'),
 ('Wet fasteners (A2 stainless)', 'M4x20 socket head screw', 'DIN 912', '2', 4, 0.13, 'https://www.nutty.com/m4-x-0-7-x-20-socket-head-cap-screw-a2-stainless-steel-din-912/', 'Captive ballast'),
 ('Wet fasteners (A2 stainless)', 'M4 nylon insert lock nut', 'DIN 985', '2', 4, 0.13, 'https://onesourcesupplyco.com/products/m4-x-0-7-coarse-din-985-18-8-a2-stainless-steel-nylon-insert-lock-nut', 'Captive ballast'),
 ('Ballast and buoyancy', 'Stainless ballast weight, 200 g', 'BALLAST-200G-R2', '2', 2, 14.00, BR+'watertight-enclosures/ballast/ballast-200g-r2-rp/', 'Keel'),
 ('Ballast and buoyancy', 'XPS foam panel, 1 in x 2 ft x 2 ft', 'Foamular NGX 9WE', '1', 1, 12.12, 'https://partnersupplyusa.com/products/owens-corning-9we-owens-corning-foamular-ngx-project-panel-xps-rigid-foam-board-insulation-1-in-x-2-ft-x-2-ft', 'Foam deck, saddle and keel block; the saddle is two glued layers. 15 psi foam: 4 m depth limit'),
 ('Ballast and buoyancy', 'Silicone sheet, 1 mm, adhesive back, 3 pack', 'generic', '1', 1, 16.49, AZ+'B0FR8RZ64B', 'Clamp ring pads'),
 ('Wire and consumables', 'Silicone wire 16 AWG, red and black', 'generic', '0.2 m', 1, 8.88, AZ+'B0746HRVZP', 'Pack, F1 and buses'),
 ('Wire and consumables', 'Silicone wire 18 AWG, red and black', 'generic', '0.5 m', 1, 7.99, AZ+'B075L5WL4Y', 'ESC feeds'),
 ('Wire and consumables', 'Silicone wire 20 AWG, colour kit', 'generic', '1 m', 1, 19.98, AZ+'B06Y5JBW8B', 'Both logic feeds, also the 22 AWG runs'),
 ('Wire and consumables', 'Solder and flux', 'generic', '1', 1, 8.59, AZ+'B0BKZKX4GK', 'All joints'),
 ('Wire and consumables', 'Adhesive lined heat shrink kit', 'generic', '1', 1, 12.74, 'https://www.walmart.com/ip/18599268774', 'All joints, tether splice'),
 ('Wire and consumables', 'Molykote 111 silicone grease, 6 g', 'Molykote 111', '1', 1, 3.00, 'https://clivecoffee.com/products/dow-111-food-safe-lubricant', 'O-rings'),
 ('Wire and consumables', 'Silica gel packs', 'generic', '1', 1, 7.79, AZ+'B00DNRI6HQ', 'Stops dome fog'),
 ('Wire and consumables', 'Zip ties', 'generic', '1', 1, 4.99, AZ+'B07P6JDW9L', 'Prop guards, cables, tether saddle, foam keel'),
 ('Assembly and test tools', 'WetLink plug wrench, 14 mm', 'BR-100369-014', '1', 1, 18.00, TOOL+'wlp-plug-wrench-vp/', 'Penetrator plugs'),
 ('Assembly and test tools', 'WetLink bulkhead wrench, M10', 'BR-100977-010', '1', 1, 18.00, TOOL+'wlp-bulkhead-wrench/', 'Penetrator bodies'),
 ('Assembly and test tools', 'Vacuum plug', 'BR-101118', '1', 1, 8.00, SUP+'vacuum-plug/', 'Connects the pump to the vent port'),
 ('Assembly and test tools', 'Hand vacuum pump with gauge', 'generic', '1', 1, 19.99, AZ+'B0H68TS4CN', 'Leak test before every dive'),
]
# item, need, owned, use
OWN = [
 ('ESP32 DevKit V1 Type-C', '1', '1', 'Thruster control, second leak input, backup link'),
 ('GY-521 MPU-6050 module', '1', '1', 'Attitude'),
 ('LM2596 buck converter', '2', '5', 'Buck A for the Pi, buck B for the ESP32'),
 ('1000 uF 25 V capacitor', '2', '10', 'C1 and C2 hold-up'),
 ('1:4 lever wire connector', '2', '2', 'Positive and negative buses, five ports each'),
 ('Resistors (100k, 22k, 470 ohm)', '5', '120 mixed', 'Battery divider, backup link; check the values are in the kit'),
 ('Dupont wire', '29', '1000', 'All 26 AWG signal runs'),
 ('DC barrel jack to wires', '1', '1', 'Charge lead on the pack'),
 ('PLA filament', '618 g', 'on hand', '5 plates'),
 ('Electrical tape', '1', '1', 'Insulation'),
 ('M2x4 screw 12.9', '2', '20', 'Dry side only'),
 ('M2x6 screw 12.9', '10', '20', 'Dry side only'),
 ('M2x8 screw 12.9', '2', '20', 'Dry side only'),
 ('M3x4 screw 12.9', '2', '20', 'Dry side only'),
 ('M3x8 screw 12.9', '16', '20', 'Dry side only'),
 ('M2x4 heat-set insert', '14', '30', 'Sled'),
 ('M3x4 heat-set insert', '14', '30', 'Sled and internals'),
 ('M3x6 heat-set insert', '10', '30', 'Clamp rings and sail'),
 ('M3x8 heat-set insert', '3', '30', 'Tether saddle'),
 ('M4x6 heat-set insert', '12', '22', 'Clamp rings'),
 ('Bambu Lab P2S', '1', '1', 'Printing'),
 ('Soldering iron with insert tips', '1', '1', 'Wiring and inserts'),
 ('Metric hex keys', '1', '1', 'Screws'),
 ('Wire cutter and stripper', '1', '1', 'Wiring'),
 ('Multimeter', '1', '1', 'Checks before power'),
 ('Digital calipers', '1', '1', 'Fit checks'),
]
OPT = [
 ('Third 200 g ballast weight', 14.00, BR+'watertight-enclosures/ballast/ballast-200g-r2-rp/', 'Brings fresh water buoyancy close to neutral. It needs its own mount; the keel holds two.'),
 ('WetLink assembly block', 22.00, TOOL+'wlp-assembly-block-r1-rp/', 'Holds the penetrator while tightening.'),
 ('Blue Robotics vacuum pump kit', 98.00, SUP+'vacuum-pump-kit-r2-rp/', 'Replaces the $19.99 pump and the vacuum plug.'),
]
tot = round(sum(q*p for *_, q, p, _, _ in BUY), 2)
if __name__ == '__main__':
    L = ['# Bill of materials', '', f'**To buy: ${tot:,.2f}**, {len(BUY)} lines. Already owned: {len(OWN)} lines, $0.', '',
         'Prices are US dollars, read on December 27, 2026, before shipping and tax. Order quantities are rounded up where a spare is cheap. Owned parts come from the hardware inventory. Same data as a spreadsheet: [bom.csv](bom.csv).', '', '## To buy', '']
    secs = list(dict.fromkeys(b[0] for b in BUY))
    L += ['| Group | Subtotal |', '|---|---|'] + [f'| {s} | ${sum(b[4]*b[5] for b in BUY if b[0]==s):,.2f} |' for s in secs] + [f'| **Total** | **${tot:,.2f}** |', '']
    for s in secs:
        L += [f'### {s}', '', '| Item | Part number | Need | Order | Unit | Subtotal | Use |', '|---|---|---|---|---|---|---|']
        L += [f'| [{i}]({u}) | {pn or "-"} | {n} | {q} | ${p:.2f} | ${q*p:.2f} | {use} |' for sec, i, pn, n, q, p, u, use in BUY if sec == s] + ['']
    L += ['## Already owned, $0', '', '| Item | Need | Owned | Use |', '|---|---|---|---|'] + [f'| {i} | {n} | {o} | {u} |' for i, n, o, u in OWN] + ['']
    L += ['## Optional, not in the total', '', '| Item | Price | Why |', '|---|---|---|'] + [f'| [{i}]({u}) | ${p:.2f} | {w} |' for i, p, u, w in OPT] + ['']
    L += ['## Notes', '',
     '- **Wet screws must be stainless.** The screws in the inventory are 12.9 alloy steel and rust in water, so all 55 wet screws and 2 lock nuts are bought in A2.',
     '- **Tether.** The design uses the 7.6 mm four pair Fathom ROV tether, because the backup serial link needs two spare pairs. The 4.0 mm Slim tether has only one pair and cannot do this. 10 m is an assumption; change the length to suit.',
     '- **Fuses.** The blade fuses in the inventory are the larger ATO size and do not fit the Keystone 3568 holder, which takes mini blades.',
     '- **Thruster direction.** Order two clockwise and two counter-clockwise thrusters if the seller offers the choice.',
     '- **Camera cable.** The 38 mm Pi Zero cable is too short for this layout.',
     '- **Small orders.** The screws are priced per piece. Shipping and minimum order charges were not checked.', '']
    open(ROOT+'/BOM.md', 'w').write('\n'.join(L))
    with open(ROOT+'/bom.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['Status', 'Group', 'Item', 'Part number', 'Need', 'Owned', 'Order qty', 'Unit price USD', 'Subtotal USD', 'Use', 'URL'])
        for s, i, pn, n, q, p, u, use in BUY: w.writerow(['Buy', s, i, pn, n, 0, q, f'{p:.2f}', f'{q*p:.2f}', use, u])
        for i, n, o, u in OWN: w.writerow(['Owned', 'Inventory', i, '', n, o, 0, '0.00', '0.00', u, ''])
        w.writerow(['', '', 'Total to buy', '', '', '', '', '', f'{tot:.2f}', '', ''])
    print(len(BUY), len(OWN), tot)
