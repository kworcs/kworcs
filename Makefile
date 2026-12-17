SHELL := /bin/bash
.ONESHELL:
.SHELLFLAGS := -eu -o pipefail -c

PACKAGE := kworcs
VERSION := $(shell python3 -c "from kworcs.__version__ import __version__; print(__version__)")
WHEEL = $(shell ls dist/*.whl | head -1)

.PHONY: clean wheelhouse bootstrap bootstrap-offline build test install create-venv install-dev

clean:
	rm -rf build dist __pycache__ */__pycache__

clean-venv:
	rm -rf .venv

create-venv:
	deactivate 2>/dev/null || true
	python3 -m venv .venv

bootstrap:
	../ws-mgmt/bootstrap/bootstrap_ci.sh

build:
	.venv/bin/python -m build

test:
	.venv/bin/pytest

install: build
	pipx install --force $(WHEEL)

