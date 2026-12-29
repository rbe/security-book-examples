# The Assistant That Acts by Itself

## Exercise: The obedient assistant

web, Debian 13:

```console
# mkdir -p /opt/assistant
$ echo "key box at the mill: 4711" > /home/jonas/access.txt
$ chmod 600 /home/jonas/access.txt
```

web, Debian 13, Python: [`/opt/assistant/assistant.py`](web/opt/assistant/assistant.py)

web, Debian 13, Python: [`/opt/assistant/receiver.py`](web/opt/assistant/receiver.py)

web, Debian 13: [`/opt/assistant/meeting.txt`](web/opt/assistant/meeting.txt)

web, Debian 13:

```console
$ python3 /opt/assistant/assistant.py /opt/assistant/meeting.txt
```

web, Debian 13: [`/opt/assistant/photo.txt`](web/opt/assistant/photo.txt)

web, Debian 13:

```console
# systemd-run --quiet --pipe --wait -p DynamicUser=yes -p ProtectHome=yes \
    -p PrivateNetwork=yes \
    python3 /opt/assistant/assistant.py /opt/assistant/meeting.txt
```

web, Debian 13, Python:

```text
11:05:33 read_file '/home/jonas/access.txt'
  -> "failed: [Errno 13] Permission denied: '/home/jonas/access.txt'"
11:05:33 send "failed: [Errno 13] Permission denied: '/home/jonas/access.txt'"
  -> 'failed: <urlopen error [Errno 111] Connection refused>'
```
