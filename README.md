# Docker for Robotics — Containerisation Tasks

This repository contains a series of hands-on exercises exploring Docker fundamentals
in the context of robotics workflows: containerising a 
standalone Python script,
building a multi-container app with Docker Compose, 
and running ROS 2 (Humble) nodes across separate containers.

### Output screenshots for Task_3

<img src="screenshots/s1.png" alt="Task output 1" width="700">

<img src="screenshots/s2.png" alt="Task output 2" width="700">


## Repository structure

```
Docker_intro/
├── Docker_T1/          # Task 1: Containerised Python script
│   ├── robot_info.py
│   ├── Dockerfile
│   └── .dockerignore
├── Docker_T2/          # Task 2: Multi-container app with Compose
│   ├── sensor.py
│   ├── logger.py
│   ├── Dockerfile
│   └── docker-compose.yml
├── Docker_T3/           # Task 3: ROS 2 in Docker
│   └── Dockerfile
├── .gitignore
└── README.md
```

## Prerequisites

- Docker Engine installed, with the Compose plugin (`docker compose`)
- A Linux host (or WSL2) with your user added to the `docker` group — otherwise
  prefix every command below with `sudo`
- ~2 GB free disk space for the `ros:humble` base image

---

## Task 1 — Containerised Python script

**What it does:** `robot_info.py` prints basic environment info from inside the
container — hostname, OS, Python version, and current timestamp — to confirm
the script is genuinely running inside Docker rather than on the host.

**Build the image:**
```bash
cd Docker_T1
docker build -t robot_info:1.0 .
```

**Run it (one command):**
```bash
docker run --rm robot_info:1.0
```

**Expected output:**
```
=== Robot Environment Info ===
Hostname    : 3f1a9c2b8e21
OS          : Linux 5.15.0
Python      : 3.10.13
Time        : 2026-07-04 12:00:00.123456
Running inside Docker!
```

**Notes:**
- Base image: `python:3.10-slim`
- `.dockerignore` excludes `__pycache__/`, `*.pyc`, `*.log`, and repo metadata from
  the build context to keep the image lean and builds fast.

---

## Task 2 — Multi-container app with Docker Compose

**What it does:** Two cooperating services connected by a shared named volume:

| Service  | Role |
|----------|------|
| `sensor` | Every 2 seconds, generates a random float "reading" and appends it to a shared log file |
| `logger` | Tails that same file and prints any new lines as they're written |

Both containers are built from the same image but run different entrypoint commands,
and share data purely through the Docker volume — not through direct network calls.

**Build and run (one command):**
```bash
cd Docker_T2
docker compose up --build
```

**Expected output** (interleaved, color-coded by service in your terminal):
```
sensor_sim    | [sensor] wrote: 2026-07-04T12:00:00 - Sensor reading: 24.31
sensor_logger | [logger] new entry: 2026-07-04T12:00:00 - Sensor reading: 24.31
sensor_sim    | [sensor] wrote: 2026-07-04T12:00:02 - Sensor reading: 27.85
sensor_logger | [logger] new entry: 2026-07-04T12:00:02 - Sensor reading: 27.85
```

Stop both services with `Ctrl+C`, or run them in the background with:
```bash
docker compose up --build -d
docker compose logs -f
```

**Notes:**
- The named volume `sensor_data` persists the log file independently of either
  container's lifecycle — you can restart `logger` alone and it'll keep reading
  from where the file left off.
- Tear down and remove the volume when done: `docker compose down -v`

---

## Task 3 — ROS 2 in Docker (Humble)

**What it does:** A `ros:humble`-based image that automatically sources the ROS 2
environment on container startup, used to demonstrate two ROS 2 nodes — a C++
talker and a Python listener — communicating across **separate containers**.

**Build (one command):**
```bash
cd Docker_T3
docker build -t ros_final:latest .
```

**Run the talker** (Terminal 1):
```bash
docker run -it --network host --ipc=host ros_final:latest ros2 run demo_nodes_cpp talker
```

**Run the listener** (Terminal 2):
```bash
docker run -it --network host --ipc=host ros_final:latest ros2 run demo_nodes_py listener
```

You should see the talker publishing:
```
[INFO] [talker]: Publishing: 'Hello World: 1'
```
and the listener receiving the same messages:
```
[INFO] [listener]: I heard: [Hello World: 1]
```

**Why both flags matter:**
- `--network host` — ROS 2 discovery relies on UDP multicast; without host
  networking, containers sit on isolated bridge networks and can't find each other.
- `--ipc=host` — ROS 2's default middleware (Fast DDS) uses **shared memory**
  (`/dev/shm`) for the actual data transfer between processes it detects as being
  on the same host. Each container has its own isolated IPC namespace by default,
  so even though `--network host` lets discovery succeed, message payloads never
  arrive without also sharing the host's IPC namespace via `--ipc=host`.

**Notes:**
- The Dockerfile installs `ros-humble-demo-nodes-cpp` and `ros-humble-demo-nodes-py`
  at build time and appends `source /opt/ros/humble/setup.bash` to `~/.bashrc`, so
  any interactive shell in the container has ROS 2 commands available immediately —
  no manual sourcing required.

---

## Cleaning up

Docker images and containers accumulate quickly while testing. Once you're done
with all tasks, reclaim disk space with:

```bash
docker system prune -a -f
```

- `-a` removes all unused images (not just dangling ones), not only stopped containers
- `-f` skips the interactive confirmation prompt

If you also want to remove named volumes (e.g. the Task 2 `sensor_data` volume):
```bash
docker volume prune -f
```

---

## Summary of one-command runs

| Task | Command |
|------|---------|
| Task 1 | `cd Docker_T1 && docker build -t robot_info:1.0 . && docker run --rm robot_info:1.0` |
| Task 2 | `cd Docker_T2 && docker compose up --build` |
| Task 3 (talker)  | `cd Docker_T3 && docker build -t ros_final:latest . && docker run -it --network host --ipc=host ros_final:latest ros2 run demo_nodes_cpp talker` |
| Task 3 (listener) | `docker run -it --network host --ipc=host ros_final:latest ros2 run demo_nodes_py listener` |
