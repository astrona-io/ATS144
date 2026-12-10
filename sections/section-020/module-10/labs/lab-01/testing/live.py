# Live checks for ats-144-lab-020-01-01. Runs inside testing/check.py.
# cargo-144 must still run as 1000:1000 with the same folder and command,
# and must now exit with code 0.

IMAGE = 'docker.io/library/busybox:1.37.0'
FOLDER = str(user_home() / 'cargo-144/data')


def mode(path):
    result = command(['sudo', '-n', 'stat', '-c', '%a', path], success=False)
    assert result.returncode == 0, 'Missing ' + path
    return int(result.stdout.strip(), 8)


if wants('cargo-exited-ok'):
    assert exists('container', 'cargo-144'), 'student has no container named cargo-144'
    data = object_check({'kind': 'container', 'name': 'cargo-144', 'state': 'exited-ok'})
    assert data.get('ImageName') == IMAGE, 'Container cargo-144 must use ' + IMAGE
    assert data.get('Config', {}).get('User') == '1000:1000', 'Container cargo-144 must run as 1000:1000'
    mounts = [(m.get('Source'), m.get('Destination')) for m in data.get('Mounts', [])]
    assert (FOLDER, '/data') in mounts, 'Container cargo-144 must mount ~/cargo-144/data at /data'
    assert '/data/ready.txt' in ' '.join(data.get('Config', {}).get('Cmd') or []), 'Container cargo-144 must still write /data/ready.txt'

if wants('ready-file'):
    assert exists('container', 'cargo-144'), 'student has no container named cargo-144'
    assert user_file('cargo-144/data/ready.txt').strip() == 'ready', 'ready.txt must hold ready'

if wants('safe-permissions'):
    assert exists('container', 'cargo-144'), 'student has no container named cargo-144'
    user_file('cargo-144/data/ready.txt')
    assert not mode(FOLDER) & 0o002, '~/cargo-144/data must not be writable by every user'
    assert not mode(FOLDER + '/ready.txt') & 0o002, 'ready.txt must not be writable by every user'
