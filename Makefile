.PHONY: build test demo grafico serve assets check clean

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara1206 demo

grafico:
	./bin/ara1206 grafico assets/grafico.svg

serve:
	./bin/ara1206 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara1206 grafico /tmp/ara1206-grafico-check.svg
	diff assets/grafico.svg /tmp/ara1206-grafico-check.svg
	./bin/ara1206 demo > /dev/null
	./bin/ara1206 diagnose exemplo/queues.json > /dev/null

clean:
	rm -rf target node_modules __pycache__ tools/__pycache__ bin/.ara1206-bin
	find . -name __pycache__ -type d -prune -exec rm -rf {} + 2>/dev/null || true
