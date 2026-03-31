.PHONY: deb clean run

deb:
	dpkg-buildpackage -us -uc -b

clean:
	rm -rf debian/linux-perf-tui debian/*.log debian/*.substvars debian/.debhelper

run:
	python3 linux_perf_tui.py
