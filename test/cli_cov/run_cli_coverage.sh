#!/bin/bash

set -e
rm -f .coverage*

coverage run --parallel-mode -m vt.cli load_schedule test
coverage run --parallel-mode -m vt.cli select_task 1

coverage run --parallel-mode -m vt.cli start_selected
coverage run --parallel-mode -m vt.cli end_timebox

coverage run --parallel-mode -m vt.cli start_selected
coverage run --parallel-mode -m vt.cli end_and_start_selected

coverage run --parallel-mode -m vt.cli absent
coverage run --parallel-mode -m vt.cli resume

coverage run --parallel-mode -m vt.cli expire

coverage run --parallel-mode -m vt.cli end_current_task

coverage combine
coverage report -m