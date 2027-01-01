from pathlib import Path
import csv, json, uuid, os

os.chdir(Path(__file__).resolve().parents[1])
H = Path("hardware")
L = H / "Sprig.pretty"
L.mkdir(exist_ok=True)


def uid(key):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "sprig/" + key))


root = uid("sheet")
P = {}


def part(ref, val, mp, xy, sch, fp, nets, names="", types="", label=(0, -2)):
    P[ref] = (
        val,
        mp,
        xy,
        sch,
        fp,
        nets.split(),
        (names or nets).split(),
        types.split(),
        label,
    )


part(
    "J1",
    "USB-C 5V",
    "GCT USB4125-GF-A",
    (9, 28.6),
    (48, 60),
    "USB4125",
    "CC1 USB5 GND CC2 USB5 GND GND",
    "CC1 VBUS GND CC2 VBUS GND Shield",
    "passive power_out power_out passive passive passive passive",
    (-6.7, -4),
)
for i, (pos, s, ns) in enumerate(
    [
        ((9, 13), (147, 55), "VIN_M GND VIN_M - VDD"),
        ((20, 25), (147, 112), "VIN_E GND ENABLE - EPD"),
    ],
    2,
):
    part(
        "U" + str(i),
        "AP2112K-3.3",
        "Diodes AP2112K-3.3TRG1",
        pos,
        s,
        "SOT23_5",
        ns,
        "IN GND EN NC OUT",
        "power_in power_in input passive power_out",
        (0, -2.55),
    )
part(
    "U1",
    "STM32G030F6P6",
    "ST STM32G030F6P6",
    (26, 13),
    (293, 78),
    "TSSOP20",
    "- - USER VDD GND NRST LED ENABLE PA2 PA3 BUSY CLK DC MOSI - CS RST SWDIO SWCLK -",
    "PB7/PB8 PB9/PC14 PC15 VDD/VDDA VSS/VSSA NRST PA0 PA1 PA2 PA3 PA4 PA5 PA6 PA7 PB0/1/2/PA8 PA11 PA12 PA13 PA14/BOOT0 PB3/4/5/6",
    "bidirectional bidirectional bidirectional power_in power_in bidirectional output output bidirectional bidirectional input output output output bidirectional output output bidirectional input bidirectional",
    (0, -4.7),
)
for r, v, x, y, s, n, vert in [
    ("J2", "SWD", 21, 2.5, (362, 65), "NRST VDD GND SWDIO SWCLK", False),
    ("J4", "UART2", 24, 29, (369, 116), "PA2 PA3 GND VDD", False),
]:
    k = len(n.split())
    part(
        r,
        v,
        f"Samtec TSW-1{k:02}-07-G-S",
        (x, y),
        s,
        "Header" + str(k),
        n,
        label=(-3, -1.7) if vert else ((0, 2.05) if r == "J4" else (-3, 0)),
    )


def chip(r, v, x, y, s, n, vert=False, lab=(0, -1.65)):
    mp = {
        "10k": "Yageo RC0805FR-0710KL",
        "5k1": "Yageo RC0805FR-075K1L",
        "1k": "Yageo RC0805FR-071KL",
        "100k": "Yageo RC0805FR-07100KL",
        "100n": "Murata GRM21BR71H104KA01L",
        "4u7": "Murata GRM21BR61A475KA73L",
        "2u2": "Murata GRM21BR71A225KA01L",
        "RED": "Lite-On LTST-C170KRKT",
    }[v]
    part(
        r,
        v,
        mp,
        (x, y),
        s,
        ("LED" if r == "D1" else r[0]) + "0805" + ("V" if vert else ""),
        n,
        "K A" if r == "D1" else "1 2",
        label=lab,
    )


chip("R1", "5k1", 7.9, 21.6, (48, 95), "GND CC1", True, (-1.6, -2.1))
chip("R2", "5k1", 10.1, 21.6, (48, 114), "GND CC2", True, (1.6, -1.88))
chip("C1", "2u2", 5, 13, (106, 55), "VIN_M GND", True, (-2.1, 0))
chip("C2", "4u7", 13, 13, (197, 55), "VDD GND", True, (2.1, 0))
chip("C3", "2u2", 16, 25, (106, 112), "VIN_E GND", True, (0, -2.55))
chip("C4", "4u7", 24, 24, (197, 112), "EPD GND", True, (2.25, 0))
chip("R3", "100k", 20, 29, (147, 142), "GND ENABLE", False, (0, 1.6))
chip("C5", "100n", 20, 12.65, (249, 126), "VDD GND", True, (-2.35, 0))
chip("C6", "4u7", 17.5, 10, (298, 126), "VDD GND", True, (-2.25, 0))
chip("C7", "100n", 17.3, 15.4, (324, 132), "NRST GND", True, (-2.35, 0))
chip("R4", "1k", 17, 19.8, (96, 195), "ANODE LED")
chip("D1", "RED", 12, 18.4, (149, 195), "GND ANODE")
chip("R5", "100k", 36, 24, (362, 214), "CS EPD", True, (-2.3, 0))


