.PHONY: check audio serve archive
check:
	python3 tools/check_repo.py
	python3 tools/run_native.py
	node --check demo/app.js
audio:
	python3 tools/run_native.py --render
	python3 tools/test_audio.py
serve:
	python3 -m http.server 8000 --bind 127.0.0.1
archive:
	python3 tools/check_repo.py
	python3 tools/package.py
