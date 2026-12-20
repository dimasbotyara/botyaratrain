# 🚂 botyaratrain

**🇬🇧 English** · [🇷🇺 Русская версия](README.ru.md)

> A cozy 2D steam-train simulator built with Python + pygame. Drive a locomotive
> around a ring route through 10 stations and 5 biomes, haul cargo, watch your
> engine temperature — and don't break down in the desert. 🌵🔥

![gameplay](screenshots/gameplay-forest.png)

---

## 📖 About

**botyaratrain** is a side-scrolling arcade train game: all of the world, the
locomotive, weather and UI are drawn **procedurally in code** — no big art
library, just Python and pygame (plus Kenney animal sprites and two fonts).

You are the driver of a small steam locomotive. The route is a ~15 km loop
through forest, desert, winter, swamp and mountains. At each station you can
pick up cargo and deliver it further along the loop — the pay grows with
distance. Fuel is cheap, coolant is cheaper, but a broken engine in the middle
of a sandstorm is not. 💸

| | |
|---|---|
| 🕹 Genre | 2D train arcade / economy sandbox |
| 🐍 Stack | Python 3, [pygame](https://pygame.org) |
| 🖥 Window | 1400×700, 60 FPS |
| 🌍 Languages | 🇷🇺 Russian / 🇬🇧 English (hot-switchable) |
| 📦 Version | 0.1 |

## 📸 Screenshots

| | |
|---|---|
| ![Main menu](screenshots/menu-main.png)<br><sub>**Main menu** — the train keeps puffing in the background</sub> | ![New game](screenshots/menu-name.png)<br><sub>**New game** — enter the driver's name</sub> |
| ![Load game](screenshots/menu-load.png)<br><sub>**Load game** — saved runs</sub> | ![Station services](screenshots/station-services.png)<br><sub>**Station** — refuel & buy coolant</sub> |
| ![Cargo](screenshots/station-cargo.png)<br><sub>**Station → Cargo** — available & carried goods</sub> | ![Upgrades](screenshots/station-upgrades.png)<br><sub>**Station → Upgrades** — six upgrade branches</sub> |
| ![Night ride](screenshots/night-ride.png)<br><sub>**Night ride** — headlight, lamps and fireflies</sub> | ![Desert](screenshots/biome-desert.png)<br><sub>**Desert** — a sandstorm and +55% engine heat</sub> |
| ![Winter](screenshots/biome-winter.png)<br><sub>**Winter** — snowfall and cold air</sub> | ![Swamp](screenshots/biome-swamp.png)<br><sub>**Swamp** — rain over the marshes</sub> |
| ![Mountains](screenshots/biome-mountains.png)<br><sub>**Mountains** — snow near Vysokogorsk</sub> | ![Bridge](screenshots/bridge-ride.png)<br><sub>**Bridge** — spray from the wheels at speed</sub> |
| ![Tunnel](screenshots/tunnel-ride.png)<br><sub>**Tunnel** — dust, darkness and the headlight beam</sub> | ![Overheat](screenshots/overheat-fire.png)<br><sub>**Overheat!** — fire from the chimney, engine dead</sub> |
| ![Tow truck](screenshots/tow-truck.png)<br><sub>**Tow truck** — on-site repair in the desert</sub> | ![Pause](screenshots/pause-menu.png)<br><sub>**Pause** — resume, save, language, quit</sub> |

## ✨ Features

- 🚂 **Detailed steam locomotive** — boiler, brass, red driving wheels that
  actually spin, plus **5 wagon types** (boxcar, flatcar, tanker, hopper, reefer)
- ⚙️ **Physics** — mass (46 t loco + 17 t per wagon + cargo), rolling
  resistance, air drag, brake force; heavy trains accelerate slower
- 🌡️ **Engine simulation** — temperature, overheating at 100 °C, coolant
  system, and biome climate: the desert heats the engine ×1.55, winter cools it
- 🌍 **5 biomes** — forest / desert / winter / swamp / mountains, each with its
  own palette, scenery, weather and wildlife
- 🌦 **Weather** — rain, snow and sandstorms with wind, tinting the screen and
  muffling visibility
- 🌗 **Day/night cycle** — 8 real minutes per in-game day: sunrises, sunsets,
  stars, street lamps, the headlight beam and fireflies at night
- 🐾 **Wildlife** — 20+ animal kinds: giraffes and snakes in the desert,
  penguins and owls in the snow, hippos in the swamp
- 🌉 **6 bridges and 7 tunnels** placed along the route
- 📦 **Cargo economy** — 8 cargo types, rewards scale with distance
- 🔧 **6 upgrade branches** — engine, fuel tank, brakes, coolant tank, cargo
  hold, heat insulation
- 🆘 **Tow truck** — for when it all goes wrong (it will)
- 💾 **Saves** — JSON files in `saves/`, quick F5/F9
- 🇷🇺🇬🇧 **Localization** — switch Russian/English on the fly, even mid-game
- 🖱 **Full mouse UI** — every button is clickable, keyboard shortcuts too
- ✨ **Particles** — smoke, steam, sparks from braking, tunnel dust, wheel
  spray on bridges, chimney fire on overheat

## 🎯 How to play

1. 🛤 **Drive** — throttle forward/back, brake, mind the speed limit (120 km/h).
2. 📦 **Pick cargo** at a station (stop first!), deliver it to the destination
   station — the further, the richer.
3. ⛽ **Refuel and buy coolant** at stations before the gauges run dry.
4. 🔥 **Watch the temperature** — above ~84 °C the engine smokes, at 100 °C it
   dies. Coolant (key `C`) saves you; the desert is merciless.
5. 🔧 **Upgrade** the locomotive at major stations.
6. 🚆 Every **5 deliveries** you get a new wagon (up to 5) — more capacity, but
   also more mass to drag around.

### 🚉 Stations of the loop

| # | Station | Biome | ⛽ Fuel | ❄️ Coolant | 🆘 Tow | 🔧 Upgrades |
|---|---------|-------|---------|-----------|--------|-------------|
| 1 | Novograd | 🌲 Forest | $22 | $18 | $120 | ✅ |
| 2 | Berezovo | 🌲 Forest | $25 | $20 | $100 | — |
| 3 | Solnechnaya | 🏜 Desert | $30 | $15 | $150 | ✅ |
| 4 | Dunburg | 🏜 Desert | $35 | $12 | $180 | — |
| 5 | Morozovsk | ❄️ Winter | $28 | $25 | $130 | ✅ |
| 6 | Belogorye | ❄️ Winter | $26 | $22 | $110 | — |
| 7 | Tumannaya | 🌿 Swamp | $20 | $28 | $160 | ✅ |
| 8 | Kamyshovka | 🌿 Swamp | $18 | $30 | $140 | — |
| 9 | Vysokogorsk | ⛰ Mountains | $32 | $20 | $200 | ✅ |
| 10 | Perevalnaya | ⛰ Mountains | $27 | $19 | $170 | — |

<sub>Fuel/coolant prices are per full tank (100 units).</sub>

### 📦 Cargo types

| Cargo | Weight | Base price | | Cargo | Weight | Base price |
|-------|--------|-----------:|---|-------|--------|-----------:|
| 🪵 Timber | 1.0 t | $60 | | 🧱 Metal | 2.5 t | $130 |
| ⚫ Coal | 1.5 t | $85 | | 💡 Electronics | 0.5 t | $260 |
| 🥇 Gold | 2.0 t | $190 | | 🛢 Oil | 1.8 t | $150 |
| 🥫 Food | 0.8 t | $55 | | 💊 Medicine | 0.3 t | $230 |

<sub>Reward = base price × quantity × (1 + 0.42 × distance km).</sub>

### 🔧 Upgrades

| Upgrade | Levels | Effect |
|---------|-------:|--------|
| 🚀 Engine | 5 | Max speed +12% per level |
| ⛽ Fuel tank | 5 | Tank capacity +20% per level |
| 🛑 Brakes | 5 | Braking power +16% per level |
| ❄️ Coolant tank | 5 | Coolant capacity +20% per level |
| 📦 Cargo hold | 5 | +1 cargo slot per level |
| 🛡 Heat shield | 3 | Engine heat −18% per level |

<sub>Prices start at $120–340 and grow ×1.55–2.0 per level.</sub>

### ⌨️ Controls

| Action | Key / mouse |
|--------|-------------|
| Throttle forward / backward | `→` / `D` and `←` / `A` |
| Brake | `Space` / `S` |
| Open station menu (stop at a station first) | `E` |
| Switch station-menu tabs | `Tab` |
| Quick actions inside the menu | `1`–`6` |
| Deliver cargo (Cargo tab) | `D` |
| Horn 📢 | `H` |
| Coolant on/off | `C` |
| Call tow truck | `T` |
| Save / Load | `F5` / `F9` |
| Pause / close menu | `Esc` |
| Everything above | 🖱 click the buttons |

💡 **Tips**: keep the tank above ~25% in the desert, switch coolant on before
84 °C, remember that saving works only while stopped at a station, and long
hauls pay the most — gold from Novograd to Belogorye is a classic. 🥇

## 🚀 Quick start

```bash
# 1. Clone
git clone https://github.com/dimasbotyara/botyaratrain.git
cd botyaratrain

# 2. Install dependencies (Python 3.10+, only pygame)
python -m pip install -r requirements.txt

# 3. Play!
python main.py
```

## 📸 Re-generating the screenshots

All pictures in this README are produced by an **automatic screenshotter** that
runs the real game headlessly (SDL `dummy` video driver — no window or display
needed) and photographs it in different menus and situations:

```bash
python tools/make_screenshots.py                # 🇬🇧 + 🇷🇺, all 17 scenes
python tools/make_screenshots.py --lang ru      # only Russian UI
python tools/make_screenshots.py --only menu,night,desert
python tools/make_screenshots.py --scale 0.5    # half-size PNGs
python tools/make_screenshots.py --list         # list available scenes
```

Output: `screenshots/` (English) and `screenshots/ru/` (Russian). A fixed
random seed makes the shots reproducible. The same images are embedded in
[README.md](README.md) and [README.ru.md](README.ru.md).

## 🗂 Project structure

```
botyaratrain/
├── main.py              # 🎮 entry point: game loop, events, save/load wiring
├── config.py            # 📐 all constants: physics, stations, biomes, cargo, upgrades
├── train.py             # 🚂 locomotive: physics, temperature, tow truck, drawing
├── world.py             # 🏔 background, terrain, day/night cycle, water
├── stations.py          # 🚉 ring route and stations
├── structures.py        # 🌉 bridges and tunnels
├── cargo.py             # 📦 cargo and delivery economy
├── animals.py           # 🐾 wildlife: Kenney sprites + procedural critters
├── particles.py         # ✨ smoke, steam, sparks, fire, precipitation, fireflies
├── screens.py           # 🏙 main menu, name entry, save browser
├── ui.py                # 🖱 HUD, station menu, pause menu
├── save_system.py       # 💾 JSON save files
├── localization.py      # 🇷🇺🇬🇧 all game strings in two languages
├── resources.py         # 🎨 fonts, sprites, panels, icons
├── assets/
│   ├── fonts/           # Inter & Rubik (+ their OFL licenses)
│   └── kenney_animal-pack/
├── tools/
│   └── make_screenshots.py   # 📸 the automatic screenshotter
├── screenshots/         # 🇬🇧 screenshots for this README
│   └── ru/              # 🇷🇺 screenshots for README.ru.md
├── requirements.txt
└── LICENSE              # Apache 2.0
```

Saves live in `saves/<name>.json`, UI settings (language) in
`saves/settings.json` — both gitignored.

## 🙏 Credits

- 🐾 Animal sprites — [Kenney “Animal Pack”](https://kenney.nl/assets/animal-pack) (CC0)
- 🔤 Fonts — [Inter](https://rsms.me/inter/) and [Rubik](https://github.com/googlefonts/rubik) (SIL OFL, see `assets/fonts/OFL-*.txt`)
- 🖌 Everything else — hundreds of `pygame.draw` calls lovingly arranged in Python

## 📜 License

Code is licensed under the **Apache License 2.0** — see [LICENSE](LICENSE).

---

<p align="center"> Made with 🚂 and ✨ · <a href="README.ru.md">🇷🇺 Читай по-русски</a></p>
