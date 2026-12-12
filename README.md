# Prayer Clock

A single web page (`index.html`) that shows a big clock and Oman prayer times, and plays the adhan at each prayer time. It runs as a small Docker image (nginx serving the page, audio and fonts) at **https://clock.darwashi.com**. Nothing is installed on the TV: the TV opens that address in its browser.

## What's in the repo

| Path | What it is |
| --- | --- |
| `index.html` | The app: clock, prayer times, adhan, alarm, stopwatch, settings |
| `audio/` | Adhan recordings (Oman, Makkah, Madina, Syria), takbir clips, chimes, thikr |
| `fonts/` | Arabic font files |
| `Dockerfile`, `deploy/nginx.conf` | The image: nginx serving `index.html`, `audio/` and `fonts/` |
| `docker-compose.yml` | Runs the image on the server's shared `web` network, behind Caddy |
| `tools/make_audio.py` | Rebuilds the processed audio files (not part of the image) |

## Running it locally

```bash
docker compose build
docker run --rm -p 8099:80 hisense-clock:latest
```

Then open http://localhost:8099/.

## Deploying to clock.darwashi.com

The server setup (Caddy, the `web` network, how images are shipped) is described in the portfolio repo's `DEPLOYMENT.md`. This app follows the same pattern: build the image locally, copy it to the VPS, load it there. The VPS never builds.

### Server setup (done 2026-12-13)

- DNS: `clock.darwashi.com` → `212.24.110.19`.
- `~/infra/Caddyfile` on the VPS has a `clock.darwashi.com` block proxying to `clock:80`. Caddy fetched the certificate itself.
- `~/hisense-clock/docker-compose.yml` on the VPS is a copy of this repo's. If you change it here, copy it there again with `scp`.

Before copying a Caddyfile to the server, diff it against the server's copy: the server's file is the one in use, and it has had blocks the local mirror didn't.

### Each release

From the repo root, locally:

```bash
docker compose build
docker save hisense-clock:latest | gzip > ~/hisense-clock.tar.gz
scp ~/hisense-clock.tar.gz root@212.24.110.19:~/
```

On the VPS:

```bash
docker load -i ~/hisense-clock.tar.gz && rm -f ~/hisense-clock.tar.gz
cd ~/hisense-clock && docker compose up -d
docker image prune -f
```

Check https://clock.darwashi.com, then reload the page on the TV.

Caching: `index.html` is revalidated on every load, so a new release shows up on the next reload. Audio and fonts are cached for a day, so a replaced recording can take up to 24 hours to reach the TV unless its cache is cleared.

## On the TV

In the TV's Browser app, open https://clock.darwashi.com and add it to Favorites. It then shows up as a "Cloud Link" tile on the TV home screen.

Settings, alarms and adjustments are saved in the browser for this address. A tile that pointed at the old laptop address keeps its own settings, so set them again once on the new address.

## Using it

Open the **Prayer Clock** tile on the TV.

- **Tabs:** Clock / Alarm / Stopwatch along the top. Back on the remote returns to Clock.
- **Settings:** press the gear (top-right). Close it with the X at the top, Done at the bottom, Back on the remote, or by tapping outside it.
  - **Language:** English or Arabic. All text switches; digits stay 0–9 in both.
  - **Theme:** Green (default), Brown or Blue. Changes the highlight colour across the page.
  - **Adhan voice:** Oman / Makkah / Madina / Syria. Tap a voice and it starts playing straight away. Tap it again or press Stop to stop it.
  - **Adjust prayer times:** add or subtract minutes from each prayer's fetched time. The resulting time appears next to the − / + buttons and updates as you press them.
  - **Iqama:** minutes after each adhan (0 hides it). Defaults: 20 minutes, Maghrib 7.
  - **Ramadan:** turn the "Ramadan in N days" line under the prayer countdown on or off. During Ramadan it shows the day of Ramadan instead.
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
- **10 minutes before each iqama:** the opening "Allahu akbar, Allahu akbar" of your chosen adhan voice, plus a message. Never for Maghrib, and only when the iqama is more than 10 minutes after the adhan, so it never lands on the adhan itself.
- **Thikr every 30 minutes** (at :00 and :30, day and night): a small message at the bottom and a voice reciting it. Choose which thikr you want in Settings.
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

- To swap an adhan, replace the matching file in `audio/` and keep the same name, e.g. drop your own file over `audio/adhan-syria.mp3`.
- To change the alarm sound, replace `audio/alarm.wav` with a file of the same name.
- To rebuild all the processed audio (for example after replacing a file in `audio/originals/`):

  ```bash
  python tools/make_audio.py
  ```

  Then rebuild and deploy the image.

  If a takbir clip cuts too early or too late, edit `TAKBIR_CUTS` in that script.

## Turning it off

- On the VPS: `cd ~/hisense-clock && docker compose down`, and remove the `clock.darwashi.com` block from the Caddyfile.
- Remove the Favorite / Cloud Link on the TV to remove the tile.
