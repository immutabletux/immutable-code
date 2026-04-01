#!/usr/bin/env python3
"""
Linux Performance TUI - Interactive performance tool launcher
"""

import curses
import subprocess
import shutil
import sys

TOOLS = [
    ("ltrace",     "System Libraries",       "Traces library calls made by a process",
     "ltrace -p {pid}"),
    ("strace",     "System Call Interface",  "Traces system calls and signals",
     "strace -p {pid}"),
    ("lsof",       "VFS",                    "Lists open files and the processes using them",
     "lsof"),
    ("ext4dist",   "File System",            "Shows ext4 operation latency distribution (BCC/eBPF)",
     "ext4dist"),
    ("mdflush",    "Volume Manager",         "Traces md flush requests",
     "mdflush"),
    ("iostat",     "Block Device",           "Reports CPU and I/O statistics for block devices",
     "iostat -xz 1"),
    ("hardirqs",   "Device Driver",          "Summarizes hard IRQ (interrupt) event time (BCC/eBPF)",
     "hardirqs"),
    ("ss",         "Sockets",               "Dumps socket statistics",
     "ss -s"),
    ("tcplife",    "TCP/UDP",               "Traces TCP session lifespans with connection details (BCC/eBPF)",
     "tcplife"),
    ("nstat",      "IP",                    "Network statistics tool, similar to netstat -s",
     "nstat"),
    ("tcpdump",    "Net Device",            "Dumps traffic on a network interface",
     "tcpdump -i any -n"),
    ("mpstat",     "Scheduler",             "Reports CPU usage per processor",
     "mpstat -P ALL 1"),
    ("vmstat",     "Virtual Memory",        "Reports virtual memory, processes, and CPU stats",
     "vmstat 1"),
    ("biosnoop",   "I/O Bridge",            "Traces block device I/O with PID and latency (BCC/eBPF)",
     "biosnoop"),
    ("biosnoop",   "Disk",                  "Per-I/O block device latency tracing (BCC/eBPF)",
     "biosnoop -Q"),
    ("nicstat",    "Network Controller",    "Prints network interface throughput and utilisation",
     "nicstat 1"),
    ("nstat",      "Port",                  "Shows per-port network counter statistics",
     "nstat -az"),
    ("turbostat",  "CPU",                   "Reports CPU frequency, power, and C-state usage",
     "turbostat"),
    ("numastat",   "DRAM",                  "Shows NUMA memory allocation statistics per node",
     "numastat"),
    ("chattr",     "VFS",                    "Make file immutable: prevents modification, deletion, or renaming even by root",
     "chattr +i {file}"),
    ("chattr",     "VFS",                    "Remove immutable flag from file to allow modifications again",
     "chattr -i {file}"),
    ("lsattr",     "VFS",                    "List file attributes, shows immutable (+i) and other flags",
     "lsattr {file}"),
    ("chmod",      "VFS",                    "Make file read-only for owner, group, and others (immutable permissions)",
     "chmod 444 {file}"),
    ("chmod",      "VFS",                    "Remove all write permissions from file for all users",
     "chmod a-w {file}"),
    ("chmod",      "VFS",                    "Remove all permissions from file (no read/write/execute for anyone)",
     "chmod 000 {file}"),
    ("blockdev",   "Block Device",           "Set block device hardware read-only: kernel enforces, survives chattr/chmod",
     "blockdev --setro /dev/sdX"),
    ("blockdev",   "Block Device",           "Verify block device is read-only (returns 1 if ro, 0 if rw)",
     "blockdev --getro /dev/sdX"),
    ("hdparm",     "Device Driver",          "Set ATA drive hardware write-protect via kernel flag (requires reboot to undo)",
     "hdparm -r1 /dev/sdX"),
    ("veritysetup","Block Device",           "Set up dm-verity hash tree: cryptographic read-only verification, unrevocable at runtime",
     "veritysetup format /dev/sdX /dev/sdY"),
    ("veritysetup","Block Device",           "Open dm-verity device: any write or tampering causes I/O error at kernel level",
     "veritysetup open /dev/sdX name /dev/sdY <roothash>"),
    ("tune2fs",    "File System",            "Set ext4 filesystem read-only compat flag: mounts ro even if mounted rw",
     "tune2fs -O read-only /dev/sdX"),
]

BANNER = " Linux Performance TUI "
FOOTER = " [↑↓] Navigate  [Enter] Run  [i] Info  [q] Quit "

COL_W_TOOL  = 12
COL_W_LAYER = 26


def check_tool(name):
    return shutil.which(name) is not None


