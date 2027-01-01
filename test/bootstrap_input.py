"""Exercise terminal pastes and intentional empty answers in bootstrap prompts."""
import os
import pty
import select
import subprocess
import sys
import time

master, slave = pty.openpty()
child = subprocess.Popen([sys.executable, '-c', '''
from importlib.machinery import SourceFileLoader
m = SourceFileLoader("pf_host", "bin/pf-host").load_module()
assert m.answer("Name: ") == "space-name"
assert m.secret("Token: ") == "FlyV1 test"
assert m.answer("Optional: ") == ""
assert m.secret("Key: ") == "secret-key"
assert m.answer("Next: ") == "next"
print("OK")
'''], stdin=slave, stdout=slave, stderr=slave, start_new_session=True)
os.close(slave)
output = b''


def wait_for(prompt):
    global output
    deadline = time.monotonic() + 10
    while prompt not in output:
        if time.monotonic() > deadline or not select.select([master], [], [], 1)[0]:
            if child.poll() is not None or time.monotonic() > deadline:
                raise AssertionError(output.decode(errors='replace'))
            continue
        output += os.read(master, 4096)
    output = output.split(prompt, 1)[1]


def paste(value):
    os.write(master, b'\x1b[200~' + value + b'\x1b[201~\r')


try:
    wait_for(b'Name: ')
    paste(b'  space-name\n')
    wait_for(b'Token: ')
    paste(b'  FlyV1 test\r\n')
    wait_for(b'Optional: ')
    os.write(master, b'\r')
    wait_for(b'Key: ')
    paste(b' secret-key\n\n')
    wait_for(b'Next: ')
    os.write(master, b'next\r')
    wait_for(b'OK')
    assert child.wait(timeout=5) == 0
finally:
    if child.poll() is None:
        child.terminate()
        child.wait()
    os.close(master)
print('Bootstrap terminal paste checks passed')
