## Windows 10 Immutability Hierarchy (Rootless Context)

| Method | Level | Admin/SYSTEM Can Undo? | Command Lines | Notes |
|--------|-------|------------------------|---------------|-------|
| `attrib +R` (read-only flag) | User | Yes | **Set:** `attrib +R +S C:\path\file.exe`<br>**Undo:** `attrib -R -S C:\path\file.exe` | Trivially bypassed; any process with write access can clear it |
| NTFS Deny ACL (`icacls`) | User/Admin | Yes | **Set:** `icacls C:\path /deny Everyone:(W,D,DC)`<br>**Undo:** `takeown /f C:\path` then `icacls C:\path /reset` | Admin can take ownership and reset ACLs |
| AppLocker | Admin | Yes | **Enable svc:** `Set-Service AppIDSvc -StartupType Automatic; Start-Service AppIDSvc`<br>**Policy:** `Set-AppLockerPolicy -XMLPolicy policy.xml`<br>**Undo:** `Set-AppLockerPolicy -XMLPolicy empty.xml` | Admin can disable or modify policies directly |
| Volume Shadow Copy (VSS) | Admin | Yes | **Create:** `vssadmin create shadow /for=C:`<br>**List:** `vssadmin list shadows`<br>**Undo:** `vssadmin delete shadows /all /quiet` | Admin can delete all shadow copies |
| WDAC / Code Integrity Policy (unsigned) | Kernel | Yes (with effort) | **Compile:** `ConvertFrom-CIPolicy policy.xml C:\Windows\System32\CodeIntegrity\SIPolicy.p7b`<br>**Audit mode:** `Set-RuleOption -FilePath policy.xml -Option 3`<br>**Undo:** delete `SIPolicy.p7b` and reboot | Admin can deploy a new unsigned policy to override |
| WDAC (UEFI-locked / signed policy) | Kernel/Firmware | No (from OS) | **Sign:** `SignTool sign /fd sha256 /p7 . /p7co 1.3.6.1.4.1.311.79.1 /p7ce DetachedSignedData /a SIPolicy.p7b`<br>**Lock to UEFI:** `Set-RuleOption -FilePath policy.xml -Option 6`<br>Copy to EFI: `\EFI\Microsoft\Boot\SIPolicy.p7b` | Requires physical UEFI access to clear |
| Virtualization Based Security (VBS/HVCI) | Hypervisor | No (from OS) | **Enable:** `reg add HKLM\SYSTEM\CurrentControlSet\Control\DeviceGuard /v EnableVirtualizationBasedSecurity /t REG_DWORD /d 1`<br>`reg add HKLM\SYSTEM\CurrentControlSet\Control\DeviceGuard /v HypervisorEnforcedCodeIntegrity /t REG_DWORD /d 1`<br>**Verify:** `msinfo32` | Hypervisor enforces memory/code integrity; kernel cannot self-modify |
| Credential Guard | Hypervisor | No (from OS) | **Enable:** `reg add HKLM\SYSTEM\CurrentControlSet\Control\LSA /v LsaCfgFlags /t REG_DWORD /d 1`<br>**Verify:** `Get-CimInstance -ClassName Win32_DeviceGuard -Namespace root\Microsoft\Windows\DeviceGuard` | Secrets isolated in VSM; SYSTEM cannot read directly |
| Secure Boot (UEFI) | Firmware | No (from OS) | **Check:** `Confirm-SecureBootUEFI`<br>**Query vars:** `Get-SecureBootUEFI -Name SetupMode`<br>**Undo:** UEFI firmware menu only (physical access) | Bootloader chain verified by firmware; OS-level admin has no leverage |
| TPM-sealed state | Hardware | No | **Status:** `Get-Tpm`<br>**BitLocker+TPM:** `Enable-BitLocker -MountPoint C: -TpmProtector`<br>**Clear (physical):** `Initialize-Tpm -AllowClear` | Policy bound to hardware PCR values; requires physical presence or TPM reset |
| Read-only physical media / write-protected drive | Physical | No | **Check WP:** `diskpart` → `list disk` (Ro column)<br>**Set readonly:** `diskpart` → `attributes disk set readonly`<br>**Undo:** physical write-protect switch only | Hardware-enforced; software has no write path |

---

**Verification commands (cross-cutting):**

```cmd
# Check VBS/HVCI/Secure Boot status all at once
msinfo32
Get-ComputerInfo | Select-Object -Property *Guard*, *Secure*, *TPM*

# Check running WDAC policies
citool --list-policies

# Check effective AppLocker policy
Get-AppLockerPolicy -Effective | Format-List

# Dump current NTFS ACLs
icacls C:\path\to\file
```
