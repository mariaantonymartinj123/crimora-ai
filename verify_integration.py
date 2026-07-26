"""Run from the project root to verify backend routes without changing data."""

from fastapi.testclient import TestClient

from backend.main import app


def main() -> None:
    client = TestClient(app)
    checks = [
        "/health",
        "/api/analytics/summary",
        "/api/crimes/?limit=1",
        "/api/chat/health",
    ]

    failed = False
    for path in checks:
        response = client.get(path)
        label = "OK" if response.status_code == 200 else "FAILED"
        print(f"[{label}] {path} -> {response.status_code}")
        if response.status_code != 200:
            failed = True

    if failed:
        raise SystemExit(1)

    print("Frontend/backend API route verification passed.")


if __name__ == "__main__":
    main()
