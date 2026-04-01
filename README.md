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

### blockdev / hdparm (block device-level, stronger than chattr)

```bash
# Set entire block device read-only at kernel level
blockdev --setro /dev/sdX

# Verify read-only state (returns 1=ro, 0=rw)
blockdev --getro /dev/sdX

# ATA hardware write-protect flag (requires reboot to undo)
hdparm -r1 /dev/sdX
```

### dm-verity / veritysetup (cryptographic, truly unrevocable at runtime)

```bash
# Build cryptographic hash tree over a block device
veritysetup format /dev/sdX /dev/sdY

# Open as verified device — any write or tamper causes I/O error
veritysetup open /dev/sdX name /dev/sdY <roothash>
```

> Once a dm-verity device is opened, the kernel rejects any block that does not match the hash tree. No running process — including root — can modify it without crashing I/O.

### tune2fs (filesystem flag, survives remount)

```bash
# Set ext4 read-only compat flag
tune2fs -O read-only /dev/sdX
```

## Immutability Hierarchy

| Method | Level | Root can undo? | Notes |
|---|---|---|---|
| `chmod 444` | Permission bits | Yes | Root bypasses permission checks |
| `chattr +i` | Filesystem attribute | Yes (needs `chattr -i`) | Requires CAP_LINUX_IMMUTABLE |
| `blockdev --setro` | Kernel block layer | Only after unmount | Enforced by kernel I/O path |
| `hdparm -r1` | ATA hardware flag | Requires reboot | Hardware-assisted |
| `tune2fs -O read-only` | Filesystem superblock | Only offline | Survives remount attempts |
| `dm-verity` | Cryptographic hash tree | No (at runtime) | Used in Android Verified Boot, ChromeOS |

True unrevocable immutability at runtime = **dm-verity**. For physical unrevocability = WORM drives or hardware write-protect switches.

## TUI Launcher

`linux_perf_tui.py` is an interactive terminal UI that lets you browse and launch Linux performance and security tools including the above immutability commands.

### Requirements

```bash
sudo apt install python3 e2fsprogs

