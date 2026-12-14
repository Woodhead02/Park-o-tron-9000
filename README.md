# Park-o-tron 9000

A bright LED ring for the garage wall that helps you park.

- **Red** while something is in the garage doorway.
- **Green** once the doorway is clear.
- Then a **parking gauge** as you pull in: the ring fills green, then amber, then red right where you want to stop. If you go too far, it flashes red.

It mounts over a standard outlet box, so the power supply hides in the wall.

![The case](images/case.png)

## Pick your version

| | **Konnected version** | **Standalone version** |
|---|---|---|
| Red / green "doorway clear" light | ✅ | – |
| Parking gauge | ✅ | ✅ |
| Needs Home Assistant | Yes | No |
| Needs a Konnected garage door controller | Yes | No |
| Firmware file | [`firmware/park-o-tron-konnected.yaml`](firmware/park-o-tron-konnected.yaml) | [`firmware/park-o-tron-standalone.yaml`](firmware/park-o-tron-standalone.yaml) |

**Before you start the Konnected version:** you need a [Konnected](https://konnected.io) garage door controller (GDO blaQ or white) that's already set up and working in Home Assistant. The light gets the door and photo-eye status from it.

**The standalone version** works on its own. You set it up from its own little web page on your phone.

## Parts

| Part | Notes |
|---|---|
| [Adafruit ESP32-S2 Feather with BME280](https://www.adafruit.com/product/5303) (#5303) | The brain. Also gives you the garage temperature and humidity for free. Get it **without** headers. |
| [Adafruit NeoPixel Ring, 24 LEDs](https://www.adafruit.com/product/1586) (#1586) | The light. |
| [SparkFun Distance Sensor VL53L1X, Qwiic](https://www.sparkfun.com/products/14722) (SEN-14722) | Measures how far away the car is, up to about 4 m. |
| [STEMMA QT / Qwiic cable, 50 mm](https://www.adafruit.com/product/4399) (#4399) | Connects the sensor to the Feather. No soldering. |
| 330–470 Ω resistor | Goes in the ring's data wire. |
| 470–1000 µF capacitor (6.3 V or higher) | Goes across the ring's power. Protects the LEDs. |
| Short USB-C cable, right-angle | Runs from the power supply through the back plate. |
| In-wall USB power module, or a USB charger | 5 V, 2 A or more. Must fit inside a single-gang box. Use a UL-listed one. |
| Single-gang outlet box | New-work or old-work. Old-work box ears are fine. |
| 2 × #6-32 screws, about 5/8" | Holds the back plate to the box. |
| 4 × M2.5 screws, short (optional) | Holds the Feather on its posts. A dab of hot glue works too. |
| A few inches of hookup wire | For the ring. |
| PLA filament + **clear PETG** filament | You need a printer that can print two materials (AMS, tool changer, etc.). |

## Print it

Grab the files from [`stl/`](stl):

- **`park-o-tron-body.stl` + `park-o-tron-lens.stl`**: these two print together as one part. The clear lens is printed right inside the body, so there's no gluing.
  1. Drag **both** files into your slicer at once. When it asks "load as a single object with multiple parts?", say **Yes**.
  2. Set the body to PLA and the lens to clear PETG.
  3. Print it face down (that's how the files come in). No supports needed.
- **`park-o-tron-back-plate.stl`**: print it wall side down (also how it comes in). Turn on supports, **build plate only**. The underside has a shallow pocket, and the supports hide against the wall. Using PETG as the support interface makes them pop right off.

Want to change something? [`cad/park_o_tron_case.py`](cad/park_o_tron_case.py) generates all three files. Install the libraries with `pip install manifold3d trimesh numpy`, then run `python park_o_tron_case.py ../stl`.

## Wire it

![Wiring](images/wiring.png)

| From | Through | To (Feather pin) |
|---|---|---|
| Ring **PWR 5V** | | **USB** |
| Ring **GND** | | **GND** |
| Ring **Data In** | 330–470 Ω resistor | **5** |
| Capacitor long leg (+) | | Ring PWR 5V |
| Capacitor striped leg (–) | | Ring GND |
| Distance sensor | Qwiic cable | STEMMA QT socket |

Solder the wires to the front of the Feather and keep the back flat, because it sits flat on the back plate.

## Put it together

1. Screw the Feather onto the 4 posts on the back plate, with the USB-C port pointing down.
2. Clip the distance sensor into the pod at the bottom of the body. Push it in from the back until the 4 clips snap over it. The sensor faces out, and the cable goes up into the body.
3. Lay the ring in the front of the body, LEDs facing the lens.
4. Run the USB-C cable from the power supply through the slot in the back plate, and plug it into the Feather.
5. Screw the back plate to the outlet box, then snap the body onto it. The 4 posts on the plate press the ring against the lens.

## Flash it

These steps use ESPHome. The easiest way to run it is the ESPHome Builder app in Home Assistant. Without Home Assistant, use [ESPHome on your computer](https://esphome.io/guides/getting_started_command_line/).

1. Create a new device called `park-o-tron` (board: ESP32-S2).
2. Open its config. Keep the Wi-Fi lines and the `api` encryption key that ESPHome made for you. Replace everything else with the YAML for your version.
3. **Konnected version only:** near the top, change `obstruction_entity` and `door_entity` to your Konnected device's entities. You can find them in Home Assistant under Settings > Devices.
4. Install it over USB the first time. If the board isn't found, hold **BOOT**, tap **RESET**, then let go of BOOT.

## Set your parking spot

1. Park the car exactly where you want it to stop.
2. Press **Set Parking Distance**:
   - **Konnected version:** on the device page in Home Assistant.
   - **Standalone version:** on the light's own web page. Go to `http://park-o-tron.local` on your Wi-Fi. If Wi-Fi isn't set up, join the **Park-o-tron Setup** hotspot (password `parkotron9000`, change it in the YAML) and go to `http://192.168.4.1`.

That's it. You can also change **Approach Zone**, which sets how far out the gauge starts (default 1.5 m). In the Konnected version you can change the red and green timings too.

## Optional: faster red (Konnected GDO blaQ)

On some Chamberlain/LiftMaster openers, the blaQ hears about a blocked photo-eye 3–4 seconds late. [`extras/konnected-blaq-fast-photo-eye.yaml`](extras/konnected-blaq-fast-photo-eye.yaml) fixes that. It reads the photo-eye wire directly through one diode, which makes red show up almost instantly. The file explains the wiring. It's optional, and you do it at your own risk.

## Thanks

Thanks to BanditWorks3D's Pill Reminder for inspiring the round front with the clear lens.
