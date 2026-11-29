# 回路図・基板

| ファイル | 内容 |
|---|---|
| `ogm11-Kagutuchi-schematic.json` | 回路図（EasyEDA Standard ソース） |
| `scripts/gen_schematic.py` | 回路図の生成スクリプト（`python3 gen_schematic.py` で上の JSON を作り直す） |
| `scripts/easyeda_libs.json` | 部品ごとの EasyEDA ライブラリ情報（シンボル／フットプリント UUID、LCSC 番号） |
| `../images/schematic-preview.png` | 回路図のプレビュー（生成スクリプトの出力を描画したもの） |

![回路図プレビュー](../images/schematic-preview.png)

## EasyEDA で開く

1. EasyEDA Standard で「ファイル > 開く > EasyEDA ソース」から `ogm11-Kagutuchi-schematic.json` を開く。
2. 「デザイン > 回路図を PCB に変換」で基板に送る。

シンボルは生成スクリプトで箱形に描いています（ピン番号はライブラリと同じ）。フットプリントはライブラリの UUID で紐づけているので、PCB に変換したら各部品のフットプリントが正しく出ているか確認してください。

## 電源

| ネット | 内容 |
|---|---|
| `VBUS` | USB-C の 5 V。ESD（D1）→ LDO（U1）・モジュールの VBUS（USB 検出） |
| `V3V3_USB` | LDO の出力。電源切替 IC（U2）の VIN1（優先）・MODE・PR1 分圧の上側 |
| `BAT_IN` → `BAT_PROT` → `VBAT` | 電池（J1）→ 逆接続保護 Q1（D=電池、S=負荷、G=GND）→ 電源スイッチ SW_PWR1 → U2 の VIN2 |
| `PR1` | 100 kΩ / 100 kΩ で V3V3_USB を分圧（約 1.65 V）。USB が抜けると VIN2（電池）に切り替わる |
| `VDD` | U2 の出力。モジュールの VDD と VDDH（通常電圧モード）。DCCH は未接続 |

TPS2116 の ST 出力は使いません。USB 接続はモジュール内蔵の VBUS 検出で判別します。

## MDBT50Q-P1MV2 のピン割り当て

自動配線で引き出しやすいよう、マトリクスはモジュール外周のパッドに割り当てています（行＝奥側の辺、列 0–5＝左辺、列 6–11＝右辺）。

| 機能 | GPIO（パッド番号） |
|---|---|
| ROW0–ROW3 | P0.27（16）, P0.04（20）, P0.06（22）, P0.08（24） |
| COL0–COL5 | P1.10（3）, P1.11（4）, P1.13（6）, P1.15（8）, P0.29（10）, P0.31（12） |
| COL6–COL11 | P0.13（37）, P0.15（39）, P0.17（41）, P0.20（44）, P0.22（46）, P0.24（48） |
| エンコーダー1 A / B | P0.30（14）/ P1.09（26）、プッシュ = マトリクス R0C0 |
| エンコーダー2 A / B | P0.21（43）/ P0.23（45）、プッシュ = マトリクス R0C11 |
| 32.768 kHz 水晶 | P0.00（17）/ P0.01（18）、負荷容量 22 pF ×2 |
| リセット | P0.18（40）→ SW_RST1（対角の 1–4 番ピンのみ使用） |
| SWD | SWDIO（51）、SWDCLK（53）→ J2（2.54 mm 4 ピン：VDD・SWDIO・SWDCLK・GND） |
| USB | D-（34）、D+（35）、VBUS（32） |

P0.15（COL7）は nice!nano 用ブートローダの LED ピンと同じなので、ブートローダは本機用の設定でビルドします。

## 基板

| 項目 | 内容 |
|---|---|
| 外形 | 206 × 68 mm（キー領域＋周囲 1 mm）、手前中央にアンテナ用の切り欠き（x 95.2–105.8 mm、奥行き 4.1 mm） |
| 層 | 2 層、1.6 mm。部品はすべて裏面（エンコーダーと SWD 端子のみスルーホール） |
| 配線ルール | 線幅・間隔 0.12 mm、ビア 0.5 / 0.3 mm |
| 穴 | スイッチ軸穴 φ5 mm × 43、M2 取り付け穴 φ2.2 mm × 5（空きマス） |
| 電源部品 | 最上段キーの奥側の空き（奥行き約 5.7 mm）に配置。USB-C は SW3 と SW4 の間 |
| 配線 | EasyEDA のクラウド自動配線＋未配線分の再配線。DRC エラー 0 |

配置は `scripts/gen_placement.py`（座標）→ `scripts/build_pcb.js`（EasyEDA の PCB ソースを組み立て）で作っています。配線データは EasyEDA のプロジェクト（PCB_ogm11-Kagutuchi）にあります。

## キーマトリクス

Jupiter と同じ 4 行 × 12 列（COL2ROW）です。列 → スイッチ（ソケット 1 番）→ ソケット 2 番 → ダイオードのアノード → カソード → 行。

| | C0 | C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 | C9 | C10 | C11 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R0 | ENC1 | SW3 | SW4 | SW5 | SW6 | SW7 | SW8 | SW9 | SW10 | SW11 | SW12 | ENC2 |
| R1 | SW13 | SW14 | SW15 | SW16 | SW17 | SW18 | SW19 | SW20 | SW21 | SW22 | SW23 | SW24 |
| R2 | SW25 | SW26 | SW27 | SW28 | SW29 | SW30 | SW31 | SW32 | SW33 | — | SW34 | SW35 |
| R3 | SW36 | SW37 | SW38 | SW39 | SW40 | — | SW41 | SW42 | — | SW43 | SW44 | SW45 |

## 実装

- **PCBA（Economic・片面）**：下記以外のすべて
- **手はんだ**：ホットスワップソケット SW3–SW45、ロータリーエンコーダー ENC1・ENC2
- **実装しない**：SWD 端子 J2（穴だけ。書き込み時にジャンパー線を挿す）

JLCPCB で注文するときは、上の手はんだ部品と J2 を BOM の実装対象から外してください。

## 部品ライブラリの出典

部品のシンボル・フットプリント（UUID・属性）は JLCEDA/EasyEDA Official Library のものです。

- JLCEDA: https://lceda.cn/
- EasyEDA: https://easyeda.com
