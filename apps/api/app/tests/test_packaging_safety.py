from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]


def read(relative_path: str) -> str:
    return (ROOT / relative_path).read_text(encoding="utf-8")


def test_makefile_exposes_release_targets() -> None:
    makefile = read("Makefile")

    for target in [
        "install",
        "dev",
        "api-dev",
        "web-dev",
        "test",
        "lint",
        "format",
        "eval",
        "check-memory",
        "demo-seed",
        "demo-reset",
        "docker-up",
        "docker-down",
        "docker-reset",
        "health",
    ]:
        assert f"{target}:" in makefile

    assert "scripts/check_project_memory.py" in makefile


def test_docker_compose_uses_mock_safe_defaults() -> None:
    compose = read("docker-compose.yml")

    assert "sqlite:////data/agent_sentinel.db" in compose
    assert "AGENT_PROVIDER: mock" in compose
    assert "CONNECTOR_MODE: mock" in compose
    assert 'ENABLE_REAL_CONNECTORS: "false"' in compose
    assert 'ENABLE_REAL_EXTERNAL_ACTIONS: "false"' in compose
    assert 'ENABLE_REAL_WRITE_ACTIONS: "false"' in compose
    assert 'ENABLE_REAL_DESTRUCTIVE_ACTIONS: "false"' in compose
    assert 'ENABLE_DEMO_MODE: "true"' in compose
    assert "condition: service_healthy" in compose
    assert "agent_sentinel_data" in compose


def test_packaging_files_exist() -> None:
    for relative_path in [
        "apps/api/Dockerfile",
        "apps/web/Dockerfile",
        ".dockerignore",
        "docker-compose.yml",
        ".env.example",
    ]:
        assert (ROOT / relative_path).exists()


def test_no_real_secret_or_action_defaults() -> None:
    env_example = read(".env.example")
    api_dockerfile = read("apps/api/Dockerfile")

    assert "AGENT_PROVIDER=mock" in env_example
    assert "ENABLE_REAL_CONNECTORS=false" in env_example
    assert "ENABLE_REAL_EXTERNAL_ACTIONS=false" in env_example
    assert "ENABLE_REAL_WRITE_ACTIONS=false" in env_example
    assert "ENABLE_REAL_DESTRUCTIVE_ACTIONS=false" in env_example
    assert "ENABLE_REAL_EXTERNAL_ACTIONS=false" in api_dockerfile
    assert "sk-" not in env_example
    assert "OPENAI_API_KEY=" not in env_example
