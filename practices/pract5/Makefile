PYTHON ?= python3
.PHONY: test demo
# Python needs no compilation step.
test:
	$(PYTHON) -m unittest discover -s tests -v
demo:
	$(PYTHON) demo.py 1
	$(PYTHON) demo.py 2
	$(PYTHON) demo.py 3
