# immutable-code

Linux file immutability tools — `chattr` and `chmod` command reference, integrated into a terminal UI launcher.

## Immutability Commands

### chattr (filesystem-level, strongest protection)

```bash
# Make a file immutable — blocks all changes, even by root
chattr +i <file>

# Remove the immutable flag
chattr -i <file>

# List file attributes (look for 'i' flag in output)
lsattr <file>
```

> `chattr +i` operates at the ext2/ext3/ext4 filesystem level. Even `root` cannot modify, delete, or rename the file without first removing the flag.

### chmod (permission-level protection)

```bash
# Read-only for owner, group, and others
chmod 444 <file>

# Remove write permission for all users
chmod a-w <file>

# Remove all permissions (no read/write/execute for anyone)
chmod 000 <file>
```

### Difference

| Method | Level | Root bypass? |
|---|---|---|
| `chattr +i` | Filesystem attribute | No — must `chattr -i` first |
| `chmod 444` | Permission bits | Yes — root ignores permission bits |

Use `chattr +i` when you need true immutability. Use `chmod` for standard access control.

## TUI Launcher

`linux_perf_tui.py` is an interactive terminal UI that lets you browse and launch Linux performance and security tools including the above immutability commands.

### Requirements

```bash
sudo apt install python3 e2fsprogs
```

### Run

```bash
python3 linux_perf_tui.py
```

### Controls

| Key | Action |
|---|---|
| `↑↓` | Navigate tools |
| `Enter` | Run selected tool |
| `i` | Toggle info panel |
| `q` | Quit |
