# Default target
default: install lint

# Install local dependencies
install:
	uv lock --upgrade
	uv sync --all-extras

# Run linters
lint:
	uv run ruff format . --exclude migrations
	uv run mypy . --exclude migrations