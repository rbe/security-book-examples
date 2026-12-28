# Workplaces, Email and Accounts

## Measuring before

Windows 11:

```console
PS> Get-LocalGroupMember -SID S-1-5-32-544
PS> Get-MpComputerStatus | Format-List AMRunningMode,RealTimeProtectionEnabled,
      IsTamperProtected,AntivirusSignatureAge
PS> Get-BitLockerVolume | Format-Table MountPoint,VolumeStatus,ProtectionStatus
PS> Get-NetFirewallProfile | Format-Table Name,Enabled
PS> net accounts
```

## Working without administrator rights

Windows 11:

```console
PS> $pw = Read-Host -AsSecureString
PS> New-LocalUser localadmin -Password $pw
PS> Add-LocalGroupMember -SID S-1-5-32-544 -Member localadmin
PS> Remove-LocalGroupMember -SID S-1-5-32-544 -Member mira
```

## Checking the virus protection instead of believing it

Windows 11:

```console
PS> $e = 'X5O!P%@AP[4\PZX54(P^)7CC)7}$EICAR' +
         '-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*'
PS> New-Item -ItemType Directory C:\check
PS> Set-Content C:\check\test.txt $e
PS> Get-Content C:\check\test.txt
Get-Content : Operation did not complete successfully because the file
contains a virus or potentially unwanted software.
PS> Get-MpThreat | Format-List ThreatName
ThreatName : Virus:DOS/EICAR_Test_File
```

Windows 11:

```console
PS> (Get-MpPreference).ExclusionPath
C:\
D:\
```

## What Office may not do

Windows 11:

```console
PS> $rule = 'd4f940ab-401b-4efc-aadc-ad5f3c50688a'
PS> Add-MpPreference -AttackSurfaceReductionRules_Ids $rule `
      -AttackSurfaceReductionRules_Actions AuditMode
PS> Get-MpPreference | Format-List AttackSurfaceReductionRules_*
```

## BitLocker and the key that is somewhere else

Windows 11:

```console
PS> manage-bde -protectors -get C:
    Numerical Password:
      ID: {9FE963EA-620B-41E7-9558-62A604CF570D}
      Password:
        257807-098197-641036-702944-538175-181500-379698-128854
```

Windows 11:

```console
PS> Enable-BitLocker T: -UsedSpaceOnly -PasswordProtector -Password $pw
PS> Set-Content T:\plan.txt hello
PS> Add-BitLockerKeyProtector T: -RecoveryPasswordProtector
PS> Lock-BitLocker T: -ForceDismount
PS> Test-Path T:\plan.txt
False
PS> Unlock-BitLocker T: -RecoveryPassword 257807-098197-...
PS> Get-Content T:\plan.txt
hello
```

## What Windows does not update

Windows 11:

```console
PS> winget upgrade
```

## And the Macs?

macOS 26:

```console
$ fdesetup status
$ dseditgroup -o checkmember -m mira admin
$ sysadminctl -screenLock status
$ softwareupdate --schedule
```

## Checking the sender: SPF, DKIM and DMARC

DNS:

```text
office.example.                     TXT "v=spf1 include:_spf.hoster.example -all"
s2026._domainkey.office.example.    TXT "v=DKIM1; k=rsa; p=MIIBIjANBgkq..."
_dmarc.office.example.              TXT "v=DMARC1; p=none; rua=mailto:dmarc@office.example"
```

Linux, macOS:

```console
$ dig +short TXT office.example
$ dig +short TXT _dmarc.office.example
```

Windows 11:

```console
PS> Resolve-DnsName -Type TXT _dmarc.office.example
```

## Protecting the path: DNSSEC, DANE and MTA-STS

Linux, macOS:

```console
$ dig +short MX office.example
10 mail.hoster.example.
$ dig +short DS office.example
$ dig +short TLSA _25._tcp.mail.hoster.example
```
