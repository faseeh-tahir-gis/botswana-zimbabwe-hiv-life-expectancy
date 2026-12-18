.PHONY: setup data test charts maps all
PY ?= python3
export PYTHONPATH := src
setup:  ; $(PY) -m pip install -r requirements.txt
data:   ; $(PY) -m geo317            # workbook -> data/processed/*.csv
test:   ; $(PY) -m pytest -q         # recompute headline numbers, compare with workbook audit
charts: ; $(PY) -m geo317.charts
maps:   ; $(PY) -m geo317.maps       # downloads Natural Earth 1:10m on first run (needs internet)
all: data test charts maps
