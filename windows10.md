## Windows 10 Immutability Hierarchy (Rootless Context)

| Method | Level | Admin/SYSTEM Can Undo? | Notes |
|--------|-------|------------------------|-------|
| `attrib +R` (read-only flag) | User | Yes | Trivially bypassed; any process with write access can clear it |
| NTFS Deny ACL (`icacls`) | User/Admin | Yes | Admin can take ownership (`takeown`) and reset ACLs |
| AppLocker | Admin | Yes | Admin can disable or modify policies directly |
| Volume Shadow Copy (VSS) | Admin | Yes | Admin can delete shadow copies with `vssadmin delete shadows` |
| WDAC / Code Integrity Policy (unsigned) | Kernel | Yes (with effort) | Admin can deploy a new unsigned policy to override |
| WDAC (UEFI-locked / signed policy) | Kernel/Firmware | No (from OS) | Policy locked in firmware; requires physical UEFI access to clear |
| Virtualization Based Security (VBS/HVCI) | Hypervisor | No (from OS) | Hypervisor enforces memory/code integrity; kernel cannot self-modify |
| Credential Guard | Hypervisor | No (from OS) | Secrets isolated in VSM; SYSTEM cannot read directly |
| Secure Boot (UEFI) | Firmware | No (from OS) | Bootloader chain verified by firmware; OS-level admin has no leverage |
| TPM-sealed state | Hardware | No | Policy bound to hardware PCR values; clearing requires physical presence or TPM reset |
| Read-only physical media / write-protected drive | Physical | No | Hardware-enforced; software has no write path |
