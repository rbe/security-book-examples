# Vulnerabilities and Advisories

## Buffer overflow

C:

```c
char name[8];

strcpy(name, input);                           /* wrong: copies without a limit */
snprintf(name, sizeof name, "%s", input);      /* right: stops in time */
```

Debian 13, GCC:

```console
$ ./greeting Jonas
Hello Jonas
$ ./greeting Jonas-from-the-planning-office
*** stack smashing detected ***: terminated
```

## Use after free

C:

```c
char *role = malloc(16);
strcpy(role, "guest");
free(role);                          /* signed out, the memory is given back */

char *note = malloc(16);
strcpy(note, "admin");               /* a text that a stranger has typed in */

printf("role: %s\n", role);          /* wrong: the old address */
```

Debian 13, GCC:

```console
$ ./role
role: admin
```

## Reading OpenBSD errata

fw, OpenBSD 8.0:

```console
# syspatch -c
# syspatch
```

## The trap with the version number

Debian 12:

```console
$ dpkg-query -W openssh-server
openssh-server  1:9.2p1-2+deb12u7
```

## A small tool for Debian

Debian 13:

```console
# debsecan --suite trixie --only-fixed
```
