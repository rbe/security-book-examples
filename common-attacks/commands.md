# Understanding Common Attacks

## ARP spoofing: the wrong house number in your own network

Debian 13:

```console
$ ip neigh show 192.168.10.1
192.168.10.1 dev ens18 lladdr 3c:37:12:5a:0e:91 REACHABLE
```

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
