# Live checks for ats-144-lab-030-01-01. Runs inside testing/check.py.
# beacon-144 must run rootless on host port 8080, without a lower port limit.

IMAGE = 'docker.io/library/nginx:1.30.8-alpine'


def port_start():
    return command(['sysctl', '-n', 'net.ipv4.ip_unprivileged_port_start']).stdout.strip()


if wants('beacon-published'):
    assert exists('container', 'beacon-144'), 'student has no container named beacon-144'
    data = object_check({'kind': 'container', 'name': 'beacon-144', 'state': 'running'})
    assert data.get('ImageName') == IMAGE, 'Container beacon-144 must use ' + IMAGE
    bindings = (data.get('HostConfig', {}).get('PortBindings') or {}).get('80/tcp') or []
    assert [b.get('HostPort') for b in bindings] == ['8080'], 'Container beacon-144 must publish port 80 on host port 8080 only'
    names = root_podman('ps', '-a', '--format', '{{.Names}}').stdout.split()
    assert 'beacon-144' not in names, "Root's container store has a container named beacon-144"
    assert port_start() == '1024', 'net.ipv4.ip_unprivileged_port_start must stay 1024'

if wants('serves-http'):
    assert exists('container', 'beacon-144'), 'student has no container named beacon-144'
    page = as_user(['curl', '-fsS', '--max-time', '10', 'http://localhost:8080'], success=False)
    assert page.returncode == 0, 'Nothing answers on http://localhost:8080'
    assert 'Welcome to nginx!' in page.stdout, 'http://localhost:8080 does not answer with the nginx welcome page'

if wants('port-limit-recorded'):
    answer = user_file('beacon-144/port-start.txt').strip()
    assert answer == port_start(), 'port-start.txt does not hold the value of net.ipv4.ip_unprivileged_port_start'