def draw_border(win, title=""):
    win.box()
    if title:
        h, w = win.getmaxyx()
        x = max(2, (w - len(title)) // 2)
        win.addstr(0, x, title, curses.A_BOLD)


def draw_left(win, tools, selected, scroll_offset):
    h, w = win.getmaxyx()
    win.erase()
    draw_border(win, " Tools ")

    header = f" {'Tool':<{COL_W_TOOL}} {'Layer':<{COL_W_LAYER}}"
    win.addstr(1, 1, header[:w-2], curses.A_UNDERLINE | curses.A_BOLD)

    visible = h - 3
    for i in range(visible):
        idx = i + scroll_offset
        if idx >= len(tools):
            break
        tool, layer, _, _ = tools[idx]
        avail = check_tool(tool)
        status = "●" if avail else "○"
        line = f" {status} {tool:<{COL_W_TOOL-2}} {layer:<{COL_W_LAYER}}"
        y = i + 2

        if idx == selected:
            attr = curses.color_pair(1) | curses.A_BOLD
        elif not avail:
            attr = curses.color_pair(3)
        else:
            attr = curses.color_pair(2)

        win.addstr(y, 1, line[:w-2], attr)

    win.refresh()


def draw_right(win, tool_entry, show_info):
    h, w = win.getmaxyx()
    win.erase()
    tool, layer, desc, cmd = tool_entry
    avail = check_tool(tool)

    draw_border(win, f" {tool} ")

    win.addstr(2, 2, "Layer:   ", curses.A_BOLD)
    win.addstr(2, 11, layer, curses.color_pair(2))

    win.addstr(3, 2, "Status:  ", curses.A_BOLD)
    if avail:
        win.addstr(3, 11, "installed ●", curses.color_pair(2))
    else:
        win.addstr(3, 11, "not found ○", curses.color_pair(3))

    win.addstr(5, 2, "About:", curses.A_BOLD)
    # word-wrap description
    words = desc.split()
    line, lines = "", []
    for word in words:
        if len(line) + len(word) + 1 <= w - 5:
            line = (line + " " + word).lstrip()
        else:
            lines.append(line)
            line = word
    lines.append(line)
    for j, l in enumerate(lines):
        if 6 + j >= h - 4:
            break
        win.addstr(6 + j, 4, l)

    cmd_y = 6 + len(lines) + 1
    if cmd_y < h - 3:
        win.addstr(cmd_y, 2, "Command:", curses.A_BOLD)
        if cmd_y + 1 < h - 2:
            win.addstr(cmd_y + 1, 4, cmd[:w-6], curses.color_pair(4))

    if not avail:
        install_y = cmd_y + 3
        if install_y < h - 2:
            win.addstr(install_y, 2, "Install:", curses.A_BOLD)
            pkg = "bpfcc-tools" if tool in ("ext4dist","hardirqs","tcplife","biosnoop") else tool
            hint = f"sudo apt install {pkg}"
            if install_y + 1 < h - 2:
                win.addstr(install_y + 1, 4, hint[:w-6], curses.color_pair(3))

    win.refresh()


def run_tool(stdscr, tool, cmd):
    curses.endwin()
    if not check_tool(tool):
        print(f"\n[!] '{tool}' is not installed.")
        print(f"    Try: sudo apt install {tool}")
        input("\nPress Enter to return...")
        curses.doupdate()
        return
    real_cmd = cmd.split()[0]
    args = cmd.split()[1:] if len(cmd.split()) > 1 else []
    try:
        print(f"\n[+] Running: {cmd}")
        print("    Press Ctrl+C to stop\n")
        subprocess.run([real_cmd] + args)
    except KeyboardInterrupt:
        pass
    except FileNotFoundError:
        print(f"[!] Command not found: {real_cmd}")
    input("\nPress Enter to return to TUI...")
    curses.doupdate()


def main(stdscr):
    curses.curs_set(0)
    curses.start_color()
    curses.use_default_colors()
    curses.init_pair(1, curses.COLOR_BLACK, curses.COLOR_CYAN)   # selected
    curses.init_pair(2, curses.COLOR_GREEN,  -1)                  # available
    curses.init_pair(3, curses.COLOR_RED,    -1)                  # missing
    curses.init_pair(4, curses.COLOR_YELLOW, -1)                  # command

    selected = 0
    scroll_offset = 0
    show_info = False

    while True:
        sh, sw = stdscr.getmaxyx()

        # Layout
        left_w  = COL_W_TOOL + COL_W_LAYER + 6
        right_w = max(10, sw - left_w - 1)
        height  = sh - 2

        # Banner
        stdscr.erase()
        banner_x = max(0, (sw - len(BANNER)) // 2)
        stdscr.addstr(0, banner_x, BANNER, curses.A_BOLD | curses.color_pair(1))
        footer_x = max(0, (sw - len(FOOTER)) // 2)
        stdscr.addstr(sh - 1, footer_x, FOOTER[:sw], curses.A_DIM)
        stdscr.refresh()

        left_win  = curses.newwin(height, left_w,  1, 0)
        right_win = curses.newwin(height, right_w, 1, left_w + 1)

        visible = height - 3
        if selected < scroll_offset:
            scroll_offset = selected
        elif selected >= scroll_offset + visible:
            scroll_offset = selected - visible + 1

        draw_left(left_win, TOOLS, selected, scroll_offset)
        draw_right(right_win, TOOLS[selected], show_info)

        key = stdscr.getch()

        if key in (ord('q'), ord('Q'), 27):
            break
        elif key == curses.KEY_UP and selected > 0:
            selected -= 1
        elif key == curses.KEY_DOWN and selected < len(TOOLS) - 1:
            selected += 1
        elif key == curses.KEY_HOME:
            selected = 0
        elif key == curses.KEY_END:
            selected = len(TOOLS) - 1
        elif key in (curses.KEY_ENTER, 10, 13):
            tool, layer, desc, cmd = TOOLS[selected]
            run_tool(stdscr, tool, cmd)
        elif key in (ord('i'), ord('I')):
            show_info = not show_info


def entry():
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        pass
    print("Goodbye.")


if __name__ == "__main__":
    entry()
