# Prayer Clock

A single web page (`index.html`) that shows a big clock and Oman prayer times, and plays the adhan at each prayer time. Nothing is installed on the TV: the TV opens this page in its browser.

## What's in the repo

| Path | What it is |
| --- | --- |
| `index.html` | The app: clock, prayer times, adhan, alarm, stopwatch, settings |
| `audio/` | Adhan recordings (Oman, Makkah, Madina, Jordan), takbir clips, chimes, thikr |
| `fonts/` | Arabic font files |
| `server/app_server.py` | Small web server that serves `index.html` on your LAN |
| `setup_autostart.ps1` | Makes the server start automatically at login |
| `remove_autostart.ps1` | Turns the auto-start off again |
| `tools/make_audio.py` | Rebuilds the processed audio files |

## How it's exposed to the TV

1. `server/app_server.py` serves this folder on the laptop on port **8099**, for example `http://192.168.100.4:8099/`.
2. In the TV's Browser app, open that address and add it to Favorites. It then shows up as a "Cloud Link" tile on the TV home screen.

The laptop serves the page and the TV opens it. That's the whole setup.

To test the server once without auto-start:

```powershell
python server\app_server.py
```

## Starting automatically at login

Run this once from an Administrator PowerShell window (Start → type PowerShell → right-click → **Run as administrator**):

```powershell
powershell -ExecutionPolicy Bypass -File "<path-to-repo>\setup_autostart.ps1"
```

After that the server starts by itself every time you log in, so the TV tile always has something to load.

> The TV tile only works while the laptop is on and logged in. If the laptop is off or asleep, the tile won't load until it's back.

## Using it

Open the **Prayer Clock** tile on the TV.

- **Tabs:** Clock / Alarm / Stopwatch along the top. Back on the remote returns to Clock.
- **Settings:** press the gear (top-right). Close it with the X at the top, Done at the bottom, Back on the remote, or by tapping outside it.
  - **Language:** English or Arabic. All text switches; digits stay 0–9 in both.
  - **Adhan voice:** Oman / Makkah / Madina / Jordan. Tap a voice and it starts playing straight away. Tap it again or press Stop to stop it.
  - **Adjust prayer times:** add or subtract minutes from each prayer's fetched time. The resulting time appears next to the − / + buttons and updates as you press them.
  - **Iqama:** minutes after each adhan (0 hides it).
- Press any remote key during the adhan to stop it.

### Alarm

- Set hour / minute / AM-PM, choose **Every day** or **Once**, then **Add alarm**.
- Each alarm has On/Off and Delete.
- Any key stops a ringing alarm.
- The page has to be open on the TV for an alarm to ring.

### Stopwatch

Start/Stop, Lap, Reset. It keeps counting while you're on another tab.

### Reminders and thikr

- **20 minutes before each adhan:** a short chime and a message at the bottom of the screen.
- **5 minutes before each iqama:** the opening "Allahu akbar, Allahu akbar" of your chosen adhan voice, plus a message. This needs an iqama of 5 minutes or more.
- **Thikr every 30 minutes** (at :00 and :30, day and night): a message at the bottom and a voice reciting it. Choose which thikr you want in Settings.
- Sounds never overlap. When two are due at once, the order is: adhan, then iqama reminder, then 20-minute chime, then thikr.
- Each of these has On/Off and a Test button in Settings.

## Audio files

| Path | Contents |
| --- | --- |
| `audio/originals/` | Untouched copies of the 4 adhan recordings |
| `audio/adhan-*.mp3` | The same adhans, volume-levelled (Madina and Oman were very quiet) |
| `audio/takbir-*.mp3` | The opening two takbirs of each adhan, used for the iqama reminder |
| `audio/tone-20.mp3` | The 20-minute chime |
| `audio/alarm.wav` | The alarm sound |
| `audio/thikr/*.mp3` | 23 recorded thikr by human reciters, mostly the Hisn al-Muslim recitation. Sources are in [`audio/thikr/CREDITS.txt`](audio/thikr/CREDITS.txt) |

### Replacing recordings

- To swap an adhan, replace the matching file in `audio/` and keep the same name, e.g. drop your own file over `audio/adhan-jordan.mp3`.
- To change the alarm sound, replace `audio/alarm.wav` with a file of the same name.
- To rebuild all the processed audio (for example after replacing a file in `audio/originals/`):

  ```powershell
  python tools\make_audio.py
  ```

  If a takbir clip cuts too early or too late, edit `TAKBIR_CUTS` in that script.

## Turning it off

- Run `remove_autostart.ps1` as administrator to stop the auto-start.
- Remove the Favorite / Cloud Link on the TV to remove the tile.
