# Live checks for ats-145-lab-010-02-01. Runs inside testing/check.py.
# bridge-145 must serve ~/site-145 through a bind mount with a private
# SELinux label and keep its data in the volume logbook-145 at /data.

MARKER = 'Logbook 145 ready'
SITE = '/home/student/site-145'


def bridge():
    data = inspect('container', 'bridge-145')
    assert data.get('State', {}).get('Running') is True, 'Container bridge-145 must be running'
    return data


def mount(data, destination):
    found = [m for m in data.get('Mounts', []) if m.get('Destination') == destination]
    assert found, f'bridge-145 has no mount at {destination}'
    return found[0]


if wants('bind-mount-readable'):
    site = mount(bridge(), '/usr/share/nginx/html')
    assert site.get('Type') == 'bind' and site.get('Source') == SITE, 'bridge-145 does not bind-mount ~/site-145 at /usr/share/nginx/html'
    assert MARKER in user_file('site-145/index.html'), '~/site-145/index.html no longer holds the page text'
    page = command(['curl', '-sS', 'http://localhost:8145/'], success=False)
    assert page.returncode == 0 and MARKER in page.stdout, 'http://localhost:8145 does not serve the page from ~/site-145'

if wants('private-label'):
    data = bridge()
    mount(data, '/usr/share/nginx/html')
    label = data.get('MountLabel', '')
    assert ':c' in label, 'bridge-145 has no SELinux categories'
    for path in (SITE, SITE + '/index.html'):
        actual = command(['sudo', '-n', 'stat', '-c', '%C', path]).stdout.strip()
        assert actual == label, f'{path} does not have the private SELinux label of bridge-145'

if wants('data-volume'):
    assert exists('volume', 'logbook-145'), 'Missing volume logbook-145'
    data_mount = mount(bridge(), '/data')
    assert data_mount.get('Type') == 'volume' and data_mount.get('Name') == 'logbook-145', 'bridge-145 does not mount the volume logbook-145 at /data'
