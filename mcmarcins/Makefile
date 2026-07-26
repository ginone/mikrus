PORT ?= 8501
PID_FILE := streamlit.pid
TUNNEL_PID_FILE := cloudflared.pid
PORT_FILE := streamlit.port
LOG_FILE := logs/streamlit.log
TUNNEL_NAME ?= mcmarcins

REMOTE_HOST ?= frog@frog03.mikr.us
REMOTE_PORT ?= 10617
REMOTE_DIR ?= /home/frog/mcmarcins

.PHONY: help upload install run start stop restart prune logs

help:
	@echo "McMarcin's make targets:"
	@echo "  make upload              - rsync project to mikr.us (run locally)"
	@echo "  make install             - poetry install (on VM or locally)"
	@echo "  make run PORT=8501       - run Streamlit in the foreground (local)"
	@echo "  make start PORT=8501     - start Streamlit + cloudflared tunnel"
	@echo "  make stop                - stop Streamlit + cloudflared tunnel"
	@echo "  make restart PORT=8501   - stop + start"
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
	nohup cloudflared tunnel run $(TUNNEL_NAME) > /dev/null 2>&1 & echo $$! > $(TUNNEL_PID_FILE)
	@echo $(PORT) > $(PORT_FILE)
	@echo "Started Streamlit PID $$(cat $(PID_FILE)) (port $(PORT))"
	@echo "Started cloudflared PID $$(cat $(TUNNEL_PID_FILE)) (tunnel $(TUNNEL_NAME))"
	@echo "Safe to disconnect SSH."

stop:
	@if [ -f $(PID_FILE) ]; then \
		kill $$(cat $(PID_FILE)) 2>/dev/null || true; \
		rm -f $(PID_FILE); \
		echo "Stopped Streamlit."; \
	else \
		STOP_PORT="$(PORT)"; \
		if [ -f $(PORT_FILE) ]; then STOP_PORT=$$(cat $(PORT_FILE)); fi; \
		echo "No $(PID_FILE); trying port $$STOP_PORT..."; \
		fuser -k $$STOP_PORT/tcp 2>/dev/null || true; \
	fi
	@if [ -f $(TUNNEL_PID_FILE) ]; then \
		kill $$(cat $(TUNNEL_PID_FILE)) 2>/dev/null || true; \
		rm -f $(TUNNEL_PID_FILE); \
		echo "Stopped cloudflared."; \
	else \
		echo "No $(TUNNEL_PID_FILE); trying pkill cloudflared..."; \
		pkill -f "cloudflared tunnel run $(TUNNEL_NAME)" 2>/dev/null || true; \
	fi
	@rm -f $(PORT_FILE)

restart: stop start

prune:
	rm -f data/orders.db
	@echo "Database pruned. Run 'make restart' if the app is running."

logs:
	tail -f $(LOG_FILE)
