# Live checks for ats-145-lab-020-02-01. Runs inside testing/check.py.
# The learner exports the volume logbook-145 to ~/backup/logbook-145.tar,
# restores the archive into the new volume logbook-copy-145, and runs
# bridge-145 from nginx with the data image pages-145 mounted as its web
# root and a 16 MB tmpfs at /cache.

ENTRIES = ['entry-145-1', 'entry-145-2']
ARCHIVE = '/home/student/backup/logbook-145.tar'
MARKER = 'Pages 145 online'
WEB_ROOT = '/usr/share/nginx/html'


def log_in_archive(listing_command, read_command):
    """Text of the member log.txt of a tar archive, found at any depth."""
    listing = as_user(['sh', '-c', listing_command], success=False)
    assert listing.returncode == 0, 'The archive cannot be read as a tar file'
    members = [name for name in listing.stdout.splitlines() if name.rstrip('/').split('/')[-1] == 'log.txt']
    assert members, 'The archive holds no log.txt'
    text = as_user(['sh', '-c', read_command + ' "$1"', 'sh', members[0]], success=False)
    assert text.returncode == 0, 'log.txt cannot be read from the archive'
    return text.stdout


def bridge():
    data = inspect('container', 'bridge-145')
    assert data.get('State', {}).get('Running') is True, 'Container bridge-145 must be running'
    assert data.get('ImageName') == 'docker.io/library/nginx:1.30.8-alpine', 'bridge-145 does not run docker.io/library/nginx:1.30.8-alpine'
    return data


if wants('backup-created'):
    assert command(['sudo', '-n', 'test', '-f', ARCHIVE], success=False).returncode == 0, 'Missing file ~/backup/logbook-145.tar'
    text = log_in_archive(f'tar -tf {ARCHIVE}', f'tar -xOf {ARCHIVE}')
    for entry in ENTRIES:
        assert entry in text, f'~/backup/logbook-145.tar does not hold the log entry {entry}'

if wants('volume-restored'):
    assert exists('volume', 'logbook-copy-145'), 'Missing volume logbook-copy-145'
    text = log_in_archive('podman volume export logbook-copy-145 | tar -tf -', 'podman volume export logbook-copy-145 | tar -xOf -')
    for entry in ENTRIES:
        assert entry in text, f'logbook-copy-145 does not hold the log entry {entry}'

if wants('image-mounted'):
    data = bridge()
    found = [m for m in data.get('Mounts', []) if m.get('Type') == 'image' and m.get('Destination') == WEB_ROOT]
    assert found, f'bridge-145 has no image mount at {WEB_ROOT}'
    assert found[0].get('Source') in ('localhost/pages-145:1.0', 'pages-145:1.0'), f'The image mounted at {WEB_ROOT} is not localhost/pages-145:1.0'
    page = command(['curl', '-sS', 'http://localhost:8145/'], success=False)
    assert page.returncode == 0 and MARKER in page.stdout, 'http://localhost:8145 does not serve the page from pages-145'

if wants('tmpfs-cache'):
    data = bridge()
    assert '/cache' in (data.get('HostConfig', {}).get('Tmpfs') or {}), 'bridge-145 has no tmpfs at /cache'
    usage = podman('exec', 'bridge-145', 'df', '-k', '/cache', success=False)
    lines = usage.stdout.strip().splitlines()
    assert usage.returncode == 0 and len(lines) >= 2, 'The size of /cache in bridge-145 cannot be read'
    fields = lines[-1].split()
    assert fields[0] == 'tmpfs' and fields[1] == '16384', 'The tmpfs at /cache in bridge-145 is not 16 MB (size=16m)'
