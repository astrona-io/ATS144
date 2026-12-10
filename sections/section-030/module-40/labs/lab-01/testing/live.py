# Live checks for ats-144-lab-030-04-01. Runs inside testing/check.py.
# bridge-144 must no longer be privileged; every outcome checks that first,
# so the starting container fails every check.

NGINX = 'docker.io/library/nginx:1.30.8-alpine'
CAPABILITIES = ['CAP_CHOWN', 'CAP_NET_BIND_SERVICE', 'CAP_SETGID', 'CAP_SETUID']


def locked_bridge():
    assert exists('container', 'bridge-144'), 'student has no container named bridge-144'
    data = object_check({'kind': 'container', 'name': 'bridge-144', 'state': 'running'})
    assert data.get('HostConfig', {}).get('Privileged') is False, 'Container bridge-144 must not be privileged'
    assert data.get('ImageName') == NGINX, 'Container bridge-144 must use ' + NGINX
    return data


def process_status(field):
    status = podman('exec', 'bridge-144', 'cat', '/proc/1/status').stdout
    for line in status.splitlines():
        if line.startswith(field + ':'):
            return line.split(':', 1)[1].strip()
    return ''


if wants('capabilities'):
    data = locked_bridge()
    assert sorted(data.get('EffectiveCaps') or []) == CAPABILITIES, 'Container bridge-144 must keep only CHOWN, NET_BIND_SERVICE, SETGID and SETUID'

if wants('read-only'):
    data = locked_bridge()
    assert data.get('HostConfig', {}).get('ReadonlyRootfs') is True, 'Container bridge-144 must have a read-only root filesystem'

if wants('security-options'):
    data = locked_bridge()
    options = data.get('HostConfig', {}).get('SecurityOpt') or []
    assert not any(option.startswith('label=disable') for option in options), 'Container bridge-144 must keep SELinux separation'
    assert ':container_t:' in (data.get('ProcessLabel') or ''), 'Container bridge-144 must run with the SELinux type container_t'
    assert process_status('NoNewPrivs') == '1', 'Container bridge-144 must run with no-new-privileges'
    assert process_status('Seccomp') == '2', 'Container bridge-144 must run with the default seccomp filter'

if wants('serves-http'):
    data = locked_bridge()
    bindings = data.get('HostConfig', {}).get('PortBindings', {}).get('80/tcp') or []
    assert [binding.get('HostPort') for binding in bindings] == ['8144'], 'Container bridge-144 must publish container port 80 on host port 8144'
    page = command(['curl', '-fsS', '--max-time', '5', 'http://127.0.0.1:8144'], success=False).stdout
    assert 'Welcome to nginx' in page, 'http://127.0.0.1:8144 does not answer with the nginx welcome page'
