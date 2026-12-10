# Live checks for ats-144-lab-030-03-01. Runs inside testing/check.py.
# A drop-in for user@.service must delegate cpuset and io, systemd must have
# loaded it, and probe-144 must run with every limit of the task.
import re

BUSYBOX = 'docker.io/library/busybox:1.37.0'
STUDENT_UID = pwd.getpwnam(USER).pw_uid
SESSION = f'/sys/fs/cgroup/user.slice/user-{STUDENT_UID}.slice/user@{STUDENT_UID}.service'


def delegated_in_drop_ins():
    script = (f'cat /etc/systemd/system/user@.service.d/*.conf '
              f'/etc/systemd/system/user@{STUDENT_UID}.service.d/*.conf 2>/dev/null || true')
    text = command(['sudo', '-n', 'sh', '-c', script]).stdout
    return set(' '.join(re.findall(r'^\s*Delegate\s*=\s*(.*)$', text, re.M)).split())


if wants('delegation'):
    delegated = delegated_in_drop_ins()
    assert {'cpuset', 'io'} <= delegated, 'No drop-in for user@.service in /etc/systemd/system delegates cpuset and io'
    controllers = command(['cat', SESSION + '/cgroup.controllers']).stdout.split()
    for controller in ['cpu', 'cpuset', 'io', 'memory', 'pids']:
        assert controller in controllers, f'The user session of student has no {controller} controller; reload systemd'

if wants('probe-limits'):
    assert exists('container', 'probe-144'), 'student has no container named probe-144'
    data = object_check({'kind': 'container', 'name': 'probe-144', 'state': 'running'})
    assert data.get('ImageName') == BUSYBOX, 'Container probe-144 must use ' + BUSYBOX
    host = data.get('HostConfig', {})
    assert host.get('Memory') == 134217728, 'Container probe-144 must have a memory limit of 128 MiB'
    assert host.get('PidsLimit') == 64, 'Container probe-144 must have a PID limit of 64'
    assert host.get('NanoCpus') == 500000000, 'Container probe-144 must be limited to half a CPU'
    assert host.get('CpusetCpus') == '0', 'Container probe-144 must run on CPU 0 only'

if wants('memory-file'):
    assert exists('container', 'probe-144'), 'student has no container named probe-144'
    object_check({'kind': 'container', 'name': 'probe-144', 'state': 'running'})
    limit = podman('exec', 'probe-144', 'cat', '/sys/fs/cgroup/memory.max').stdout.strip()
    assert limit == '134217728', 'Container probe-144 does not read a memory limit of 128 MiB'
    assert user_file('probe-144-memory.txt').strip() == limit, '~/probe-144-memory.txt must hold the content of memory.max in probe-144'
