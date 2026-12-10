# Live checks for ats-144-lab-020-02-01. Runs inside testing/check.py.
# Each container must use its own user namespace mode. The UID map in
# HostConfig.IDMappings.UidMap reads <container ID>:<ID in the namespace of
# student>:<count>; ID 0 of that namespace is student.

BUSYBOX = 'docker.io/library/busybox:1.37.0'
VALKEY = 'docker.io/valkey/valkey:9.2.1-alpine'
STUDENT_UID = pwd.getpwnam(USER).pw_uid


def uid_map(data):
    return data.get('HostConfig', {}).get('IDMappings', {}).get('UidMap') or []


def maps_student(entries):
    return any(entry.split(':')[1] == '0' for entry in entries)


def subordinate_count():
    lines = command(['cat', '/etc/subuid']).stdout.splitlines()
    return sum(int(line.split(':')[2]) for line in lines if line.split(':')[0] == USER)


if wants('cargo-keep-id'):
    assert exists('container', 'cargo-144'), 'student has no container named cargo-144'
    data = object_check({'kind': 'container', 'name': 'cargo-144', 'state': 'exited-ok'})
    assert data.get('ImageName') == BUSYBOX, 'Container cargo-144 must use ' + BUSYBOX
    assert f'{STUDENT_UID}:0:1' in uid_map(data), 'Container cargo-144 must map your UID to itself (--userns=keep-id)'
    mounts = [(m.get('Source'), m.get('Destination')) for m in data.get('Mounts', [])]
    assert (str(user_home() / 'cargo-144'), '/data') in mounts, 'Container cargo-144 must mount ~/cargo-144 at /data'
    assert user_file('cargo-144/id.txt').strip() == str(STUDENT_UID), '~/cargo-144/id.txt must hold your UID, ' + str(STUDENT_UID)
    owner = command(['sudo', '-n', 'stat', '-c', '%u', str(user_home() / 'cargo-144/id.txt')]).stdout.strip()
    assert owner == str(STUDENT_UID), '~/cargo-144/id.txt must belong to student on the host'

if wants('beacon-auto'):
    assert exists('container', 'beacon-144'), 'student has no container named beacon-144'
    data = object_check({'kind': 'container', 'name': 'beacon-144', 'state': 'running'})
    assert data.get('ImageName') == VALKEY, 'Container beacon-144 must use ' + VALKEY
    entries = uid_map(data)
    assert len(entries) == 1 and entries[0].split(':')[2] == '4096', 'Container beacon-144 must get an automatic user namespace of 4096 IDs'
    assert not maps_student(entries), 'Container beacon-144 must not map your own UID'

if wants('probe-nomap'):
    assert exists('container', 'probe-144'), 'student has no container named probe-144'
    data = object_check({'kind': 'container', 'name': 'probe-144', 'state': 'running'})
    assert data.get('ImageName') == BUSYBOX, 'Container probe-144 must use ' + BUSYBOX
    entries = uid_map(data)
    assert entries and not maps_student(entries), 'Container probe-144 must not map your own UID (--userns=nomap)'
    total = sum(int(entry.split(':')[2]) for entry in entries)
    assert total == subordinate_count(), 'Container probe-144 must map your whole subordinate range (--userns=nomap)'

if wants('rootfs-path'):
    assert exists('container', 'beacon-144'), 'student has no container named beacon-144'
    data = object_check({'kind': 'container', 'name': 'beacon-144', 'state': 'running'})
    merged = data.get('GraphDriver', {}).get('Data', {}).get('MergedDir')
    assert merged, 'Container beacon-144 has no mounted root folder'
    assert user_file('beacon-144-rootfs.txt').strip() == merged, '~/beacon-144-rootfs.txt must hold the path that podman mount prints for beacon-144'
