IMAGE_NAME ?= taskflow-app
CONTAINER_NAME ?= taskflow-app
VOLUME_NAME ?= taskflow_data
PORT ?= 8000

.PHONY: build run stop clean logs test compose-up

build:
	docker build -t $(IMAGE_NAME):latest .

run:
	docker run -d \
		--name $(CONTAINER_NAME) \
		--restart unless-stopped \
		-p $(PORT):8000 \
		-e PORT=8000 \
		-e DB_PATH=/app/data/taskflow.db \
		-v $(VOLUME_NAME):/app/data \
		$(IMAGE_NAME):latest

stop:
	-docker stop $(CONTAINER_NAME)
	-docker rm $(CONTAINER_NAME)

clean: stop
	-docker rmi $(IMAGE_NAME):latest
	-docker compose down --rmi local

logs:
	docker logs -f $(CONTAINER_NAME)

test: build
	docker run --rm -e DB_PATH=/tmp/test.db $(IMAGE_NAME):latest pytest -v

compose-up:
	docker compose up -d --build
