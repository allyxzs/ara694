.PHONY: build test demo grafico serve assets check clean
build:
	python3 -m compileall -q src
test:
	python3 -m unittest discover -s tests -v
demo:
	./bin/ara694 demo
grafico:
	./bin/ara694 grafico assets/grafico.svg
serve:
	./bin/ara694 serve
assets:
	python3 tools/make_assets.py
check: test
	./bin/ara694 demo > /dev/null
	./bin/ara694 gerar exemplo/rotinas.json relatorio > /dev/null
	./bin/ara694 gerar exemplo/rotinas.json ata > /dev/null
	./bin/ara694 gerar exemplo/rotinas.json followup > /dev/null
	./bin/ara694 grafico /tmp/grafico-694.svg
	diff assets/grafico.svg /tmp/grafico-694.svg
clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
