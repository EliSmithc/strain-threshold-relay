# Data flow: from the gate to your graphs

![Data flow diagram](diagrams/data-flow.png)

(The diagram is made by `diagrams/data-flow-gen.py`. Edit that and re-run it to change the picture.)

## The short version

1. The **ESP32** reads the gauge about 10 times a second and decides on the spot whether to trip the relay.
2. Once a second it bundles a small summary message and sends it over Wi-Fi to **Mosquitto**.
3. Mosquitto hands a copy to everyone who has asked for that kind of message.
4. **Telegraf** is one of those. It files each message into **InfluxDB**.
5. **Grafana** reads InfluxDB and draws the graphs.

## Step by step

### 1. At the gate: read, decide, act

- The HX711 gives the ESP32 a new number about 10 times a second.
- The ESP32 checks **every** one of those raw readings against the trip threshold. If the force is too high, it flips the relay and the gate opens. This happens right there on the ESP32, with no Wi-Fi and no server involved.
- That's why the server side is optional. It can be off, rebooting or broken, and the gate is still protected.

### 2. Bundling: one message per second

Sending 10 messages a second would be wasteful, so the ESP32 sums up each second in one small message:

- `kg`: the average force over that second
- `peak_kg`: the highest single reading in that second. Gusts are short, so this is the number that matters most.
- `tripped`, `fault`: 1 or 0

Each message is labeled with a **topic**, which works like the name on a mailbox:

| Topic | When it's sent |
|---|---|
| `gate/force` | every second (the summary above) |
| `gate/event` | only when something happens: trip, reset, sensor fault |
| `gate/status` | `online` when it connects, `offline` if it drops off |

If Wi-Fi or the server is down, the ESP32 just skips that message and carries on.

### 3. Mosquitto: the post office

- Mosquitto receives each message and immediately hands a copy to every program that has *subscribed* to that topic.
- It doesn't keep anything. It's a post office, not a warehouse. If nobody is listening, or the server is off, those messages are gone. (That's fine. It only means a gap in the graph.)
- The ESP32 doesn't know or care who is listening. It just sends to the topic.

### 4. The subscribers decide where the data goes

Telegraf's config file (`telegraf/telegraf.conf`) says "subscribe to `gate/force` and `gate/event`, and write what you get into InfluxDB". That's how readings end up in the database. The ESP32 never talks to InfluxDB directly.

**Why can't InfluxDB just subscribe itself?** It doesn't speak MQTT. Think of InfluxDB as a filing cabinet and Telegraf as the clerk. The cabinet holds the records, but someone has to pick up the mail, open it, and file it. Telegraf:

- turns each JSON message into a database row
- stamps it with the time it arrived
- saves rows in batches every few seconds, which is easier on the database (and on a Raspberry Pi's SD card)

### 5. Grafana: the graphs

Grafana doesn't receive anything from MQTT. When you open the dashboard, it asks InfluxDB for "force over the last 24 hours" and draws it. It refreshes every 10 seconds.

### 6. Adding more listeners later

Because Mosquitto copies messages to anyone who subscribes, you can add another listener without touching the ESP32. Home Assistant is the main example. Point it at Mosquitto and it can send a phone alert on a `gate/event` trip. The firmware stays exactly the same.

## Where things live

| Step | Runs on | Needs the network? |
|---|---|---|
| Read gauge, decide, trip relay | ESP32 at the gate | No |
| Send 1/s summary | ESP32 → Wi-Fi | Yes, and it's skipped if down |
| Post office | Mosquitto (Docker) | Yes |
| File into database | Telegraf → InfluxDB (Docker) | Yes |
| Graphs | Grafana (Docker), viewed in your browser | Yes |
| Phone alerts (optional) | Home Assistant (Docker) | Yes |
