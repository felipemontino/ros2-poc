# ROS2 POC

This repository provides a concise proof of concept demonstrating how to integrate ROS 2 with the Webots Tiago simulation.

## Overview

The project includes a bridge that connects ROS 2 and Webots and a set of control scripts for manual and autonomous testing.

## Prerequisites

- Install Webots (recommended path: `/Applications/Webots.app`).
- Install ROS 2 using the Gemini CLI. A `ros2_workspace` folder is typically created after installation.
- Ensure `pixi.toml` and `pixi.lock` are present in the `ros2_workspace`.

## Webots configuration

1. Open the Tiago sample world: File → Open Sample World → Robots → pal_robotics → Tiago → tiago.wbt.
2. In the Scene Tree (left), select the **Tiago** robot and set its controller to `extern`.
3. Start the simulation and keep it running.

## Running the bridge and commands

Start the bridge (required for other commands):

```bash
cd ros2_workspace
pixi run bridge
```

In a separate terminal, run control scripts:

```bash
cd ros2_workspace
pixi run move
pixi run accelerate
pixi run stop
```

Press `Ctrl+C` to stop a running command.

## Components

- `webots_bridge.py`: Bridge between Webots and ROS 2; publishes `/odom`.
- `go_to_point.py`: P-controller for autonomous navigation.
- `remote.py`: Sends velocity commands to `/cmd_vel`.
- `pixi.toml`: Project configuration and task definitions.

## Notes

- Middleware: `rmw_cyclonedds_cpp` is used for compatibility with macOS Apple Silicon.
- Odometry: Computed from wheel encoders and the inertial unit.
- Coordinate frame conventions: X forward, Y left, yaw positive counter-clockwise.

