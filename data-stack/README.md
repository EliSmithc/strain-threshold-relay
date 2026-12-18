# Gate data stack (Docker)

This is the optional "logging and dashboards" side of the project. It runs on a
home server or a Raspberry Pi and records how hard the wind pushes on the gate,
so you can see graphs, pick a good trip threshold, and review every trip.

**It is never part of the safety path.** The ESP32 reads the gauge and flips the
relay by itself. If this server is off, unplugged or broken, the gate still
opens on high wind. The ESP32 just has nobody to report to.

## How the pieces fit

For a step-by-step walkthrough with a diagram, see [data-flow.md](data-flow.md).

```
ESP32 ──Wi-Fi──> Mosquitto ──> Telegraf ──> InfluxDB ──> Grafana (graphs in your browser)
                    │
                    └────────> Home Assistant (optional: phone alerts)
```

| Service | Plain meaning | Where you see it |
|---|---|---|
| **Mosquitto** (MQTT broker) | A post office. The ESP32 drops a small message ("12.4 kg right now") into a named mailbox called a *topic*, e.g. `gate/force`. Anyone subscribed to that topic gets a copy. The ESP32 doesn't need to know who's listening. | Nothing to look at. Port 1883. |
| **Telegraf** | A mail carrier. It subscribes to the gate topics and copies every message into the database. | Nothing to look at. `docker compose logs telegraf` |
| **InfluxDB** | A database built for "a number with a timestamp", millions of them. Like a spreadsheet where every row is one reading. | `http://<server-ip>:8086` |
| **Grafana** | Turns the database into live graphs. A "Gate wind load" dashboard is set up for you. | `http://<server-ip>:3000` |
| **Home Assistant** (optional) | Home automation hub. Can send a phone notification on a trip, or show the gate on a home dashboard. | `http://<server-ip>:8123` |

## Docker in plain terms (the venv comparison)

Your venv comparison is a good starting point, and Docker goes one step further.

- A **venv** isolates *Python packages*. Each venv has its own `site-packages`
  folder, so installing `numpy` in one doesn't touch another or the global copy.
  But every venv still shares your Mac's Python itself, its operating system,
  and its system libraries.
- A **Docker container** isolates *everything*: its own mini Linux file system,
  its own programs, libraries and settings. Mosquitto, InfluxDB and Grafana each
  get one. Nothing they install lands on your server, and they can't conflict
  with each other.

| Docker word | venv equivalent | Plain meaning |
|---|---|---|
| **Image** | `requirements.txt` plus all the downloaded packages, frozen | A read-only, ready-to-run package of a program and everything it needs. Downloaded once from Docker Hub, like `pip` downloads from PyPI. `influxdb:2` = "InfluxDB, version 2". |
| **Container** | An activated venv with your script running in it | A running copy of an image. You can start, stop and delete it. Deleting it doesn't delete the image. |
| **Volume** | Your data files, kept *outside* the venv | A storage folder Docker keeps for the container. Containers are throwaway; volumes are where the data lives, so your readings survive an upgrade or `docker compose down`. |
| **docker-compose.yml** | A script that makes several venvs and runs a program in each | One file that lists all the containers, how they connect, and their settings. `docker compose up -d` starts them all. |
| **Port mapping** `"3000:3000"` | (no equivalent) | Opens a door from the server into the container, so your browser can reach Grafana at port 3000. |
| **`.env` file** | Environment variables you'd `export` | Passwords and names, kept out of the main file. |

Where the comparison breaks down: a venv is a folder you can poke around in. A
container is more sealed. You change it through its config files (the ones in
this folder, which are "mounted" into the container) or by running a command
inside it with `docker compose exec <service> <command>`.

One more difference: images are built for a type of processor. The images here
all support both normal PCs (x86) and Raspberry Pi (ARM 64-bit), so the same
file works on either. On a Pi, use **Raspberry Pi OS 64-bit**.

## Files in this folder

| File | What it does |
|---|---|
| `docker-compose.yml` | The list of services. Read the comments in it. |
| `.env.example` | Copy to `.env` and set your own passwords and token. |
| `mosquitto/config/mosquitto.conf` | Broker settings (open on your home network to start). |
| `telegraf/telegraf.conf` | Which MQTT topics to copy into which database tables. |
| `grafana/provisioning/` | Tells Grafana where the database is, and loads the dashboard. |
| `grafana/dashboards/gate.json` | The "Gate wind load" dashboard: force graph, tripped timeline, peak force, event list. |

