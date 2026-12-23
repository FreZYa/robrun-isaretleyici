# ROB RUN Collection Marker

Open your inventory in ROB RUN and this tool draws boxes around the items that belong to Collection Table sets,
so you can see at a glance what to keep and what is extra.

This is a fan project. It is not affiliated with Kefir, Steam or robrun.info.

The interface is available in English and Turkish. It follows your Windows language on first launch. You can change it
under **Settings > Language** (**Ayarlar > Dil / Language** in Turkish).

## Ban risk

The program only looks at screenshots and draws boxes in a separate window. It does not read the game's memory,
modify its files, or send any key presses or mouse input to it. However, the game uses Easy Anti-Cheat and Kefir has
not published a list of approved tools. **The risk is not zero. Use it at your own discretion.**

## Installation

You need Windows and [Python](https://www.python.org/downloads/) 3.10 or later. Tick "Add python.exe to PATH" when
installing Python.

1. Download the project and extract it to a permanent folder.
2. Double-click `start.bat`. The first run downloads the required packages (about 150 MB).
3. On first launch, the program downloads the item icons from robrun.info.

Use `start.bat` to start the program after that too. It will not reinstall anything.

## Usage

Open your inventory with a few collection items in your bag and wait a few seconds the first time. The program
calibrates the icon size for your screen once.

| Box | Meaning |
|---|---|
| Colored, with set code | Keep it (B blue, A green, S purple, U orange) |
| Gray, STORED | Your storage count already covers the amount needed |
| Gray, EXTRA | More than your active sets need |
| No box | Not a collection item, or not recognized. Check the list before selling |

- **F8** scans manually.
- **F9** teaches the program an item it does not recognize: draw a frame around its icon, type its name, press Enter.

If the boxes do not show up in fullscreen, run the game in windowed mode.

## Known limitations

- Windows only. Tested on one PC at 1920x1080, in windowed and fullscreen mode. Other resolutions are calibrated
  automatically but have not been tested in the game.
- The "ALC BEER" can may not be recognized as Alcohol, because the game draws it differently from the downloaded icon.
  Teach it with F9.
- Quantities are not read. Enter stackable x10 materials by hand.

## Reporting a problem

Open an [issue](https://github.com/FreZYa/robrun-isaretleyici/issues) with the program version (at the bottom of
Settings), your resolution and what happened. If items are not recognized, press F8 with the inventory open; `report.txt`
in the `diagnostics` folder helps to find the cause. Look through any file or screenshot before you attach it, since issues
are public.

## Development

`python -m unittest` runs the tests. They use generated images, so neither the game nor its icons are needed.

## Privacy

The program never sends your screenshots anywhere. It only goes online to download the icons. If an F8 scan finds
nothing, the last screenshot is saved to the `diagnostics` folder on your own computer. Check what is in that folder before
sharing it.

## License

The code is released under the [MIT License](LICENSE). The game's name and artwork belong to their respective owners.
This repository contains no game artwork.
