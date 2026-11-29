#!/usr/bin/env python3
"""ogm11-Kagutuchi の回路図（EasyEDA Standard 形式）を生成する。

部品のシンボル・フットプリントの UUID と属性は JLCEDA/EasyEDA Official Library
（https://lceda.cn/ / https://easyeda.com）のものを参照している。
シンボル図形はこのスクリプトで箱形に描き、各ピンは短い配線とネットラベルで接続する。

使い方: python3 gen_schematic.py  → ../ogm11-Kagutuchi-schematic.json
"""
import json
import os
import uuid as uuidlib

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "ogm11-Kagutuchi-schematic.json")

# ---------------------------------------------------------------- 部品ライブラリ
# key: LCSC 番号
# attrs: EasyEDA の LIB 属性、puuid: フットプリント UUID、uuid: シンボル UUID
LIBS = json.load(open(os.path.join(HERE, "easyeda_libs.json"), encoding="utf-8"))

_gid = [0]


def gid():
    _gid[0] += 1
    return f"gge{_gid[0]}"


shapes = []


def text(x, y, s, kind="L", color="#000080", size="", anchor="start"):
    # T~mark~x~y~rotation~color~font~size~~~~type~text~visible~anchor~id~locked~pinpart
    return f"T~{kind}~{x}~{y}~0~{color}~Arial~{size}~~~~comment~{s}~1~{anchor}~{gid()}~0~pinpart"


def wire(x1, y1, x2, y2):
    shapes.append(f"W~{x1} {y1} {x2} {y2}~#008800~1~0~none~{gid()}~0")


def netlabel(x, y, name, side):
    anchor = "end" if side == "L" else "start"
    tx = x - 2 if side == "L" else x + 2
    shapes.append(f"N~{x}~{y}~0~#0000ff~{name}~{gid()}~{anchor}~{tx}~{y-2}~Times New Roman~7pt~0")


def pin(num, name, x, y, side, show_name=True):
    """side=L: 左側のピン（端点 x,y、本体へ向かって +10）。side=R: 右側。"""
    if side == "L":
        rot, path = 180, f"M {x} {y} h 10"
        nm = f"1~{x+13}~{y+4}~0~{name}~start~~~#0000FF" if show_name else f"0~{x+13}~{y+4}~0~{name}~start~~~#0000FF"
        no = f"1~{x+9}~{y-1}~0~{num}~end~~~#0000FF"
        dot = f"0~{x+7}~{y}"
        clk = f"0~M {x+10} {y+3} L {x+13} {y} L {x+10} {y-3}"
    else:
        rot, path = 0, f"M {x} {y} h -10"
        nm = f"1~{x-13}~{y+4}~0~{name}~end~~~#0000FF" if show_name else f"0~{x-13}~{y+4}~0~{name}~end~~~#0000FF"
        no = f"1~{x-9}~{y-1}~0~{num}~start~~~#0000FF"
        dot = f"0~{x-7}~{y}"
        clk = f"0~M {x-10} {y+3} L {x-13} {y} L {x-10} {y-3}"
    return (f"P~show~0~{num}~{x}~{y}~{rot}~{gid()}~0^^{x}~{y}^^{path}~#880000^^"
            f"{nm}^^{no}^^{dot}^^{clk}")


refs_used = {}


def part(lcsc, ref, x, y, left, right, name=None, value=None, width=None, show_pin_names=True):
    """箱形シンボルを置き、各ピンにネットラベルを付ける。

    left / right: [(ピン番号, ピン名, ネット名 or None), ...]（上から順）
    ネット名 None は未接続（ラベルなし）。
    """
    lib = LIBS[lcsc]
    assert ref not in refs_used, ref
    refs_used[ref] = lcsc
    n = max(len(left), len(right), 1)
    h = n * 10 + 10
    if width is None:
        longest = max([len(p[1]) for p in left + right] + [4])
        width = 40 + longest * 6 if show_pin_names else 30
    body_l, body_r = x, x + width
    sub = []
    sub.append(text(x, y - 13, name or lib["name"], kind="N"))
    sub.append(text(x, y - 4, ref, kind="P"))
    if value:
        sub.append(text(x + width + 4, y - 4, value, kind="L", color="#000000"))
    sub.append(f"R~{body_l}~{y}~2~2~{width}~{h}~#880000~1~0~none~{gid()}~0~")
    for i, (num, pname, net) in enumerate(left):
        py = y + 10 + i * 10
        px = body_l - 10
        sub.append(pin(num, pname, px, py, "L", show_pin_names))
        if net:
            wire(px, py, px - 10, py)
            netlabel(px - 10, py, net, "L")
    for i, (num, pname, net) in enumerate(right):
        py = y + 10 + i * 10
        px = body_r + 10
        sub.append(pin(num, pname, px, py, "R", show_pin_names))
        if net:
            wire(px, py, px + 10, py)
            netlabel(px + 10, py, net, "R")
    head = (f"LIB~{x}~{y}~{lib['attrs']}~~0~{gid()}~{lib['puuid']}~{lib['uuid']}~0~{lib.get('hash','')}"
            f"~yes~yes~{lib['datastrid']}~{lib['utime']}~{lib.get('last','')}")
    shapes.append("#@$".join([head] + sub))


