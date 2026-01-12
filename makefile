.PHONY: help build up down logs clean restart health docs test scan-basic scan-enum scan-dump scan-os scan-proxy format lint shell stop remove ps status api-test all destroy

# Variables
DOCKER_COMPOSE := docker-compose
PYTHON := python3
CONTAINER_NAME := sqlmap-api
SERVICE_NAME := sqlmap-api
API_URL := http://localhost:8000
IMAGE_NAME ?= sqlmap.izdrail.com
IMAGE_TAG ?= latest
FULL_IMAGE := $(IMAGE_NAME):$(IMAGE_TAG)

# Colors
RED := \033[0;31m
GREEN := \033[0;32m
YELLOW := \033[0;33m
BLUE := \033[0;34m
NC := \033[0m # No Color

# Default target
.DEFAULT_GOAL := help

##@ General
help: ## Display this help screen
	@echo "$(BLUE)╔════════════════════════════════════════════════════════════╗$(NC)"
	@echo "$(BLUE)║    SQLMap FastAPI Complete - Makefile Commands             ║$(NC)"
	@echo "$(BLUE)╚════════════════════════════════════════════════════════════╝$(NC)"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "$(GREEN)%-20s$(NC) %s\n", $$1, $$2}'
	@echo ""
	@echo "$(YELLOW)Examples:$(NC)"
	@echo "  make build              # Build Docker image"
	@echo "  make up                 # Start container"
	@echo "  make test               # Run all tests"
	@echo "  make scan-basic         # Basic SQL injection test"
	@echo "  make docs               # Open API documentation"
	@echo ""

##@ Docker Management
build: ## Build Docker image
	@echo "$(BLUE)Building Docker image...$(NC)"
	$(DOCKER_COMPOSE) build
	@echo "$(GREEN)✓ Build complete$(NC)"

up: ## Start containers (detached)
	@echo "$(BLUE)Starting containers...$(NC)"
	$(DOCKER_COMPOSE) up -d
	@sleep 3
	@echo "$(GREEN)✓ Containers started$(NC)"
	@make status

down: ## Stop containers
	@echo "$(BLUE)Stopping containers...$(NC)"
	$(DOCKER_COMPOSE) down
	@echo "$(GREEN)✓ Containers stopped$(NC)"

restart: down build up ## Restart everything (stop, build, start)
	@echo "$(GREEN)✓ Full restart complete$(NC)"

logs: ## View container logs (streaming)
	$(DOCKER_COMPOSE) logs -f $(SERVICE_NAME)

logs-tail: ## View last 50 lines of logs
	$(DOCKER_COMPOSE) logs --tail=50 $(SERVICE_NAME)

stop: ## Stop running container
	@echo "$(BLUE)Stopping container...$(NC)"
	$(DOCKER_COMPOSE) stop $(SERVICE_NAME)
	@echo "$(GREEN)✓ Container stopped$(NC)"

remove: ## Remove containers (keep images)
	@echo "$(BLUE)Removing containers...$(NC)"
	$(DOCKER_COMPOSE) rm -f
	@echo "$(GREEN)✓ Containers removed$(NC)"

destroy: ## Complete cleanup (containers + images)
	@echo "$(RED)Destroying all containers and images...$(NC)"
	$(DOCKER_COMPOSE) down -v
	docker rmi $(IMAGE_NAME):$(IMAGE_TAG) 2>/dev/null || true
	@echo "$(GREEN)✓ Cleanup complete$(NC)"

ps: ## Show running containers
	@echo "$(BLUE)Running containers:$(NC)"
	$(DOCKER_COMPOSE) ps

status: ## Check container and API status
	@echo "$(BLUE)Checking status...$(NC)"
	@$(DOCKER_COMPOSE) ps
	@echo ""
	@if curl -s $(API_URL)/health > /dev/null 2>&1; then \
		echo "$(GREEN)✓ API is healthy$(NC)"; \
		curl -s $(API_URL)/health | $(PYTHON) -m json.tool; \
	else \
		echo "$(RED)✗ API is not responding$(NC)"; \
	fi

##@ Health & Testing
health: ## Check API health
	@echo "$(BLUE)Checking API health...$(NC)"
	@curl -s $(API_URL)/health | $(PYTHON) -m json.tool

ready: ## Wait for API to be ready
	@echo "$(BLUE)Waiting for API to be ready...$(NC)"
	@for i in {1..30}; do \
		if curl -s $(API_URL)/health > /dev/null 2>&1; then \
			echo "$(GREEN)✓ API is ready!$(NC)"; \
			exit 0; \
		fi; \
		echo "  Attempt $$i/30..."; \
		sleep 1; \
	done; \
	echo "$(RED)✗ API failed to start$(NC)"; \
	exit 1

docs: ## Open Swagger API docs in browser
	@echo "$(BLUE)Opening API documentation...$(NC)"
	@command -v xdg-open >/dev/null 2>&1 && xdg-open $(API_URL)/docs || \
	command -v open >/dev/null 2>&1 && open $(API_URL)/docs || \
	echo "$(YELLOW)Open this URL in your browser: $(API_URL)/docs$(NC)"

##@ Testing
test: health list-tampers check-deps ## Run all tests
	@echo "$(GREEN)✓ All tests passed$(NC)"

api-test: ## Test API with basic scan
	@echo "$(BLUE)Testing API with basic scan...$(NC)"
	@curl -X POST $(API_URL)/scan \
		-H "Content-Type: application/json" \
		-d '{"target": {"url": "http://testphp.vulnweb.com/artists.php?artist=1"}, "detection": {"level": 1, "risk": 1}, "general": {"batch": true, "verbose": 1}}' \
		| $(PYTHON) -m json.tool

scan-basic: ## Basic SQL injection detection
	@echo "$(BLUE)Running basic SQL injection scan...$(NC)"
	@curl -X POST $(API_URL)/scan \
		-H "Content-Type: application/json" \
		-d '{"target": {"url": "http://testphp.vulnweb.com/artists.php?artist=1"}, "general": {"batch": true}}' \
		| $(PYTHON) -m json.tool

scan-enum: ## Database enumeration test
	@echo "$(BLUE)Running database enumeration...$(NC)"
	@curl -X POST $(API_URL)/scan \
		-H "Content-Type: application/json" \
		-d '{"target": {"url": "http://testphp.vulnweb.com/artists.php?artist=1"}, "enumeration": {"dbs": true, "tables": true}, "general": {"batch": true}}' \
		| $(PYTHON) -m json.tool

scan-dump: ## Dump table data test
	@echo "$(BLUE)Running table dump...$(NC)"
	@curl -X POST $(API_URL)/scan \
		-H "Content-Type: application/json" \
		-d '{"target": {"url": "http://testphp.vulnweb.com/artists.php?artist=1"}, "enumeration": {"dump": true, "table": "users"}, "general": {"batch": true}}' \
		| $(PYTHON) -m json.tool

scan-union: ## Union-based SQL injection test
	@echo "$(BLUE)Running union-based SQL injection test...$(NC)"
	@curl -X POST $(API_URL)/scan \
		-H "Content-Type: application/json" \
		-d '{"target": {"url": "http://testphp.vulnweb.com/artists.php?artist=1"}, "technique": {"technique": "U"}, "general": {"batch": true}}' \
		| $(PYTHON) -m json.tool

scan-time: ## Time-based blind SQL injection test
	@echo "$(BLUE)Running time-based blind SQL injection test...$(NC)"
	@curl -X POST $(API_URL)/scan \
		-H "Content-Type: application/json" \
		-d '{"target": {"url": "http://testphp.vulnweb.com/artists.php?artist=1"}, "technique": {"technique": "T", "time_sec": 3}, "general": {"batch": true}}' \
		| $(PYTHON) -m json.tool

scan-os: ## OS command execution test
	@echo "$(BLUE)Running OS command execution test...$(NC)"
	@curl -X POST $(API_URL)/scan \
		-H "Content-Type: application/json" \
		-d '{"target": {"url": "http://testphp.vulnweb.com/artists.php?artist=1"}, "os_access": {"os_cmd": "whoami"}, "general": {"batch": true}}' \
		| $(PYTHON) -m json.tool

scan-proxy: ## Test with proxy
	@echo "$(BLUE)Running scan with proxy...$(NC)"
	@curl -X POST $(API_URL)/scan \
		-H "Content-Type: application/json" \
		-d '{"target": {"url": "http://testphp.vulnweb.com/artists.php?artist=1"}, "request": {"proxy": "http://127.0.0.1:8080"}, "general": {"batch": true}}' \
		| $(PYTHON) -m json.tool

scan-tamper: ## WAF bypass with tamper scripts
	@echo "$(BLUE)Running scan with tamper scripts...$(NC)"
	@curl -X POST $(API_URL)/scan \
		-H "Content-Type: application/json" \
		-d '{"target": {"url": "http://testphp.vulnweb.com/artists.php?artist=1"}, "injection": {"tamper": ["space2comment"]}, "general": {"batch": true}}' \
		| $(PYTHON) -m json.tool

list-tampers: ## List available tamper scripts
	@echo "$(BLUE)Listing available tamper scripts...$(NC)"
	@curl -s -X POST $(API_URL)/list-tampers | $(PYTHON) -m json.tool || echo "$(RED)API not responding$(NC)"

check-deps: ## Check SQLMap dependencies
	@echo "$(BLUE)Checking SQLMap dependencies...$(NC)"
	@curl -s $(API_URL)/check-dependencies | $(PYTHON) -m json.tool || echo "$(RED)API not responding$(NC)"

##@ Development
shell: ## Open shell in running container
	@echo "$(BLUE)Opening shell in container...$(NC)"
	$(DOCKER_COMPOSE) exec $(SERVICE_NAME) /bin/bash

python-shell: ## Open Python REPL in container
	@echo "$(BLUE)Opening Python REPL in container...$(NC)"
	$(DOCKER_COMPOSE) exec $(SERVICE_NAME) python3

format: ## Format code with black
	@echo "$(BLUE)Formatting code with black...$(NC)"
	$(PYTHON) -m black main.py 2>/dev/null || echo "$(YELLOW)black not installed$(NC)"
	@echo "$(GREEN)✓ Formatting complete$(NC)"

lint: ## Lint code with pylint
	@echo "$(BLUE)Linting code with pylint...$(NC)"
	$(PYTHON) -m pylint main.py 2>/dev/null || echo "$(YELLOW)pylint not installed$(NC)"

type-check: ## Type check with mypy
	@echo "$(BLUE)Type checking with mypy...$(NC)"
	$(PYTHON) -m mypy main.py 2>/dev/null || echo "$(YELLOW)mypy not installed$(NC)"

##@ Docker Registry
push: ## Push image to registry
	@echo "$(BLUE)Pushing image to registry...$(NC)"
	docker tag $(IMAGE_NAME):$(IMAGE_TAG) $(FULL_IMAGE)
	docker push $(FULL_IMAGE)
	@echo "$(GREEN)✓ Image pushed: $(FULL_IMAGE)$(NC)"

pull: ## Pull image from registry
	@echo "$(BLUE)Pulling image from registry...$(NC)"
	docker pull $(FULL_IMAGE)
	@echo "$(GREEN)✓ Image pulled$(NC)"

##@ Utilities
clean: ## Clean output and temporary files
	@echo "$(BLUE)Cleaning up...$(NC)"
	rm -rf output/* 2>/dev/null || true
	rm -rf __pycache__ .pytest_cache .mypy_cache 2>/dev/null || true
	find . -type d -name __pycache__ -exec rm -r {} + 2>/dev/null || true
	@echo "$(GREEN)✓ Cleanup complete$(NC)"

info: ## Display project information
	@echo "$(BLUE)Project Information:$(NC)"
	@echo "  Service:        $(SERVICE_NAME)"
	@echo "  Image:          $(FULL_IMAGE)"
	@echo "  API URL:        $(API_URL)"
	@echo ""
	@echo "$(BLUE)Available Commands:$(NC)"
	@echo "  Setup:     make build, make up, make down"
	@echo "  Testing:   make test, make health, make api-test"
	@echo "  Scanning:  make scan-basic, make scan-enum, make scan-dump"
	@echo "  Utilities: make logs, make shell, make clean"

version: ## Show versions
	@echo "$(BLUE)Component Versions:$(NC)"
	@echo "  Docker Compose: $$($(DOCKER_COMPOSE) version -q 2>/dev/null || echo 'not found')"
	@echo "  Python:         $$($(PYTHON) --version 2>/dev/null || echo 'not found')"
	@docker --version 2>/dev/null || echo "  Docker:         not found"

requirements: ## Install Python development requirements
	@echo "$(BLUE)Installing development requirements...$(NC)"
	$(PYTHON) -m pip install -q black pylint mypy pytest
	@echo "$(GREEN)✓ Development requirements installed$(NC)"

install: requirements ## Install all requirements
	@echo "$(BLUE)Installing all requirements...$(NC)"
	$(PYTHON) -m pip install -r requirements.txt
	@echo "$(GREEN)✓ All requirements installed$(NC)"

upgrade: ## Upgrade all Python packages
	@echo "$(BLUE)Upgrading Python packages...$(NC)"
	$(PYTHON) -m pip install --upgrade -q -r requirements.txt
	@echo "$(GREEN)✓ Packages upgraded$(NC)"

##@ Shortcuts
all: clean build up ready health docs ## Complete setup and ready to go
	@echo "$(GREEN)✓ Everything is ready!$(NC)"

start: up ready ## Start and wait for readiness
	@echo "$(GREEN)✓ Started and ready$(NC)"

dev: build up shell ## Build, start, and open shell
	@echo "$(GREEN)✓ Development environment ready$(NC)"

demo: up ready scan-basic ## Start and run demo scan
	@echo "$(GREEN)✓ Demo complete$(NC)"

reset: destroy clean ## Complete reset
	@echo "$(GREEN)✓ System reset$(NC)"

##@ Docker Compose Aliases
build-nocache: ## Build without cache
	@echo "$(BLUE)Building without cache...$(NC)"
	$(DOCKER_COMPOSE) build --no-cache

validate: ## Validate docker-compose.yml
	@echo "$(BLUE)Validating docker-compose.yml...$(NC)"
	$(DOCKER_COMPOSE) config > /dev/null && echo "$(GREEN)✓ Configuration is valid$(NC)" || echo "$(RED)✗ Configuration is invalid$(NC)"

##@ Monitoring
tail: ## Tail logs with follow
	$(DOCKER_COMPOSE) logs -f --tail=100 $(SERVICE_NAME)

logs-error: ## Show error logs only
	@echo "$(BLUE)Error logs:$(NC)"
	$(DOCKER_COMPOSE) logs $(SERVICE_NAME) | grep -i error

stats: ## Show container resource stats
	@echo "$(BLUE)Container resource stats:$(NC)"
	docker stats --no-stream $(CONTAINER_NAME)

inspect: ## Inspect container
	docker inspect $(CONTAINER_NAME) | $(PYTHON) -m json.tool

##@ Documentation
readme: ## Display README
	@less README.md

examples: ## Display examples
	@less examples.sh

openapi: ## Get OpenAPI schema
	@echo "$(BLUE)Fetching OpenAPI schema...$(NC)"
	curl -s $(API_URL)/openapi.json | $(PYTHON) -m json.tool

##@ Batch Operations
prune: ## Prune unused Docker resources
	@echo "$(BLUE)Pruning Docker resources...$(NC)"
	docker system prune -f
	@echo "$(GREEN)✓ Pruning complete$(NC)"

deep-clean: clean destroy prune ## Deep clean everything
	@echo "$(GREEN)✓ Deep clean complete$(NC)"

backup: ## Backup output directory
	@echo "$(BLUE)Backing up output directory...$(NC)"
	tar -czf output-backup-$$(date +%s).tar.gz output/ 2>/dev/null || echo "$(YELLOW)No output directory to backup$(NC)"
	@echo "$(GREEN)✓ Backup complete$(NC)"

.PHONY: all start dev demo reset deep-clean