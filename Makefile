# SPDX-License-Identifier: GPL-3.0-or-later
IMG        ?= fusion-okf-check:local
BY         ?= human:chrisfusion
REPOS_ROOT ?= $(abspath ..)
RUN = docker run --rm --user $$(id -u):$$(id -g) \
	-v $(REPOS_ROOT):/src:ro -v $(CURDIR):/src/fusion-okf \
	$(IMG)

# Official OKF viewer (reference agent), pinned to a known commit.
OKF_REPO   ?= https://github.com/open-knowledge-format/open-knowledge-format.git
OKF_REF    ?= 527e81a
OKF_DIR    ?= .okf-upstream

.PHONY: image check validate index drift verify viz venv

image:
	docker build -t $(IMG) .

check: image     ## validate + index up to date + drift (CI entry point)
	$(RUN) check

validate: image
	$(RUN) validate

index: image     ## regenerate all index.md files
	$(RUN) index

drift: image     ## concepts whose repo:// sources changed after generated.at
	$(RUN) drift

verify: image    ## mark reviewed pages: make verify PAGES="platform/overview.md ..." [BY=human:<id>]
	$(RUN) verify $(PAGES) --by $(BY)

viz:             ## graph viewer of the bundle -> site/viz.html (official OKF reference agent)
	test -d $(OKF_DIR) || git clone -q $(OKF_REPO) $(OKF_DIR)
	git -C $(OKF_DIR) checkout -q $(OKF_REF)
	mkdir -p site
	docker run --rm -v $(CURDIR)/$(OKF_DIR):/okf:ro -v $(CURDIR)/bundle:/bundle:ro -v $(CURDIR)/site:/out \
		python:3.12-slim sh -c "cp -r /okf /tmp/okf && pip install -q --root-user-action=ignore --disable-pip-version-check /tmp/okf \
		&& python -m reference_agent visualize --bundle /bundle --out /out/viz.html --name fusion-platform \
		&& chown $$(id -u):$$(id -g) /out/viz.html"
	@echo "open site/viz.html"

venv:            ## optional local run without Docker: .venv/bin/python tools/okf_check.py check
	python3.12 -m venv .venv && .venv/bin/pip install -r tools/requirements.txt