def two(lcsc, ref, x, y, net1, net2, value=None, p1="1", p2="2"):
    """2 端子部品（抵抗・コンデンサ）。左=1、右=2。"""
    part(lcsc, ref, x, y, [(p1, p1, net1)], [(p2, p2, net2)], value=value, width=30, show_pin_names=False)


def comment(x, y, s):
    shapes.append(f"T~L~{x}~{y}~0~#888888~Arial~~~~~comment~{s}~1~start~{gid()}~0~pinpart")


# ---------------------------------------------------------------- 部品番号の割り当て
R = "C25803"     # 100kΩ 0603
R5K1 = "C23186"  # 5.1kΩ 0603
C100N = "C14663"  # 100nF 0603
C1U = "C15849"   # 1uF 0603
C10U = "C96446"  # 10uF 0603
C22P = "C1653"   # 22pF 0603

# ================================================================= 1. USB 入力
comment(40, 30, "USB-C IN / ESD")
part("C165948", "USBC1", 90, 50,
     [("A4B9", "VBUS", "VBUS"), ("B4A9", "VBUS", "VBUS"), ("A5", "CC1", "CC1"), ("B5", "CC2", "CC2"),
      ("A6", "DP1", "USB_DP"), ("B6", "DP2", "USB_DP"), ("A7", "DN1", "USB_DM"), ("B7", "DN2", "USB_DM")],
     [("A1B12", "GND", "GND"), ("B1A12", "GND", "GND"), ("A8", "SBU1", None), ("B8", "SBU2", None),
      ("1", "EH", "GND"), ("2", "EH", "GND"), ("3", "EH", "GND"), ("4", "EH", "GND")],
     name="TYPE-C-31-M-12")
two(R5K1, "R1", 60, 160, "CC1", "GND", "5.1k")
two(R5K1, "R2", 60, 220, "CC2", "GND", "5.1k")
part("C7519", "D1", 250, 50,
     [("1", "IO1", "USB_DP"), ("3", "IO2", "USB_DM"), ("5", "VBUS", "VBUS")],
     [("6", "IO1", "USB_DP"), ("4", "IO2", "USB_DM"), ("2", "GND", "GND")],
     name="USBLC6-2SC6")
two(C1U, "C1", 250, 120, "VBUS", "GND", "1uF")

# ================================================================= 2. LDO（USB 接続時のみ）
comment(40, 270, "LDO 3.3V (USB only)")
part("C5446", "U1", 90, 290,
     [("2", "VIN", "VBUS")], [("3", "VOUT", "V3V3_USB"), ("1", "GND", "GND")],
     name="XC6206P332MR-G")
two(C1U, "C2", 60, 350, "VBUS", "GND", "1uF")
two(C1U, "C3", 230, 350, "V3V3_USB", "GND", "1uF")

# ================================================================= 3. 電池入力
comment(40, 410, "Battery AA x2 (2.0-3.2V)")
part("C295747", "J1", 90, 430,
     [("1", "BAT+", "BAT_IN"), ("2", "BAT-", "GND")], [("3", "MNT", None), ("4", "MNT", None)],
     name="S2B-PH-SM4-TB")
# 逆接続保護: D=電池側、S=負荷側、G=GND
part("C15127", "Q1", 90, 500,
     [("3", "D", "BAT_IN"), ("1", "G", "GND")], [("2", "S", "BAT_PROT")],
     name="AO3401A")
