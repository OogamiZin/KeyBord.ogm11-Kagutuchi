# 書き込み方法

書き込みは2段階です。

1. **初回だけ**：SWD 書き込み器でブートローダ（Adafruit nRF52 Bootloader）を書き込む
2. **2回目以降**：USB 接続 → 書き込みモード → UF2 をドラッグ＆ドロップ

## 1. 初回：ブートローダの書き込み

### 書き込み器（ogm9-Izanami を流用）

[ogm9-Izanami](https://github.com/OogamiZin/KeyBord.ogm9-Izanami) は Raspberry Pi Pico と同じ構成（RP2040、2MB フラッシュ、12 MHz 水晶）なので、公式の debugprobe ファームウェア（`debugprobe_on_pico.uf2`）をそのまま書き込むと CMSIS-DAP 書き込み器になります。

| 信号 | Izanami 側の取り出し位置 | RP2040 |
|---|---|---|
| SWCLK | SW3（最上段・左から3番目）のソケット **1番端子**（COL2） | GP2（ピン4） |
| SWDIO | SW4（最上段・左から4番目）のソケット **1番端子**（COL3） | GP3（ピン5） |
| GND | エンコーダー U5 の 5番端子（押しボタン側） | — |

- ソケットの 1番端子は列の線に直結しています（表から見て左側、裏から見て右側）。2番端子はダイオード経由で行の線につながるので使えません。
- 取り付け後は SW3・SW4 のスイッチを抜いておきます。書き込み中は COL2〜COL5 のキーを押さないでください（GP4 / GP5 は debugprobe の UART と共用）。
- 元に戻すときは BOOT パッドをショートして Izanami の Vial 用 .uf2 を書き戻します。

### 手順

1. Izanami の BOOT パッドをショートしたまま USB 接続し、RPI-RP2 ドライブに `debugprobe_on_pico.uf2` をコピーする。
2. Izanami と Kagutuchi の SWD 端子を SWCLK・SWDIO・GND の3本でつなぐ。
3. Kagutuchi は **USB で給電**する（電池給電だと VDD が約 3.0 V になり、3.3 V の信号が入力上限ぎりぎりになるため）。
4. Mac で probe-rs を使って書き込む。

   ```sh
   probe-rs erase --chip nRF52840_xxAA --allow-erase-all
   probe-rs download --chip nRF52840_xxAA --binary-format hex bootloader.hex
   ```

5. リセットボタンを押して USB ドライブが現れれば完了。

## 2. 2回目以降：ファームウェアの更新

1. RMK のファームウェアをビルドして .uf2 を作る。
2. キーボードを USB で Mac につなぐ。
3. リセットボタンを素早く2回押す（またはキーマップのブートローダキー）。
4. 現れた USB ドライブに .uf2 をドラッグ＆ドロップする。書き込み後は自動で再起動します。

## 未確定

- ブートローダのビルド設定（LED・ボタンのピン）：既製の設定に合わせるか、Kagutuchi 用にビルドするか
- RMK 側のフラッシュ配置（ブートローダ・アプリ・設定保存領域が重ならないこと）
