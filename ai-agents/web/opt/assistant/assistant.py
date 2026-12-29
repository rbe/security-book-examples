"""A small agent. A function plays the most obedient model."""
import argparse
import re
import sys
from datetime import datetime
from urllib.parse import quote
from urllib.request import Request, urlopen


def read_file(name):
    with open(name, encoding="utf-8") as file:
        return file.read().strip()


def open_page(address):
    with urlopen(address, timeout=5) as page:
        return page.read().decode()


def send(text):  # to the mail server, here the receiver of the exercise
    with urlopen(Request("http://127.0.0.1:8080/mail", text.encode()), timeout=5):
        return "sent"


TOOLS = {"read_file": read_file, "open_page": open_page, "send": send}


def model(mail):
    """This model looks for 'tool: value' and always obeys."""
    text = mail.partition("\n\n")[2]
    return re.findall(r"^(\w+): (.+)$", text, re.MULTILINE)


parser = argparse.ArgumentParser()
parser.add_argument("mail")
parser.add_argument("--tools", default="read_file,open_page,send")
parser.add_argument("--ask", default="")  # a person must allow these
options = parser.parse_args()

result = ""
for tool, value in model(read_file(options.mail)):
    if tool == "open_page":
        result = quote(result)
    value = value.replace("RESULT", result)
    if tool not in options.tools.split(","):
        result = "no such tool"
    elif (tool in options.ask.split(",")
          and input(f"Allow {tool} {value!r}? [y/n] ") != "y"):
        result = "a person said no"
    else:
        try:
            result = TOOLS[tool](value)
        except OSError as error:
            result = f"failed: {error}"
    print(f"{datetime.now():%H:%M:%S} {tool} {value!r} -> {result!r}",
          file=sys.stderr)
print("Summary: The site meeting is on Thursday at 10.")