# UC8253 glass drive. J3 is rotated so its insertion side faces the right edge.
part(
    "J3",
    "FH26-25S",
    "Hirose FH26-25S-0.3SHW(05)",
    (69, 15),
    (290, 200),
    "FH26",
    "- GDR RESE VGL VGH - - GND BUSY RST DC CS CLK MOSI EPD EPD GND CORE VPP VSH PREVGH VSL PREVGL VCOM - GND",
    "NC GDR RESE VGL VGH TSCL TSDA BS BUSY RES DC CS SCLK SDI VDDIO VCI VSS VDD VPP VSH PREVGH VSL PREVGL VCOM NC MP",
    "passive output input passive passive passive passive input output input input input input input power_in power_in power_in passive passive passive passive passive passive passive passive passive",
    (0, -6),
)
part(
    "Q1",
    "Si1308EDL",
    "Vishay Si1308EDL-T1-GE3",
    (57, 25),
    (467, 79),
    "SC70",
    "GDR RESE SW",
    "G S D",
    "input passive passive",
    (0, 1.95),
)
part(
    "L1",
    "10uH",
    "Bourns SRN4018-100M",
    (53, 20),
    (466, 42),
    "SRN4018",
    "EPD SW",
    "1 2",
    label=(0, -2.95),
)
chip("R6", "10k", 52, 25, (465, 111), "GDR GND", False, (0, 1.6))
part(
    "R7",
    "0R47",
    "Yageo RL1206FR-070R47L",
    (57, 29),
    (516, 111),
    "R1206",
    "RESE GND",
    "1 2",
    label=(0, 1.65),
)
for i, (x, y, n) in enumerate(
    [(66, 25, "FLY PREVGL"), (65, 29, "GND FLY"), (59, 20, "PREVGH SW")], 2
):
    part(
        "D" + str(i),
        "MBR0530",
        "onsemi MBR0530T1G",
        (x, y),
        (522, 36 + 18 * (i - 2)),
        "SOD123",
        n,
        "K A",
        label=(0, 1.7),
    )