# 電源スイッチ: 2=コモン、1=ON 側
part("C431540", "SW_PWR1", 90, 570,
     [("2", "COM", "BAT_PROT")], [("1", "ON", "VBAT"), ("3", "OFF", None), ("4", "MNT", None)],
     name="MSK12C02")
two(C1U, "C4", 300, 570, "VBAT", "GND", "1uF")

# ================================================================= 4. 電源切替（USB 優先）
comment(40, 660, "Power mux: VIN1(USB 3.3V) priority / VIN2(battery)")
part("C3235557", "U2", 90, 680,
     [("3", "VIN1", "V3V3_USB"), ("5", "MODE", "V3V3_USB"), ("4", "PR1", "PR1"), ("6", "VIN2", "VBAT")],
     [("2", "VOUT", "VDD"), ("7", "VOUT", "VDD"), ("8", "ST", None), ("1", "GND", "GND")],
     name="TPS2116DRLR")
two(R, "R3", 60, 790, "V3V3_USB", "PR1", "100k")
two(R, "R4", 60, 850, "PR1", "GND", "100k")
two(C10U, "C5", 250, 790, "VDD", "GND", "10uF")
two(C100N, "C6", 250, 850, "VDD", "GND", "100nF")

# ================================================================= 5. MCU モジュール
comment(420, 30, "MCU: Raytac MDBT50Q-P1MV2 (nRF52840, normal voltage mode)")
ROW = ["ROW0", "ROW1", "ROW2", "ROW3"]
COL = [f"COL{i}" for i in range(12)]
# GPIO 割り当て（モジュールのパッド番号, ピン名, ネット）
# 配線の引き出しやすさを優先し、マトリクスは外側の列のパッドに割り当てる
#   行 = 奥側の辺、列 0–5 = 左辺、列 6–11 = 右辺
mcu_left = [
    ("28", "VDD", "VDD"), ("30", "VDDH", "VDD"), ("31", "DCCH", None), ("32", "VBUS", "VBUS"),
    ("34", "D-", "USB_DM"), ("35", "D+", "USB_DP"),
    ("17", "P0.00/XL1", "XL1"), ("18", "P0.01/XL2", "XL2"),
    ("40", "P0.18/nRESET", "NRESET"), ("51", "SWDIO", "SWDIO"), ("53", "SWDCLK", "SWDCLK"),
    ("52", "P0.09/NFC1", None), ("54", "P0.10/NFC2", None),
    ("1", "GND", "GND"), ("2", "GND", "GND"), ("15", "GND", "GND"), ("33", "GND", "GND"), ("55", "GND", "GND"),
    ("11", "P0.02/AIN0", None), ("9", "P0.03/AIN1", None), ("13", "P0.28/AIN4", None), ("5", "P1.12", None),
    ("7", "P1.14", None), ("19", "P0.26", None), ("21", "P0.05/AIN3", None), ("23", "P0.07", None),
    ("25", "P1.08", None), ("27", "P0.11", None), ("29", "P0.12", None),
]
mcu_right = [
    ("16", "P0.27", "ROW0"), ("20", "P0.04/AIN2", "ROW1"), ("22", "P0.06", "ROW2"), ("24", "P0.08", "ROW3"),
    ("3", "P1.10", "COL0"), ("4", "P1.11", "COL1"), ("6", "P1.13", "COL2"), ("8", "P1.15", "COL3"),
    ("10", "P0.29/AIN5", "COL4"), ("12", "P0.31/AIN7", "COL5"),
    ("37", "P0.13", "COL6"), ("39", "P0.15", "COL7"), ("41", "P0.17", "COL8"), ("44", "P0.20", "COL9"),
    ("46", "P0.22", "COL10"), ("48", "P0.24", "COL11"),
    ("14", "P0.30/AIN6", "ENC1_A"), ("26", "P1.09", "ENC1_B"), ("43", "P0.21", "ENC2_A"), ("45", "P0.23", "ENC2_B"),
    ("36", "P0.14", None), ("38", "P0.16", None), ("42", "P0.19", None), ("47", "P1.00", None),
    ("49", "P0.25", None), ("50", "P1.02", None), ("60", "P1.03", None), ("56", "P1.04", None),
    ("59", "P1.05", None), ("57", "P1.06", None), ("58", "P1.07", None), ("61", "P1.01", None),
]
part("C5119772", "U3", 520, 60, mcu_left, mcu_right, name="MDBT50Q-P1MV2", width=150)
two(C10U, "C7", 420, 420, "VDD", "GND", "10uF")
two(C100N, "C8", 420, 480, "VDD", "GND", "100nF")
two(C1U, "C9", 420, 540, "VBUS", "GND", "1uF")

