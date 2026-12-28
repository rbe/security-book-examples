# Requirements for Larger Projects

## Grundschutz++: a cycle to look things up in

Debian 13, jq:

```console
$ curl -o catalog.json 'https://raw.githubusercontent.com/BSI-Bund/Stand-der-Technik-Bibliothek/main/control_layer/Grundschutz%2B%2B/Grundschutz%2B%2B-resolved_catalog.json'
$ jq -r '.. | objects
    | select(any(.props[]?; .name=="label" and (.value | startswith("NOT.4."))))
    | (.props[] | select(.name=="label").value) + "  " + .title' catalog.json
NOT.4.1  Dokumentation der Quellen
NOT.4.2  Sicherung des Systems
NOT.4.3  Sicherung der Anwendung
...
```

Debian 13, jq:

```console
$ jq -r '.. | objects
    | select(any(.props[]?; .name=="label" and .value=="NOT.4.6.1"))
    | .parts[0].prose' catalog.json
Notfallplanung SOLLTE die Datensicherung getrennt von den Originaldaten platzieren.
```
