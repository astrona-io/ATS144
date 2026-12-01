# Live checks for ats-144-lab-010-01-01. Runs inside testing/check.py.
# The saved files must match what podman top reports right now, as student.
import pwd

IMAGE = 'docker.io/library/nginx:1.30.8-alpine'


def top_rows(text):
    """The (USER, HUSER) pairs of podman top output, without the header."""
    rows = [line.split() for line in text.splitlines() if line.strip()]
    assert rows and rows[0][:2] == ['USER', 'HUSER'], 'The output has no USER and HUSER header'
    return sorted(tuple(row[:2]) for row in rows[1:] if len(row) >= 2)


def live_rows():
    data = object_check({'kind': 'container', 'name': 'bridge-144', 'state': 'running'})
    assert data.get('ImageName') == IMAGE, 'Container bridge-144 must use ' + IMAGE
    return top_rows(podman('top', 'bridge-144', 'user', 'huser').stdout)


def host_name(huser):
    if huser.isdigit():
        return pwd.getpwuid(int(huser)).pw_name
    return huser


if wants('bridge-running'):
    assert exists('container', 'bridge-144'), 'student has no container named bridge-144'
    live_rows()
    names = root_podman('ps', '-a', '--format', '{{.Names}}').stdout.split()
    assert 'bridge-144' not in names, "Root's container store has a container named bridge-144"

if wants('top-saved'):
    assert exists('container', 'bridge-144'), 'student has no container named bridge-144'
    saved = top_rows(user_file('rootless-144/top.txt'))
    assert saved == live_rows(), 'top.txt does not match podman top bridge-144 user huser'

if wants('root-mapped'):
    assert exists('container', 'bridge-144'), 'student has no container named bridge-144'
    answer = user_file('rootless-144/root-maps-to.txt').strip()
    roots = [huser for user, huser in live_rows() if user == 'root']
    assert roots, 'No process of bridge-144 runs as root inside the container'
    assert answer == host_name(roots[0]), 'root-maps-to.txt does not name the host user of container root'
