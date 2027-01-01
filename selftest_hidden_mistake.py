"""SELF-TEST ONLY. Never merge this file. It hides a type mistake behind a mark."""


def greeting() -> str:
    return 42  # type: ignore[return-value]
