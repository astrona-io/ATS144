# Live checks for ats-144-lab-030-05-01. Runs inside testing/check.py.
# crew-144 needs its own subordinate ranges and a rootless Podman that uses
# them; the root container on port 8144 must go, and the bridge-144
# container of student must run on that port.

CREW = 'crew-144'
NGINX = 'docker.io/library/nginx:1.30.8-alpine'


def ranges(path):
    found = []
    for line in command(['cat', path]).stdout.splitlines():
        fields = line.strip().split(':')
        if len(fields) == 3 and fields[1].isdigit() and fields[2].isdigit():
            found.append((fields[0], int(fields[1]), int(fields[2])))
    return found


def check_ranges(path):
    entries = ranges(path)
    own = [(start, count) for name, start, count in entries if name == CREW]
    assert own and sum(count for start, count in own) >= 65536, f'{CREW} needs at least 65536 IDs in {path}'
    others = [(start, count) for name, start, count in entries if name != CREW]
    for start, count in own:
        for other_start, other_count in others:
            assert start + count <= other_start or other_start + other_count <= start, f'The range of {CREW} in {path} overlaps the range of another user'


def as_crew(args):
    uid = pwd.getpwnam(CREW).pw_uid
    environment = [
        f'HOME=/home/{CREW}',
        f'XDG_RUNTIME_DIR=/run/user/{uid}',
        f'DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/{uid}/bus',
    ]
    return command(['sudo', '-n', '-u', CREW, 'env', *environment, *args], success=False, timeout=60)


if wants('crew-subids'):
    pwd.getpwnam(CREW)
    check_ranges('/etc/subuid')
    check_ranges('/etc/subgid')

if wants('crew-full-map'):
    pwd.getpwnam(CREW)
    lines = as_crew(['podman', 'unshare', 'cat', '/proc/self/uid_map']).stdout.strip().splitlines()
    assert len(lines) >= 2, f'The rootless user namespace of {CREW} still maps one UID only'

if wants('root-cleared'):
    assert root_podman('container', 'exists', 'bridge-144', success=False).returncode != 0, 'A root container named bridge-144 still exists'

if wants('bridge-rootless'):
    assert exists('container', 'bridge-144'), 'student has no container named bridge-144'
    data = object_check({'kind': 'container', 'name': 'bridge-144', 'state': 'running'})
    assert data.get('ImageName') == NGINX, 'Container bridge-144 must use ' + NGINX
    bindings = data.get('HostConfig', {}).get('PortBindings', {}).get('80/tcp') or []
    assert [binding.get('HostPort') for binding in bindings] == ['8144'], 'Container bridge-144 must publish container port 80 on host port 8144'
    page = command(['curl', '-fsS', '--max-time', '5', 'http://127.0.0.1:8144'], success=False).stdout
    assert 'Welcome to nginx' in page, 'http://127.0.0.1:8144 does not answer with the nginx welcome page'
