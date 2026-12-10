# Live checks for ats-145-lab-010-04-01. Runs inside testing/check.py.
# The learner builds localhost/beacon-145:1.0 from busybox with Buildah
# commands (from, run or copy, config, commit) and removes every Buildah
# working container afterwards.

IMAGE = 'localhost/beacon-145:1.0'
BASE = 'docker.io/library/busybox:1.37.0'
MARKER = 'Beacon 145 online'


def beacon():
    assert exists('image', IMAGE), f'Missing image {IMAGE}'
    return inspect('image', IMAGE)


def config(data):
    return data.get('Config') or {}


if wants('image-content'):
    data = beacon()
    base_layers = inspect('image', BASE).get('RootFS', {}).get('Layers') or []
    layers = data.get('RootFS', {}).get('Layers') or []
    assert base_layers and layers[:len(base_layers)] == base_layers, f'{IMAGE} is not built on {BASE}'
    page = podman('run', '--rm', '--pull=never', '--entrypoint', 'cat', IMAGE, '/beacon.txt', success=False)
    assert page.returncode == 0 and MARKER in page.stdout, f'/beacon.txt in {IMAGE} does not hold the text {MARKER}'

if wants('image-config'):
    settings = config(beacon())
    assert settings.get('Cmd') == ['cat', '/beacon.txt'], f'The default command of {IMAGE} is not ["cat", "/beacon.txt"]'
    assert 'BEACON_MODE=orbit' in (settings.get('Env') or []), f'{IMAGE} does not set BEACON_MODE=orbit'
    labels = settings.get('Labels') or {}
    assert labels.get('org.opencontainers.image.title') == 'beacon-145', f'{IMAGE} has no label org.opencontainers.image.title=beacon-145'
    ports = settings.get('ExposedPorts') or {}
    assert '8145/tcp' in ports or '8145' in ports, f'{IMAGE} does not expose port 8145'
    run = podman('run', '--rm', '--pull=never', IMAGE, success=False)
    assert run.returncode == 0 and MARKER in run.stdout, f'podman run {IMAGE} does not print {MARKER}'

if wants('working-container-removed'):
    beacon()
    left = as_user(['buildah', 'containers', '--quiet'], success=False)
    assert left.returncode == 0, 'buildah containers failed'
    assert not left.stdout.strip(), 'A Buildah working container is still in the store; remove it with buildah rm'
