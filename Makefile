.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara978 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara978 demo

grafico:
	./bin/ara978 grafico assets/grafico.svg

serve:
	./bin/ara978 serve

assets:
	python3 tools/make_assets.py
	./bin/ara978 grafico assets/grafico.svg

check: test
	./bin/ara978 grafico /tmp/ara978-grafico-check.svg
	diff assets/grafico.svg /tmp/ara978-grafico-check.svg
	./bin/ara978 demo > /dev/null
	./bin/ara978 simular exemplo/pulso.json > /dev/null

clean:
	find . -name __pycache__ -type d -exec rm -rf {} +
