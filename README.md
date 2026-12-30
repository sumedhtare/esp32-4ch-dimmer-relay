# Tiny 4-channel smart switch for Home Assistant: TRIAC dimmer or relay

Two ESP32 boards, one size (32.7 x 58.4 mm), one 3D printed box. Your normal wall switches keep working, and every channel also appears in Home Assistant through ESPHome.

**[Watch the video on YouTube](https://youtu.be/yyzMJ9ussPQ)**

![3D printed box](box/preview.png)

## Which board should I choose?

| | [TRIAC dimmer](triac-dimmer/) | [Relay switch](relay-switch/) |
|---|---|---|
| Control | Brightness and on/off | On/off only |
| Channels | 4 | 4 |
| Maximum load | 100 W per channel | 1 A per channel, 3 A in total |
| Good for | Dimmable lamps | Non-dimmable lamps and other small loads |
| Sound | Silent | Relay click |
| Wall switch inputs | 4 | 4 |
| Infrared LED for TV / AC | Yes | Yes |

The load limits are calculated, not measured limits. Check temperatures with your own load before closing the box. Large motors need a snubber or a contactor.

## Safety first

**This board connects directly to 230 V mains, which can kill.** Build it only if you are qualified to work on mains wiring, or have someone who is do the wiring. You build and use it at your own risk; it has no safety certification.

- Turn the power off at the breaker and check that it is off before touching anything.
- **Never connect a USB-serial adapter while mains is connected.** Treat the whole board as live when powered.
- The terminals, the S1-S4 holes and the parts near them are at 230 V. Always use a closed insulating box.
- Secure the wires so they cannot pull loose.

## Build it

### 1. Order the board
Upload the files from `order-files/` of the board you chose to a PCB maker such as JLCPCB: the `gerbers.zip`, then the `bom.csv` and `placement.csv` if you want the small parts fitted (both sides).

2 layers, 1.6 mm thick, 1 oz copper. Smallest track and gap 0.127 mm, smallest via 0.5 / 0.3 mm.

`full-parts-list.csv` lists every part, including those you solder yourself.

### 2. Solder the large parts
- **TRIAC board:** terminal block J1, power supply PS1, infrared LED D1.
- **Relay board:** relays K1-K4 first, pushed towards the top edge, then PS1, J1 and D1.

Relays: Hongfa HF49FD/005-**1H11**TF or HF49FD/005-**1H12**T. Each position has 5 holes, so either type fits. One hole stays empty, but it is at 230 V when that lamp is on.

D1: the flat side goes to the square pad.

### 3. Flash the firmware (mains disconnected)
1. Install [ESPHome](https://esphome.io/guides/installing_esphome).
2. In the `firmware/` folder, copy `secrets.example.yaml` to `secrets.yaml` and change every value.
3. Connect a **3.3 V** USB-serial adapter to the pads on the back: 3V3, GND, adapter TX to RX, adapter RX to TX.
4. Hold IO0 to GND, touch EN to GND for a moment, then release IO0.
5. Run `esphome run dimmer.yaml` or `esphome run relay.yaml`.

Later updates go over Wi-Fi.

### 4. Add it to Home Assistant
Home Assistant normally finds the device by itself: **Settings > Devices & services**. Enter the `api_key` from your `secrets.yaml` when asked.

**Dimming (TRIAC board):** Home Assistant shows four lights, Dimmer 1 to Dimmer 4, each with its own brightness slider. You can set all four to different levels at the same time. The wall switches turn the lamps on and off; they do not change the brightness.

### 5. Print the box
Print `box/base.stl` and `box/lid.stl`. The same box fits both boards. It snaps together without screws, and measures about 38 x 64 x 31 mm without the snap hooks. Use a heat-resistant, flame-retardant filament; PLA softens when warm. `box.py` (FreeCAD) makes the box if you want to change it.

### 6. Wire it (power off)

Terminals: `L  N  1  2  3  4`

- **L, N:** live and neutral.
- **1 to 4:** each lamp goes between its output and neutral. Join the lamp neutrals outside the board.
- **S1 to S4:** live > wall switch > S hole. Use the **same live that feeds terminal L**, never another phase or circuit. Use thin wire, about 0.5 mm².

**Fuse and varistor (optional):** the board runs without them, but they are strongly recommended for safety. They protect against fire if a part fails or a surge hits, and the HLK-2M05 power supply datasheet asks for both. Neither is on the board, so fit them outside it: a T3.15A slow 250 V fuse in the live wire, then a 10D561K varistor between the fused live and neutral. Take terminal L and the wall switches from the fused live.

Use plain wall switches. A switch with an indicator light may read as "on".

## Pins

| Channel | Output | Wall switch |
|---|---|---|
| 1 | GPIO21 | GPIO32 |
| 2 | GPIO25 | GPIO33 |
| 3 | GPIO23 | GPIO27 |
| 4 | GPIO19 | GPIO14 |

Infrared LED GPIO4, Wi-Fi LED GPIO13 (steady = connected, blinking = not connected), zero cross GPIO34 (TRIAC board only).

## Problems?

| Problem | Try this |
|---|---|
| Lamps flicker when dim | Raise `min_power` in `triac-dimmer/firmware/channel.yaml`, and check that the lamp is dimmable |
| Lamp stays off at a low slider setting | Many LED lamps need a minimum level to start; raise `min_power` |
| Wi-Fi LED keeps blinking | Join the "Dimmer setup" or "Relay setup" hotspot and enter your Wi-Fi details |
| Will not flash | Swap TX and RX, then repeat the IO0 / EN step |
| Wall switch always reads "on" | Replace a switch that has an indicator light |

## Change the design
Open `kicad/project/mini.kicad_pro` in KiCad 9, or the file in `easyeda/` in EasyEDA Pro.

## Licence
Hardware and box: [CERN-OHL-P-2.0](LICENSE-HARDWARE.txt). Firmware: [MIT](LICENSE-FIRMWARE.txt). The KiCad footprints come partly from the KiCad libraries, which have their own licence (CC-BY-SA 4.0 with an exception for designs).