# 32.768 kHz 水晶
comment(420, 590, "32.768kHz crystal (CL 12.5pF)")
part("C32346", "X1", 460, 610, [("1", "1", "XL1")], [("2", "2", "XL2")], name="Q13FC13500004",
     width=30, show_pin_names=False)
two(C22P, "C10", 440, 670, "XL1", "GND", "22pF")
two(C22P, "C11", 600, 670, "XL2", "GND", "22pF")

# リセット（対角ピンのみ使用）
comment(420, 730, "Reset (double-tap = UF2 bootloader)")
part("C318884", "SW_RST1", 460, 750, [("1", "A", "NRESET"), ("3", "C", None)],
     [("4", "D", "GND"), ("2", "B", None)], name="TS-1187A-B-A-B")

# SWD 書き込み端子
comment(640, 730, "SWD (2.54mm, not assembled)")
part("C492403", "J2", 680, 750, [("1", "VDD", "VDD"), ("2", "SWDIO", "SWDIO"), ("3", "SWDCLK", "SWDCLK"),
                                 ("4", "GND", "GND")], [], name="PZ254V-11-04P")

# ================================================================= 6. キーマトリクス（Jupiter と同じ 4×12、COL2ROW）
comment(900, 30, "Key matrix 4x12 (COL2ROW) / hot-swap sockets & encoders are hand-soldered")
# Jupiter と同じ配置（None は空き）
GRID = [
    ["ENC1", 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, "ENC2"],
    [13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24],
    [25, 26, 27, 28, 29, 30, 31, 32, 33, None, 34, 35],
    [36, 37, 38, 39, 40, None, 41, 42, None, 43, 44, 45],
]
d_no = 2
X0, Y0, DX, DY = 900, 60, 150, 100
for r, rowdef in enumerate(GRID):
    for c, k in enumerate(rowdef):
        if k is None:
            continue
        x, y = X0 + c * DX, Y0 + r * DY
        mx = f"MX_R{r}C{c}"
        if isinstance(k, str):  # エンコーダーのプッシュスイッチ
            continue
        part("C5333465", f"SW{k}", x, y, [("1", "1", COL[c])], [("2", "2", mx)], name="CPG135001S30",
             width=30, show_pin_names=False)
        part("C81598", f"D{d_no}", x, y + 45, [("2", "A", mx)], [("1", "K", ROW[r])], name="1N4148W",
             width=30, show_pin_names=False)
        d_no += 1

# エンコーダー（A/B/C=回転、D/E=プッシュスイッチ。プッシュはマトリクス R0C0 / R0C11）
comment(420, 830, "Rotary encoders (hand-soldered)")
for i, (ref, col) in enumerate([("ENC1", 0), ("ENC2", 11)]):
    x, y = 460 + i * 200, 850
    mx = f"MX_R0C{col}"
    part("C255515", ref, x, y,
         [("A", "A", f"{ref}_A"), ("C", "C", "GND"), ("B", "B", f"{ref}_B")],
         [("D", "D", COL[col]), ("E", "E", mx), ("6", "MNT", None), ("7", "MNT", None)],
         name="EC11E18244A5", width=40)
    part("C81598", f"D{d_no}", x, y + 70, [("2", "A", mx)], [("1", "K", "ROW0")], name="1N4148W",
         width=30, show_pin_names=False)
    d_no += 1

# ---------------------------------------------------------------- 出力
doc = {
    "head": {"docType": "1", "editorVersion": "6.5.61", "newgId": True, "c_para": {"Prefix Start": "1"},
             "c_spiceCmd": "null", "hasIdFlag": True, "uuid": uuidlib.uuid4().hex, "x": "0", "y": "0",
             "portOfADImportHack": "", "importFlag": 0, "transformList": ""},
    "canvas": "CA~2800~1100~#FFFFFF~yes~#CCCCCC~5~1000~1000~line~5~pixel~5~0~0",
    "shape": shapes,
    "BBox": {"x": 0, "y": 0, "width": 2800, "height": 1200},
    "colors": {},
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(doc, f, ensure_ascii=False)
print(f"wrote {OUT}: {len(refs_used)} parts, {len(shapes)} shapes")
