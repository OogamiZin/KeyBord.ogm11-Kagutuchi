#!/usr/bin/env python3
"""ogm11-Kagutuchi の部品配置（placement.json）を作る。座標は mm、基板左上(奥・左)が原点、y は手前向き。
theta は部品テンプレートからの時計回り回転（度）。layer 2=裏面、1=表面。"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from parse_sch import parse

PX, PY = 17.0, 16.5
X0, Y0 = 1.0, 1.0           # キー領域の左上（奥側の帯なし）
W, H = 206.0, 68.0
ROWS = {0: [('ENC1', 0.38)] + [(f'SW{3+i}', 1.25 + i) for i in range(10)] + [('ENC2', 11.49)],
        1: [(f'SW{13+i}', 0.5 + i) for i in range(12)],
        2: [('SW25', 0.75)] + [(f'SW{26+i}', 2.0 + i) for i in range(8)] + [('SW34', 10.5), ('SW35', 11.5)],
        3: [('SW36', 0.5), ('SW37', 1.75), ('SW38', 2.75), ('SW39', 4.0), ('SW40', 5.25), ('SW41', 6.75),
            ('SW42', 8.0), ('SW43', 9.5), ('SW44', 10.5), ('SW45', 11.5)]}
key = {}
for r, lst in ROWS.items():
    for ref, xu in lst:
        key[ref] = (round(X0 + xu * PX, 3), round(Y0 + (r + 0.5) * PY, 3))

sch = parse(os.path.join(HERE, '..', 'ogm11-Kagutuchi-schematic.json'))
nets = {L['ref']: L['nets'] for L in sch}
lcsc = {L['ref']: L['kv'].get('Supplier Part') for L in sch}
attrs = {L['ref']: L['head'][3] for L in sch}
# スイッチ → ダイオード（MX ネット経由）
mx2d = {L['nets']['2']: L['ref'] for L in sch if lcsc[L['ref']] == 'C81598'}

P = {}
def put(ref, x, y, src, theta=0, layer='2'):
    P[ref] = dict(x=round(x, 3), y=round(y, 3), src=src, theta=theta, layer=layer,
                  lcsc=lcsc[ref], attrs=attrs[ref], nets=nets[ref])

for ref, (kx, ky) in key.items():
    if ref.startswith('ENC'):
        put(ref, kx, ky, 'jupiter:ENC1', 0, '1')
        d = mx2d[nets[ref]['E']]
        put(d, kx, ky + 10.75, 'jupiter:D3', 90)            # 横向き
    else:
        put(ref, kx - 2.5, ky + 4.8, 'jupiter:SW3', 0)       # ソケット（Jupiter と同じ相対位置）
        d = mx2d[nets[ref]['2']]
        if ref == 'SW4':   # USB-C の場所を空けるため右側へ
            put(d, kx + 5.25, ky - 3.5, 'jupiter:D3', 180)
        else:
            put(d, kx - 7.5, ky - 3.5, 'jupiter:D3', 180)        # 縦向き・アノードが下（ソケット側）

# ---- 最上段キーの奥側の空き（y 0.3〜6.5、ダイオードの列を避ける）
put('USBC1', 30.75, 5.07, 'jupiter:USBC1', 0)          # SW3 と SW4 の軸穴の間
put('R1', 51.2, 2.6, 'jupiter:R1'); put('R2', 52.8, 2.6, 'jupiter:R1')
put('D1', 56.2, 2.6, 'jupiter:D1')
put('C1', 60.0, 1.4, 'jupiter:C2')
put('U1', 60.2, 4.4, 'jupiter:U4')
put('C2', 63.2, 1.4, 'jupiter:C2'); put('C3', 63.2, 3.6, 'jupiter:C2')
put('U2', 68.5, 2.4, 'api:C3235557')
put('R3', 71.2, 2.6, 'jupiter:R1'); put('R4', 72.8, 2.6, 'jupiter:R1')
put('C5', 75.5, 1.4, 'jupiter:C2'); put('C6', 75.5, 3.6, 'jupiter:C2')
put('C4', 79.0, 1.4, 'jupiter:C2')
put('Q1', 79.2, 4.2, 'api:C15127')
put('SW_PWR1', 91.0, 2.6, 'api:C431540', 180)          # レバーを奥の縁へ
put('J2', 140.0, 1.1, 'api:C492403', 0)
put('J1', 163.75, 39.2, 'api:C295747', 90)             # SW33 と SW34 の間の空き
# ---- モジュール（SW40 と SW41 の間、アンテナは手前の切り欠きから外へ）
put('U3', 100.5, 57.75, 'api:C5119772', 180)
put('X1', 90.0, 54.5, 'api:C32346')
put('C10', 87.0, 52.0, 'jupiter:C2'); put('C11', 92.6, 52.0, 'jupiter:C2')
put('C7', 111.7, 51.8, 'jupiter:C2'); put('C8', 111.7, 53.8, 'jupiter:C2'); put('C9', 111.7, 55.8, 'jupiter:C2')
put('SW_RST1', 119.0, 53.5, 'api:C318884')

missing = set(nets) - set(P)
assert not missing, missing
holes = [(186.4, 9.25), (163.75, 47.5), (20.1, 55.5), (58.4, 55.5), (149.75, 55.5)]
out = dict(board=dict(w=W, h=H, notch=[95.2, 105.8, 63.9]), holes=holes, hole_d=2.2, parts=P,  # notch: アンテナ下の切り欠き
           keys={k: v for k, v in key.items() if not k.startswith('ENC')})
json.dump(out, open(os.path.join(HERE, 'placement.json'), 'w'), ensure_ascii=False, indent=1)
print(len(P), 'parts')
