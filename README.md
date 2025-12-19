# Network Inspector

A simple Python based network tool that:

- Detects the current Wi-Fi SSID
- Measures download and upload speed
- Measures ping (latency)
- Saves each test result to a JSON file
- Provides a menu interface for running tests and viewing history

## Features

- Cross platform SSID detection (Windows, macOS, Linux where supported)
- Uses `speedtest-cli` for measuring network throughput
- Stores results in `network_results.json` with timestamps
- Simple text menu for:
  - Running a new test
  - Viewing all saved results

## Requirements

- Python 3
- `speedtest-cli` Python package

Install dependencies:

```bash
pip3 install speedtest-cli
