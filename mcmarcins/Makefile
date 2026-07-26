PORT ?= 20617
PID_FILE := streamlit.pid
PORT_FILE := streamlit.port
LOG_FILE := logs/streamlit.log

REMOTE_HOST ?= frog@frog03.mikr.us
REMOTE_PORT ?= 10617
REMOTE_DIR ?= /home/frog/mcmarcins

.PHONY: help upload install run start stop restart prune logs

help:
	@echo "McMarcin's make targets:"
	@echo "  make upload              - rsync project to mikr.us (run locally)"
	@echo "  make install             - poetry install (on VM or locally)"
	@echo "  make run PORT=20617       - run Streamlit in the foreground (local)"
	@echo "  make start PORT=20617     - start Streamlit daemon in background"
	@echo "  make stop                - stop background Streamlit"
	@echo "  make restart PORT=20617   - stop + start"
	@echo "  make prune               - delete SQLite DB (orders reset)"
	@echo "  make logs                - tail daemon log"

upload:
	rsync -avz \
		--exclude='.venv' \
		--exclude='.ruff_cache' \
		--exclude='data/' \
		--exclude='__pycache__' \
		--exclude='.DS_Store' \
		--exclude='*.pid' \
		--exclude='*.port' \
		--exclude='logs/' \
		-e "ssh -p $(REMOTE_PORT)" \
		./ $(REMOTE_HOST):$(REMOTE_DIR)/

install:
	poetry install

run:
	poetry run streamlit run streamlit_app.py --server.port $(PORT)

start:
	mkdir -p logs
	nohup poetry run streamlit run streamlit_app.py \
		--server.port $(PORT) \
		--server.address 0.0.0.0 \
		--server.headless true \
		>> $(LOG_FILE) 2>&1 & echo $$! > $(PID_FILE)
	@echo $(PORT) > $(PORT_FILE)
	@echo "Started PID $$(cat $(PID_FILE)) (port $(PORT))"
	@echo "Safe to disconnect SSH."

stop:
	@if [ -f $(PID_FILE) ]; then \
		kill $$(cat $(PID_FILE)) 2>/dev/null || true; \
		rm -f $(PID_FILE); \
		echo "Stopped."; \
	else \
		STOP_PORT="$(PORT)"; \
		if [ -f $(PORT_FILE) ]; then STOP_PORT=$$(cat $(PORT_FILE)); fi; \
		echo "No $(PID_FILE); trying port $$STOP_PORT..."; \
		fuser -k $$STOP_PORT/tcp 2>/dev/null || true; \
	fi
	@rm -f $(PORT_FILE)

restart: stop start

prune:
	rm -f data/orders.db
	@echo "Database pruned. Run 'make restart' if the app is running."

logs:
	tail -f $(LOG_FILE)
