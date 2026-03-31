.PHONY: deb clean run

deb:
	dpkg-buildpackage -us -uc -b

clean:
	dh clean
	rm -rf debian/linux-perf-tui debian/*.log debian/*.substvars

run:
	python3 linux_perf_tui.py
