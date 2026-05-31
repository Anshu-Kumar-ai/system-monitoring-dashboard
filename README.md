# System Monitoring Dashboard

A real-time system monitoring dashboard built with **Python + FastAPI**.

It shows:

- CPU usage
- RAM usage
- Disk usage
- NVIDIA GPU usage, temperature, power, and VRAM when `nvidia-smi` is available
- Real-time charts that update every 2 seconds

## Screenshot

Run the app and open `http://127.0.0.1:8000` to see the dashboard.

## Tech stack

- Python
- FastAPI
- psutil
- Jinja2
- Chart.js
- pytest

## Run locally

```bash
uv run uvicorn app.main:app --reload
```

Then open:

```text
http://127.0.0.1:8000
```

## API

### `GET /api/metrics`

Returns live metrics as JSON:

```json
{
  "timestamp": "2026-05-31T00:00:00+00:00",
  "cpu": { "percent": 12.3 },
  "ram": { "percent": 45.6 },
  "disk": { "percent": 70.1 },
  "gpu": []
}
```

## Tests

```bash
uv run pytest -q
```

## Notes

GPU monitoring uses `nvidia-smi`. If it is not available, the dashboard still works and shows CPU, RAM, and disk data.