## Getting it running

1. **Install Docker** on the server. On a Raspberry Pi or Linux box:
   `curl -fsSL https://get.docker.com | sh`, then `sudo usermod -aG docker $USER`
   and log out and back in. (On a Mac for testing: install Docker Desktop.)
2. **Copy this folder** to the server.
3. **Make your `.env`:** `cp .env.example .env`, then edit it. Make a token with
   `openssl rand -hex 32`. Keep `.env` out of git.
4. **Start:** `docker compose up -d`. The first time it downloads the images
   (a few minutes on a Pi).
5. **Check:** `docker compose ps` should show four services "running".
   Open `http://<server-ip>:3000`, log in with the Grafana user from `.env`,
   and open Dashboards → Gate → Gate wind load. It's empty until the ESP32 sends data.
6. **Test without the ESP32:** send a fake reading from the server:
   ```
   docker compose exec mosquitto mosquitto_pub -t gate/force -m '{"kg": 3.2, "peak_kg": 3.5, "tripped": 0, "fault": 0, "uptime_s": 10}'
   ```
   It should appear on the dashboard within a few seconds.
7. **Optional, Home Assistant:** `docker compose --profile ha up -d`, then open
   port 8123 and add the MQTT integration with broker = the server's IP, port 1883.

Day to day: `docker compose down` stops everything (data kept),
`docker compose pull && docker compose up -d` updates, and
`docker compose logs -f <service>` shows what a service is doing.

Give the server a fixed IP address in your router (a "DHCP reservation"),
because the ESP32 needs to know where to send its messages.

## What the ESP32 firmware needs to publish

Three topics. All payloads are small JSON objects. Use 0/1 for true/false,
so they store as numbers and graph cleanly.

| Topic | When | Payload example | Notes |
|---|---|---|---|
| `gate/force` | About once a second | `{"kg": 12.4, "peak_kg": 13.1, "tripped": 0, "fault": 0, "uptime_s": 3600}` | `kg` = average over the second, `peak_kg` = highest single sample in that second (gusts are short, the peak is what matters). |
| `gate/event` | Only on trip, reset, or sensor fault | `{"event": "trip", "kg": 18.2, "tripped": 1}` | `event` is `"trip"`, `"reset"` or `"fault"`. Send with QoS 1 so it isn't lost. |
| `gate/status` | On connect, retained | `online` / `offline` | Set `offline` as the MQTT "last will", so the broker announces it if the ESP32 drops off Wi-Fi. |

Firmware rules, so logging can never hurt the safety logic:

- **Relay first, network second.** The trip loop in `trip_test.py` runs exactly
  as it does now. Publishing is a side job after each loop.
- **Never wait on the network.** Wrap every connect/publish in `try/except`.
  If Wi-Fi or the broker is down, skip the message and retry the connection
  every 30 s or so. A failed publish must never delay or skip a gauge read.
- **Library:** MicroPython's `umqtt.simple` (install with
  `mpremote mip install umqtt.simple`).
- **Config:** Wi-Fi name, password and the server IP in a small `secrets.py`
  on the ESP32, kept out of git.

Rough shape (not tested yet; to be written properly as a firmware step):

```python
from umqtt.simple import MQTTClient
import json

client = MQTTClient("gate-esp32", SERVER_IP, keepalive=30)
client.set_last_will(b"gate/status", b"offline", retain=True)

def publish_reading(kg, peak, tripped, fault, uptime):
    try:
        client.publish(b"gate/force", json.dumps(
            {"kg": kg, "peak_kg": peak, "tripped": int(tripped),
             "fault": int(fault), "uptime_s": uptime}))
    except OSError:
        pass  # network trouble: drop this reading, reconnect later
```

## Notes and choices

- **InfluxDB 2**, not 3: version 2 has a built-in web UI, a one-step first-time
  setup, and long-proven Grafana support, which suits a first project. A move to
  InfluxDB 3 later is possible.
- **Security:** the broker accepts anyone on your home network to start. The
  config file shows how to add a password. Don't forward these ports on your
  router to the internet.
- **Storage:** 1 reading/s is about 30 million rows a year, which is small for
  InfluxDB. `INFLUX_RETENTION=365d` drops data older than a year.
- **Not yet tested:** the compose file passes `docker compose config`
  validation, but the full stack hasn't been run end to end.