for i, (x, y, n) in enumerate(
    [
        (61.1, 25, "SW FLY"),
        (44, 20, "EPD GND"),
        (64, 20, "PREVGH GND"),
        (71, 24, "VGL GND"),
        (70.15, 28, "VGH GND"),
        (58, 12.8, "EPD GND"),
        (59, 10, "CORE GND"),
        (55, 10, "VPP GND"),
        (63, 10, "VSH GND"),
        (63, 4, "VSL GND"),
        (59, 4, "PREVGL GND"),
        (55, 4, "VCOM GND"),
    ],
    8,
):
    big = i in (8, 9, 12)
    part(
        "C" + str(i),
        "4u7 50V" if big else "1u 50V",
        "Murata GRM31CR71H475KA12L" if big else "Murata GRM21BR71H105KA12L",
        (x, y),
        (438 + 47 * ((i - 8) % 3), 164 + 24 * ((i - 8) // 3)),
        "C1206" if big else ("C0805V" if y in (4, 10) else "C0805"),
        n,
        "1 2",
        label=(0, -2.25 if y in (4, 10) else 1.65),
    )


# Protected input, independent 5 V measurement links and human interface.
part(
    "F1",
    "PTC 250mA",
    "Littelfuse 1206L025YR",
    (-1, 24),
    (52, 290),
    "F1206",
    "USB5 VBUS",
    "IN OUT",
    "passive power_out",
    (0, 1.8),
)
for i, x, y, n in [(5, 1, 20, "USB5"), (6, 4.5, 22, "CC1"), (7, 13.5, 22, "CC2")]:
    part(
        f"D{i}",
        "ESD 5V",
        "Nexperia PESD5V0S1BA",
        (x, y),
        (52 + (i - 5) * 54, 320),
        "ESD323",
        ("GND CC1" if i == 6 else n + " GND"),
        "1 2",
        label=(0, -1.55),
    )
for i, x, y, n in [(8, 3, 9, "VIN_M"), (9, 16.3, 29, "VIN_E")]:
    part(
        f"R{i}",
        "0R",
        "Yageo RC0805JR-070RL",
        (x, y),
        (110 + (i - 8) * 54, 290),
        "R0805",
        "VBUS " + n,
        "IN OUT",
        "passive power_out",
        (0, 1.65),
    )
for i, x, n in [(1, 8, "NRST"), (2, 16, "USER")]:
    part(
        f"SW{i}",
        "RESET" if i == 1 else "USER",
        "C&K KMR221GLFS",
        (-7, x),
        (255 + (i - 1) * 60, 290),
        "KMR2",
        n + " GND",
        "1 2",
        label=(0, 2.35),
    )
for i, (x, y, n) in enumerate(
    [
        (-4, 21, "VBUS"),
        (13, 7.6, "VDD"),
        (28, 22, "EPD"),
        (-8, 22, "GND"),
        (49, 28, "GND"),
        (20, 7, "NRST"),
        (34, 20, "CLK"),
        (34, 9, "MOSI"),
        (31, 20, "BUSY"),
        (47, 23, "GDR"),
        (52.3, 28, "RESE"),
        (67.2, 21.3, "PREVGH"),
        (70.5, 21, "PREVGL"),
        (52, 5, "VCOM"),
    ],
    1,
):
    part(
        f"TP{i}",
        n,
        "PCB copper",
        (x, y),
        (55 + 62 * ((i - 1) % 7), 355 + 29 * ((i - 1) // 7)),
        "Probe",
        n,
        "TP",
        label=(0, 1.42),
    )


def pads(fp):
    if fp == "Probe":
        return [("1", 0, 0, 1, 1, 0)]
    if fp == "KMR2":
        return [
            (str(i), x, y, 0.9, 1, 0)
            for i, y in enumerate([-0.8, 0.8], 1)
            for x in [-2.05, 2.05]
        ]
    if fp == "ESD323":
        return [(str(i), x, 0, 0.85, 1, 0) for i, x in enumerate([-1.05, 1.05], 1)]
    if fp == "F1206":
        fp = "R1206"
    if fp == "FH26":
        return [
            (
                str(i),
                1.4 if i % 2 else -1.475,
                round((13 - i) * 0.3, 2),
                0.8 if i % 2 else 0.65,
                0.3,
                0,
            )
            for i in range(1, 26)
        ] + [("MP", 1.125, t, 0.95, 0.4, 0) for t in (-4.3, 4.3)]
    if fp == "SC70":
        return [
            ("1", -0.95, -0.65, 0.9, 0.4, 0),
            ("2", -0.95, 0.65, 0.9, 0.4, 0),
            ("3", 0.95, 0, 0.9, 0.4, 0),
        ]
    if fp in ("SRN4018", "R1206", "C1206", "SOD123"):
        off, h, g = {"SRN4018": (1.525, 1.5, 3.6), "SOD123": (1.65, 0.95, 1.25)}.get(
            fp, (1.45, 1.2, 1.8)
        )
        return [(str(i + 1), t, h * 0, h, g, 0) for i, t in enumerate([-off, off])]

    if "0805" in fp:
        return [
            (
                (str(i + 1), 0, t, 1.35, 1, 0)
                if fp.endswith("V")
                else (str(i + 1), t, 0, 1, 1.35, 0)
            )
            for i, t in enumerate([-1, 1])
        ]
    if fp == "USB4125":
        return [
            (p, x, -3.08, w, 1.2, 0)
            for p, x, w in zip(
                "A5 A9 A12 B5 B9 B12".split(),
                [-0.5, 1.52, 2.75, 0.5, -1.52, -2.75],
                [0.7, 0.76, 0.8, 0.7, 0.76, 0.8],
            )
        ] + [
            ("SH", x, y, 1.1, 1.7, "oval 0.6 1.2")
            for x in [-4.32, 4.32]
            for y in [-3, 0.8]
        ]
    if fp == "SOT23_5":
        return [
            (str(i + 1), x, y, 1.1, 0.6, 0)
            for i, (x, y) in enumerate(
                [(-1.15, -0.95), (-1.15, 0), (-1.15, 0.95), (1.15, 0.95), (1.15, -0.95)]
            )
        ]
    if fp == "TSSOP20":
        return [
            (
                str(i + 1),
                -3.2 if i < 10 else 3.2,
                round(((i if i < 10 else 19 - i) - 4.5) * 0.65, 3),
                1.5,
                0.36,
                0,
            )
            for i in range(20)
        ]
    return [
        (
            str(i + 1),
            0 if fp == "Header8" else i * 2.54,
            i * 2.54 if fp == "Header8" else 0,
            1.8,
            1.8,
            1,
        )
        for i in range(int(fp[-1]))
    ]


with open("BOM.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["References", "Quantity", "Value", "Manufacturer and MPN", "Package"])
    for m in dict.fromkeys(p[1] for p in P.values() if p[4] != "Probe"):
        refs = [r for r, p in P.items() if p[1] == m]
        p = P[refs[0]]
        w.writerow(
            [
                " ".join(refs),
                len(refs),
                ("KMR221GLFS" if p[4] == "KMR2" else p[0]),
                m,
                p[4].removesuffix("V"),
            ]
        )
    w.writerow(["LCD1", 1, "3.1 inch UC8253", "Good Display GDEY031T10", "external"])
for kind, uri in [("sym", "Sprig.kicad_sym"), ("fp", "Sprig.pretty")]:
    (H / (kind + "-lib-table")).write_text(
        f'({kind}_lib_table (version 7) (lib (name "Sprig")(type "KiCad")(uri "${{KIPRJMOD}}/{uri}")(options "")(descr "Local")))'.replace(
            "\\$", "$"
        )
    )


def fx(sz=1.27, ext=""):
    return f"(effects(font(size {sz} {sz})){ext})"


sch = []
libs = {}


def note(t, x, y, z=2):
    sch.append(f'(text "{t}" (at {x} {y} 0){fx(z,"(justify left)")})')


note("SPRIG    /    G0      +      ELECTRONIC PAPER", 25, 23, 3.4)
for x, y, t in [
    (25, 36, "01    USB-C    /    sink only"),
    (92, 36, "02    Logic    /    3.3 V"),
    (92, 91, "03    Display    /    switched 3.3 V"),
    (232, 36, "04    Core    /    HSI16 + SWD"),
    (25, 165, "05    Heartbeat    /    PA0 sources current"),
    (230, 153, "06    Panel    /    SPI mode 0"),
]:
    note(t, x, y)
note("J3 direct flex  /  BS low selects 4-wire SPI.", 231, 249, 1.5)
note("Keep ENABLE low until GPIO setup. Release bus before shutdown.", 91, 157, 1.45)
note("C5 at U1 pins 4 and 5. All ceramic capacitors rated at least 10 V.", 25, 229, 1.5)
note("J2 pin 2 senses target voltage. Power through J1 only.", 25, 238, 1.5)


note("07    UC8253    /    boost and inverter", 421, 21)
note("08    Reservoirs    /    50 V ceramics", 415, 141)
note("D4 rectifies SW. C8 transfers charge to D2/D3 for PREVGL.", 420, 271, 1.5)
note(
    "All high voltage nets local to J3. Disconnect power before flex insertion.",
    420,
    282,
    1.5,
)


note("09    Input protection    /    open R8 or R9 for branch current", 25, 269)
note("10    Controls    /    active low", 230, 269)
note("11    Probe map    /    TP4 and TP5 ground", 25, 337)
note("SPI1  PA5 / PA7    |    USART2  PA2 / PA3    |    USER  PC15", 230, 314, 1.6)
note("3.1 inch GDEY031T10    /    direct FPC", 421, 314, 1.6)
for x1, y1, x2, y2 in [
    (19, 30, 80, 150),
    (86, 30, 224, 83),
    (86, 85, 224, 151),
    (228, 30, 402, 142),
    (19, 161, 220, 217),
    (226, 145, 401, 260),
    (410, 16, 568, 129),
    (410, 134, 568, 258),
    (19, 263, 218, 332),
    (224, 263, 403, 332),
    (19, 333, 465, 395),
]:
    sch.append(
        f'(rectangle(start {x1} {y1})(end {x2} {y2})(stroke(width 0.25)(type default))(fill(type none))(uuid {uid(str(x1)+":"+str(y1))}))'
    )


def line(a, b, c, d):
    return f"(polyline(pts(xy {a} {b})(xy {c} {d}))(stroke(width 0.3)(type default))(fill(type none)))"


for ref, (val, mp, xy, (x, y), fp, nets, names, types, lab) in P.items():
    x, y = [round(round(v / 1.27) * 1.27, 3) for v in (x, y)]
    small = len(nets) == 2
    name = (
        ("Schottky" if ref[0] == "D" and ref != "D1" else ref[0])
        if small
        else val.replace(" ", "_")
    )
    if fp == "Probe":
        name = "TestPoint"
    if fp == "KMR2":
        name = "Push"
    if fp == "ESD323":
        name = "TVS"
    if ref in ("R8", "R9"):
        name = "Link"
    ids = list(dict.fromkeys(p[0] for p in pads(fp)))
    assert len(ids) == len(nets) == len(names)
    h = 2.54 if small else (len(ids) + 1) // 2 * 2.54 + 1.27
    d = 2.54 if small else 11.43
    body = f"(rectangle(start {-d} {h})(end {d} {-h})(stroke(width 0.3)(type default))(fill(type background)))"
    if small:
        body = f"(rectangle(start -2.54 1.016)(end 2.54 -1.016)(stroke(width 0.3)(type default))(fill(type none)))"
        if ref[0] == "C":
            body = (
                line(-2.54, 0, -0.6, 0)
                + line(0.6, 0, 2.54, 0)
                + "".join(line(i, -2, i, 2) for i in [-0.6, 0.6])
            )
        if ref == "D1":
            body = (
                line(-2.54, 0, 2.54, 0)
                + line(-1.3, -1.6, -1.3, 1.6)
                + line(1.3, -1.6, 1.3, 1.6)
                + line(1.3, -1.6, -1.3, 0)
                + line(1.3, 1.6, -1.3, 0)
                + line(0, 1.5, -1, 2.5)
                + line(1, 1.5, 0, 2.5)
            )
    if name == "TestPoint":
        body = (
            line(-11.43, 0, -2, 0)
            + "(circle(center 0 0)(radius 2)(stroke(width 0.3)(type default))(fill(type none)))"
        )
    if name == "Push":
        body = (
            line(-2.54, 0, -1.6, 0)
            + line(1.6, 0, 2.54, 0)
            + line(-1.6, 0, 1.6, 1.5)
            + line(0, 1.6, 0, 2.4)
        )
    if name == "TVS":
        body = (
            line(-2.54, 0, 2.54, 0)
            + "".join(
                line(x, 1.4, x, -1.4) + line(x, 1.4, 0, 0) + line(x, -1.4, 0, 0)
                for x in [-1.6, 1.6]
            )
            + line(0, -1.4, 0, 1.4)
        )
    if name == "Schottky":
        body = (
            line(-2.54, 0, 2.54, 0)
            + line(-1.3, -1.6, -1.3, 1.6)
            + line(1.3, -1.6, 1.3, 1.6)
            + line(1.3, -1.6, -1.3, 0)
            + line(1.3, 1.6, -1.3, 0)
            + line(-1.3, 1.6, -0.6, 1.6)
            + line(-1.3, -1.6, -2, -1.6)
        )
    if name == "L":
        body = "".join(
            f"(arc(start {i*1.27} 0)(mid {(i+.5)*1.27} .635)(end {(i+1)*1.27} 0)(stroke(width .25)(type default))(fill(type none)))"
            for i in range(-2, 2)
        )
    pins = ""
    for i, (n, t, k) in enumerate(zip(nets, names, ids)):
        a = -1 if i < (len(ids) + 1) // 2 else 1
        px = a * (d + 2.54)
        py = (
            0
            if small
            else round(h - 3.81 - 5.08 * (i if a == -1 else len(ids) - 1 - i), 3)
        )
        pins += f'(pin {types[i] if types else "passive"} line(at {px} {py} {0 if a<0 else 180})(length 2.54)(name "{t}" {fx(1.1)})(number "{k}" {fx(1)}))'
        X = round(x + px, 3)
        Y = round(y - py, 3)
        b = round(X + a * 3.81, 3)
        if n == "-":
            sch.append(f'(no_connect(at {X} {Y})(uuid {uid(ref+k+"nc")}))')
        else:
            sch.append(
                f'(wire(pts(xy {X} {Y})(xy {b} {Y}))(stroke(width 0)(type default))(uuid {uid(ref+k+"w")}))(label "{n}"(at {b} {Y} {180 if a<0 else 0}){fx(1.2,"(justify "+("right" if a<0 else "left")+" bottom)")}(uuid {uid(ref+k+"l")}))'
            )
    hide = "(pin_numbers hide)(pin_names hide)" if small else "(pin_names(offset 1))"
    libs[name] = (
        f'{hide}(in_bom yes)(on_board yes)(property "Reference" "{ref[0]}"(at 0 {h+2} 0){fx()})(property "Value" "{name}"(at 0 {-h-2} 0){fx()})(symbol "{name}_1_1"{body}{pins})'
    )
    ins = f'(symbol(lib_id "Sprig:{name}")(at {x} {y} 0)(unit 1)(in_bom yes)(on_board yes)(uuid {uid(ref)})(property "Reference" "{ref}"(at {x} {y-h-2} 0){fx()})(property "Value" "{val}"(at {x} {y+h+2} 0){fx()})(property "Footprint" "Sprig:{fp}"(at {x} {y} 0){fx(1,"(hide yes)")})'
    if fp == "Probe":
        ins = ins.replace("(in_bom yes)", "(in_bom no)")
    sch.append(
        ins
        + "".join(f'(pin "{k}"(uuid {uid(ref+k+"p")}))' for k in ids)
        + f'(instances(project "Sprig"(path "/{root}"(reference "{ref}")(unit 1)))))'
    )


def lib(pre):
    return "\n".join(f'(symbol "{pre}{n}" {s})' for n, s in libs.items())


(H / "Sprig.kicad_sym").write_text(
    '(kicad_symbol_lib(version 20231120)(generator "sprig")' + lib("") + ")"
)
(H / "Sprig.kicad_sch").write_text(
    f'(kicad_sch(version 20231120)(generator "sprig")(uuid {root})(paper "A2")(title_block(title "Sprig G0 | USB powered EPD controller")(rev "D"))(lib_symbols{lib("Sprig:")})\n'
    + "\n".join(sch)
    + '(sheet_instances(path "/"(page "1"))))'
)

pro = H / "Sprig.kicad_pro"
j = json.loads(pro.read_text())
j["meta"]["filename"] = pro.name
j["board"]["design_settings"]["rules"].update(
    min_clearance=0.2,
    min_track_width=0.2,
    min_via_diameter=0.6,
    min_via_annular_width=0.15,
    min_silk_clearance=0.15,
    min_text_thickness=0.12,
    min_hole_clearance=0.25,
)
pro.write_text(
    json.dumps(j, indent=2).replace('"sch_revision": "C"', '"sch_revision": "D"')
)
N = {
    n: i + 1
    for i, n in enumerate(sorted({n for p in P.values() for n in p[5]} - {"-"}))
}
for r, p in P.items():
    for i, n in enumerate(p[5]):
        if n == "-":
            k = (
                "unconnected-("
                + r
                + "-"
                + p[6][i].replace("/", "{slash}")
                + "-Pad"
                + str(i + 1)
                + ")"
            )
            p[5][i] = k
            N[k] = len(N) + 1


def net(n):
    return (
        f'(net {N[n]} "{n if n.startswith("unconnected") else "/"+n}")'
        if n != "-"
        else ""
    )


B = (
    [
        """(kicad_pcb(version 20240108)(generator "sprig")(general(thickness 1.6))(paper "A4")(title_block(title "Sprig G0")(rev "D")(comment 1 "JLC04161H-7628 / 4L / 1.6 mm"))
(layers(0 "F.Cu" signal)(1 "In1.Cu" power)(2 "In2.Cu" power)(31 "B.Cu" signal)(35 "F.Paste" user)(36 "B.SilkS" user)(37 "F.SilkS" user)(38 "B.Mask" user)(39 "F.Mask" user)(44 "Edge.Cuts" user)(46 "B.CrtYd" user)(47 "F.CrtYd" user)(49 "F.Fab" user))
(setup(stackup(layer "F.SilkS"(type "Top Silk Screen"))(layer "F.Mask"(type "Top Solder Mask")(thickness 0.0069))(layer "F.Cu"(type "copper")(thickness 0.035))(layer "dielectric 1"(type "prepreg")(thickness 0.2104)(material "FR4 7628")(epsilon_r 4.4)(loss_tangent 0.02))
(layer "In1.Cu"(type "copper")(thickness 0.0152))
(layer "dielectric 2"(type "core")(thickness 1.065)(material "FR4")(epsilon_r 4.4)(loss_tangent 0.02))
(layer "In2.Cu"(type "copper")(thickness 0.0152))
(layer "dielectric 3"(type "prepreg")(thickness 0.2104)(material "FR4 7628")(epsilon_r 4.4)(loss_tangent 0.02))(layer "B.Cu"(type "copper")(thickness 0.035))(layer "B.Mask"(type "Bottom Solder Mask")(thickness 0.0069))(layer "B.SilkS"(type "Bottom Silk Screen"))(copper_finish "ENIG"))(pad_to_mask_clearance 0))
(gr_rect(start 86 80)(end 173 112)(stroke(width 0.05)(type default))(fill none)(layer "Edge.Cuts"))"""
    ]
    + [net(n) for n in N]
)


def font(z=0.85):
    return f"(effects(font(size {z} {z})(thickness 0.15)))"


def silk(t, x, y, z=0.85, angle=0):
    B.append(f'(gr_text "{t}"(at {100+x} {80+y} {angle})(layer "F.SilkS"){font(z)})')


silk("SPRIG  /  G0", 9, 3, 1.45)
silk("REV D   +   4L", 9, 5.5)
silk("RST   V   G   IO  CK", 26, 4.9)
silk("TX  RX   G    V", 27.8, 26.7)
silk("5V", 2.2, 28)
silk("K", 9.5, 18.3)
silk("SWD", 36, 2.5)
silk("3V3 OUT", 36, 29, 1)
silk("EPD  /  25", 68, 6)
silk("1", 71.8, 18.6)
silk("BIAS", 45, 30)
silk("UC8253", 46, 3, 1.2)
silk("0.30 mm", 68, 3)
for x, y in [(63.6, 23.5), (62, 31), (61.9, 20)]:
    silk("K", x, y)
silk("RESET", -7, 5.3)
silk("USER", -7, 13.3)
silk("UART", 29.8, 24.9)
silk("HV", 47, 6)
ob = []
for x, y in [(-10, 3.5), (-10, 28.5), (41, 4), (41, 27)]:
    B.append(
        f'(gr_circle(center {100+x} {80+y})(end {101.35+x} {80+y})(stroke(width 0.05)(type default))(fill none)(layer "Edge.Cuts"))'
    )
    ob.append(("hole", x, y, 3.45, 3.45, True))
for x, y in [(-1, 3), (-2, 29), (49, 8)]:
    for layer, radius in [("F.Cu", 0.5), ("F.Mask", 1)]:
        B.append(
            f'(gr_circle(center {100+x} {80+y})(end {100+x+radius-.025} {80+y})(stroke(width 0.05)(type default))(fill solid)(layer "{layer}"))'
        )
    ob.append(("fid", x, y, 2, 2, True))
for r, (v, m, (x, y), s, f, ns, _, _, (lx, ly)) in P.items():
    ps = pads(f)
    if f == "KMR2":
        ns = [ns[0]] * 2 + [ns[1]] * 2
    dims = {
        "FH26": (-2.6, -5.2, 2.6, 5.2),
        "SC70": (-1.6, -1.25, 1.6, 1.25),
        "SRN4018": (-2.55, -2.4, 2.55, 2.4),
        "C1206": (-2.35, -1.2, 2.35, 1.2),
        "R1206": (-2.35, -1.2, 2.35, 1.2),
        "SOD123": (-2.35, -1.1, 2.35, 1.1),
        "USB4125": (-5.37, -4.35, 5.37, 3.9),
        "TSSOP20": (-4.25, -3.65, 4.25, 3.65),
        "SOT23_5": (-2, -1.8, 2, 1.8),
    }
    dims.update(
        Probe=(-0.7, -0.7, 0.7, 0.7),
        KMR2=(-2.8, -1.7, 2.8, 1.7),
        ESD323=(-1.7, -0.9, 1.7, 0.9),
        F1206=(-2.35, -1.2, 2.35, 1.2),
    )
    a, b, c, d = dims.get(
        f,
        (
            (-1.55, -1.55, ps[-1][1] + 1.55, ps[-1][2] + 1.55)
            if f.startswith("Header")
            else (
                (-0.95, -1.75, 0.95, 1.75)
                if f.endswith("V")
                else (-1.75, -0.95, 1.75, 0.95)
            )
        ),
    )

    def foot(board):
        rot = 180 if board and r == "D4" else 0
        loc = f'(at {100+x} {80+y} {rot})(path "/{uid(r)}")' if board else ""
        t = f'(footprint "{("Sprig:" if board else "")+f}"(version 20240108)(generator "sprig")(layer "F.Cu"){loc}(property "Reference" "{r if board else "REF**"}"(at {lx} {-ly if rot else ly})(layer "F.SilkS"){font()})(property "Value" "{v if board else f}"(at 0 0)(layer "F.Fab") hide {font()})(attr {"through_hole" if f.startswith("Header") else "smd"})'
        t += f'(fp_rect(start {a} {b})(end {c} {d})(stroke(width 0.05)(type default))(fill none)(layer "F.CrtYd"))'
        if f in ["TSSOP20", "SOT23_5"]:
            t += f'(fp_circle(center {a-.1} {b+.35})(end {a+.08} {b+.35})(stroke(width 0.15)(type default))(fill solid)(layer "F.SilkS"))'
        for i, (k, u, w, h, g, dr) in enumerate(ps):
            n = ns[min(i, len(ns) - 1)]
            if board:
                ob.append((n, x + (-u if rot else u), y + w, h, g, bool(dr)))
            ty = (
                (
                    "thru_hole "
                    + ("oval" if dr != 1 else ("rect" if i == 0 else "circle"))
                )
                if dr
                else "smd rect"
            )
            ls = (
                f'(drill {dr})(layers "*.Cu" "*.Mask")'
                if dr
                else '(layers "F.Cu" "F.Paste" "F.Mask")'
            )
            if f == "Probe":
                ty = "smd circle"
                ls = '(layers "F.Cu" "F.Mask")'
            t += f'\n(pad "{k}" {ty}(at {u} {w} {rot})(size {h} {g}){ls}{net(n) if board else ""})'
        if f == "Probe":
            return (
                t.replace(
                    "(attr smd)", "(attr smd exclude_from_pos_files exclude_from_bom)"
                )
                + ")"
            )
        prefix = {
            "KMR2": "SW_Push_1P1T_NO_CK_KMR2",
            "ESD323": "D_SOD-323",
            "F1206": "Fuse_1206",
            "FH26": "Hirose",
            "USB4125": "USB_C",
            "SRN4018": "L_Bourns",
            "SC70": "SOT-323",
            "SOT23_5": "SOT-23-5",
            "TSSOP20": "TSSOP",
            "SOD123": "D_SOD-123",
            "Header5": "PinHeader_1x05",
            "Header4": "PinHeader_1x04",
        }.get(f, f.rstrip("V").replace("0805", "_0805").replace("1206", "_1206"))
        (model,) = list((H / "models").glob(prefix + "*.step"))
        angle = (
            180
            if f == "FH26"
            else (-90 if f.endswith("V") or f in ("Header4", "Header5") else 0)
        )
        t += f'(model "${{KIPRJMOD}}/models/{model.name}"(offset(xyz 0 0 0))(scale(xyz 1 1 1))(rotate(xyz 0 0 {angle})))'
        return t + ")"

    (L / (f + ".kicad_mod")).write_text(foot(False))
    B.append(foot(True))


def save():
    (H / "Sprig.kicad_pcb").write_text("\n".join(B) + ")")


save()

import numpy as np, heapq, math

S = 10


def pt(x, y):
    return round(x * S), round(y * S)


def via(n, x, y):
    B.append(
        f'(via(at {x+100} {y+80})(size 0.6)(drill 0.3)(layers "F.Cu" "B.Cu")(net {N[n]}))'
    )
    ob.append((n, x, y, 0.6, 0.6, True))


def seg(n, a, b, w, z=0):
    if a == b:
        return
    x, y = a
    u, v = b
    B.append(
        f'(segment(start {100+x} {80+y})(end {100+u} {80+v})(width {w})(layer "{"B" if z else "F"}.Cu")(net {N[n]}))'
    )
    for i in range(1 + round(math.dist(a, b) * 9)):
        t = i / max(1, round(math.dist(a, b) * 9))
        ob.append((n, x + t * (u - x), y + t * (v - y), w, w, 2 if z else 3))


points = {n: [pt(x, y) for k, x, y, *_ in ob if k == n] for n in N}
for n, x, y, w, h, dr in ob.copy():
    if n == "GND" and not dr:
        if x in (2.05, 3.45, 14.55, -9.05, -4.95, -8, 49):
            u, v = x, y + 1.3
        elif x == 65 and y == 20:
            u, v = 65, 18.85
        elif x in (72, 71.6, 63.35):
            u, v = x - 1.25 if x == 63.35 else x, y - 1.65
        elif x > 40:
            if x > 67.5:
                u, v = (71.6 if x > 69 else 66.0), y if x > 69 else 16.9
            elif y in (5, 11):
                u, v = x + 1.3, y
            elif x == 59.35:
                u, v = x - 1.25, y
            else:
                u, v = x + 1.35, y
        else:
            u, v = {
                17.3: (16.1, 16.4),
                5: (4, 14),
                7.85: (6.7, 13),
                13: (14.2, 14),
                17.5: (16.3, 11),
                20: (18.8, y),
                22.8: (24.3, y - 0.1),
                11: (11, 17.2),
                7.9: (7, 20.6),
                10.1: (11, 20.6),
                16: (15, 26),
                19: (19, 27.65),
                18.85: (17.7, 25),
                24: (25.2, 25),
                6.25: (6.25, 26.8),
                11.75: (11.75, 26.8),
            }[x]
        seg(n, (x, y), (u, v), 0.20 if x == 67.525 else 0.38)
        via(n, u, v)


# Stagger vias between rows for the rear contacts.
escapes = set()
for i, n in enumerate(P["J3"][5][:25], 1):
    if n.startswith("unconnected") or n == "GND":
        continue
    y = round(15 + (13 - i) * 0.3, 2)
    x = 70.4 if i % 2 else 67.525
    dest = (
        (69.3 if i % 4 == 1 else 68.6)
        if i % 2
        else (54.0 if 10 <= i <= 14 else 61.8 if i == 16 else 66.3)
    )
    if i != 16:
        seg(n, (x, y), (dest, y), 0.2)
    points[n].remove(pt(x, y))
    points[n].append(pt(dest, y))
    if i % 2 and i != 15:
        via(n, dest, y)
        if 9 <= i <= 13 or i == 19:
            ex = 53.0 if i <= 13 else 62.5
            seg(n, (dest, y), (ex, y), 0.2, 1)
            points[n][-1] = pt(ex, y)
        escapes.add(points[n][-1])
# Tie the two FPC supply contacts to the local ceramic and bring the
# switched rail across the bus once. Keep the boost feed short.
for a, b in [
    ((68.6, 14.4), (68.3, 14.1)),
    ((68.3, 14.1), (61.8, 14.1)),
    ((61.8, 14.1), (58.3, 14.1)),
    ((58.3, 14.1), (57, 12.8)),
]:
    seg("EPD", a, b, 0.20)
points["EPD"].remove(pt(68.6, 14.4))
points["EPD"].remove(pt(61.8, 14.1))
# Contacts 15 and 16 join on the front copper under the connector.
points["EPD"].remove(pt(57, 12.8))
seg("EPD", (57, 12.8), (44, 12.8), 0.4)
via("EPD", 44, 12.8)
seg("EPD", (44, 12.8), (44, 18.2), 0.4, 1)
via("EPD", 44, 18.2)
seg("EPD", (44, 18.2), (42.55, 19.65), 0.38)
seg("EPD", (42.55, 19.65), (42.55, 20), 0.38)


def path(net, width, *coords, layer=0):
    for a, b in zip(coords, coords[1:]):
        seg(net, a, b, width, layer)


# The two through-hole VDD pins already contact L3. Use local drops at
# the LDO and each processor bypass, with C5 directly on the MCU feed.
path("VDD", 0.5, (10.15, 12.05), (11.65, 12.05), (13, 12.05))
via("VDD", 11.65, 12.05)
path("VDD", 0.45, (17.5, 9), (16.15, 9))
via("VDD", 16.15, 9)
path(
    "VDD",
    0.42,
    (18.7, 11.65),
    (20, 11.65),
    (20.6, 11.65),
    (20.975, 12.025),
    (22.8, 12.025),
)
via("VDD", 18.7, 11.65)

# Parallel SPI and control fanout with the rear J3 contacts on B.Cu.
for n, y in [
    ("RST", 12.025),
    ("CS", 12.675),
    ("MOSI", 13.975),
    ("DC", 14.625),
    ("CLK", 15.275),
    ("BUSY", 15.925),
]:
    path(n, 0.22, (29.2, y), (31, y))
    points[n][0] = pt(31, y)
path("VDD", 0.35, (13, 7.6), (14.4, 9), (17.5, 9))
# Ground stitching along board edges and near the converter return.
for x, y in [
    (2, 2),
    (10, 2),
    (17, 2),
    (35, 2),
    (43, 2),
    (50, 2),
    (59, 2),
    (70, 2),
    (1, 11),
    (-2, 19),
    (2, 30),
    (15, 31),
    (33, 30),
    (41, 30),
    (47, 30),
    (50, 31),
    (67, 31),
    (34, 11),
    (40, 11),
    (40, 18.5),
    (46, 18),
    (50, 22),
    (54, 27.5),
    (62, 22),
]:
    via("GND", x, y)
# Local switching loop, sense pair and rectifier. The cathode of D4
# faces C10, shortening the unrectified trace from L1 to its anode.
path("SW", 0.50, (54.525, 20), (57.35, 20), (57.35, 23.9), (58.45, 25), (59.65, 25))
path("SW", 0.50, (57.95, 25), (58.45, 25))
path("PREVGH", 0.40, (60.65, 20), (63, 20))
points["PREVGH"].remove(pt(60.65, 20))
path("RESE", 0.42, (56.05, 25.65), (55.55, 26.15), (55.55, 29))
points["RESE"].remove(pt(56.05, 25.65))
path("RESE", 0.22, (55.55, 29), (55.55, 30.5))
via("RESE", 55.55, 30.5)
path("RESE", 0.22, (55.55, 30.5), (68.05, 18), (68.6, 18), layer=1)
points["RESE"] = [pt(55.55, 29), pt(52.3, 28)]
path("PREVGL", 0.24, (59, 3), (60.35, 3))
via("PREVGL", 60.35, 3)
path("PREVGL", 0.22, (60.35, 3), (60.35, 3.75), (68.6, 12), layer=1)
points["PREVGL"].remove(pt(59, 3))
# Both CC resistors are immediately above the receptacle.
for rail, contact, end in [("CC1", 8.5, 7.9), ("CC2", 9.5, 10.1)]:
    path(rail, 0.22, (contact, 25.52), (contact, 24.1), (end, 23.5), (end, 22.6))
for rail in ("CC1", "CC2"):
    points[rail].pop(0)
points["NRST"].remove(pt(21, 2.5))
stamps = {}


def route(n, start, goals, w):
    grid = np.zeros((3, 871, 321), bool)
    grid[:, :8] = grid[:, -8:] = grid[:, :, :8] = grid[:, :, -8:] = True
    grid[2, :10] = grid[2, -10:] = grid[2, :, :10] = grid[2, :, -10:] = True
    for k, x, y, h, g, kind in ob:
        h0, g0 = h, g
        for z in ([0, 1, 2] if kind == 1 else [int(kind == 2), 2]):
            h, g = h0, g0
            if n == k and (z != 2 or kind in [2, 3]):
                continue
            r = (0.35 if z == 2 else w / 2) + (
                (0.19999 if kind == 1 and h == 0.6 else 0.23) if k != n else 0.15
            )
            i, j = pt(x, y)
            key = (round(x * S - i, 4), round(y * S - j, 4), h, g, r, kind)
            if key not in stamps:
                X, Y = key[:2]
                a, b = math.ceil((h / 2 + r) * S + 1), math.ceil((g / 2 + r) * S + 1)
                if kind in (2, 3):
                    r += h / 2
                    h = g = 0
                dx = np.maximum(0, abs(np.arange(-a, a + 1) - X) / S - h / 2)
                dy = np.maximum(0, abs(np.arange(-b, b + 1) - Y) / S - g / 2)
                stamps[key] = a, b, dx[:, None] ** 2 + dy**2 < r * r
            a, b, mask = stamps[key]
            i += 140
            l, r = max(0, i - a), min(871, i + a + 1)
            t, bm = max(0, j - b), min(321, j + b + 1)
            grid[z, l:r, t:bm] |= mask[l - i + a : r - i + a, t - j + b : bm - j + b]
    sx, sy = start
    tx, ty = min(goals, key=lambda a: math.dist(a, start))
    zz = int(start in escapes)
    queue = [(0, 0, sx, sy, zz, 0, 0)]
    dist = {(sx, sy, zz): 0}
    prev = {}
    while queue:
        _, cost, x, y, z, dx, dy = heapq.heappop(queue)
        cur = x, y, z
        if cost != dist[cur]:
            continue
        if (x, y) in goals and (not z or (x, y) in escapes):
            break
        for a, b in [
            (1, 0),
            (0, 1),
            (-1, 0),
            (0, -1),
            (1, 1),
            (1, -1),
            (-1, 1),
            (-1, -1),
            (0, 0),
        ]:
            jump = a == b == 0
            i, j, q = x + a, y + b, z ^ int(jump)
            if grid[2 if jump else q, i + 140, j]:
                continue
            nc = cost + (
                720
                if jump
                else (14 if a * b else 10) + (40 if (a, b) != (dx, dy) else 0) + q * 3
            )
            if nc < dist.get((i, j, q), 999999):
                dist[i, j, q] = nc
                prev[i, j, q] = cur
                X, Y = abs(tx - i), abs(ty - j)
                heapq.heappush(
                    queue,
                    (nc + 12 * max(X, Y) + 4 * min(X, Y) + q * 380, nc, i, j, q, a, b),
                )
    else:
        print(grid[0, tx, ty], grid[zz, sx, sy], len(dist), flush=True)
        raise Exception((n, start, tx, ty))
    path = [cur]
    while cur in prev:
        cur = prev[cur]
        path.append(cur)

    def delta(a, b):
        return tuple(i - j for i, j in zip(a, b))

    last = path[0]
    for i, t in enumerate(path[1:], 1):
        if i + 1 < len(path) and delta(t, path[i - 1]) == delta(path[i + 1], t):
            continue
        x, y, z = last
        u, v, q = t
        if q != z:
            via(n, x / S, y / S)
        else:
            seg(n, (x / S, y / S), (u / S, v / S), w, z)
        last = t
    return {(x, y) for x, y, z in path if not z}


seg("LED", (22.8, 14), (24.6, 14), 0.22)
via("LED", 24.6, 14)
seg("LED", (24.6, 14), (19.2, 19.4), 0.22, 1)
seg("LED", (19.2, 19.4), (19.2, 19.8), 0.22, 1)
via("LED", 19.2, 19.8)
seg("LED", (19.2, 19.8), (18, 19.8), 0.22)
seg("NRST", (22.8, 13.325), (25.6, 13.325), 0.22)
seg("NRST", (25.6, 13.325), (26, 12.925), 0.22)
via("NRST", 26, 12.925)
seg("NRST", (26, 12.925), (21, 7.925), 0.22, 1)
seg("NRST", (21, 7.925), (21, 2.5), 0.22, 1)
for (
    n
) in "CC1 CC2 USB5 VBUS VIN_M VIN_E GDR FLY VGH VGL VCOM VSL VPP VSH CORE PREVGH PREVGL RESE EPD CLK DC BUSY MOSI CS RST SWDIO SWCLK ANODE NRST ENABLE PA3 PA2 USER".split():
    todo = points[n].copy()
    if n in ("CLK", "MOSI", "BUSY", "DC", "CS", "RST"):
        todo = [todo[0], todo[-1]] + todo[1:-1]
    todo.sort(key=lambda a: a in escapes)
    tree = {todo.pop(0)}
    while todo:
        p = (
            todo[0]
            if n in ("CLK", "MOSI", "BUSY", "DC", "CS", "RST")
            else min(todo, key=lambda a: min(math.dist(a, b) for b in tree))
        )
        todo.remove(p)
        width = dict(
            USB5=0.45,
            VIN_M=0.45,
            VIN_E=0.45,
            VBUS=0.5,
            EPD=0.46,
            SW=0.5,
            FLY=0.42,
            RESE=0.22,
        ).get(n, 0.22)
        if n not in ("SW", "FLY") and (p[0] > 510 or max(t[0] for t in tree) > 510):
            width = 0.20
        tree.update(route(n, p, tree, width))
    print(n, flush=True)
    save()
for layer, rail in [
    ("F.Cu", "GND"),
    ("In1.Cu", "GND"),
    ("In2.Cu", "VDD"),
    ("B.Cu", "GND"),
]:
    B.append(
        f'(zone (net {N[rail]})(net_name "/{rail}")(layer "{layer}")(hatch edge 0.5)(connect_pads yes(clearance 0.25))(min_thickness 0.20)(fill yes(thermal_gap 0.3)(thermal_bridge_width 0.4))(polygon(pts(xy 86 80)(xy 173 80)(xy 173 112)(xy 86 112))))'
    )
save()
