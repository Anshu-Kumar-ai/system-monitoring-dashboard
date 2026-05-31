from app.main import app
from app.monitor import parse_nvidia_smi_csv
from fastapi.testclient import TestClient


def test_dashboard_page_loads():
    client = TestClient(app)

    response = client.get("/")

    assert response.status_code == 200
    assert "System Monitoring Dashboard" in response.text
    assert "CPU" in response.text
    assert "RAM" in response.text
    assert "Disk" in response.text
    assert "GPU" in response.text


def test_metrics_endpoint_returns_required_sections():
    client = TestClient(app)

    response = client.get("/api/metrics")

    assert response.status_code == 200
    data = response.json()
    assert set(data) >= {"timestamp", "cpu", "ram", "disk", "gpu"}
    assert 0 <= data["cpu"]["percent"] <= 100
    assert 0 <= data["ram"]["percent"] <= 100
    assert 0 <= data["disk"]["percent"] <= 100
    assert isinstance(data["gpu"], list)


def test_parse_nvidia_smi_csv():
    sample = "NVIDIA GeForce RTX 4060 Laptop GPU, 63, 19, 18.07, 7438, 8188\n"

    gpus = parse_nvidia_smi_csv(sample)

    assert gpus == [
        {
            "name": "NVIDIA GeForce RTX 4060 Laptop GPU",
            "temperature_c": 63.0,
            "utilization_percent": 19.0,
            "power_draw_w": 18.07,
            "memory_used_mb": 7438.0,
            "memory_total_mb": 8188.0,
            "memory_percent": 90.84,
        }
    ]
