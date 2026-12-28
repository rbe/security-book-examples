# Simulating Attacks in the Lab

## Exercise: The boss's question

web, Debian 13:

```console
$ date -u; nc -z -w 1 10.10.10.10 22; echo "Result: $?"
```
