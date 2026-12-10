# Live checks for ats-145-lab-010-03-01. Runs inside testing/check.py.
# The learner writes ~/bridge-145/.containerignore and a Containerfile with
# the build argument VERSION, and builds localhost/bridge-145:3.0 with
# --squash, so the image adds one layer to the nginx base image.
import re

IMAGE = 'localhost/bridge-145:3.0'
BASE = 'docker.io/library/nginx:1.30.8-alpine'
MARKER = 'Bridge 145 build'
HTML = '/usr/share/nginx/html'
LEFT_OUT = ['drafts', 'build.log', 'Containerfile', '.containerignore']


def image():
    assert exists('image', IMAGE), f'Missing image {IMAGE}'
    return inspect('image', IMAGE)


def read_in_image(*args):
    result = podman('run', '--rm', '--pull=never', '--entrypoint', args[0], IMAGE, *args[1:], success=False)
    assert result.returncode == 0, f'Could not run {args[0]} in {IMAGE}'
    return result.stdout


if wants('context-filtered'):
    image()
    user_file('bridge-145/.containerignore')
    containerfile = user_file('bridge-145/Containerfile')
    assert re.search(r'^\s*COPY\s+\.\s+\S', containerfile, re.M | re.I), 'The Containerfile does not copy the whole build context with COPY .'
    names = read_in_image('ls', '-a', HTML).split()
    for name in LEFT_OUT:
        assert name not in names, f'{IMAGE} holds {HTML}/{name}; the build context still sends it'
    assert MARKER in read_in_image('cat', f'{HTML}/index.html'), f'{IMAGE} does not serve the page from ~/bridge-145/index.html'

if wants('version-set'):
    data = image()
    containerfile = user_file('bridge-145/Containerfile')
    assert re.search(r'^\s*ARG\s+VERSION\b', containerfile, re.M | re.I), 'The Containerfile does not declare the build argument VERSION'
    labels = (data.get('Labels') or data.get('Config', {}).get('Labels') or {})
    assert labels.get('org.opencontainers.image.version') == '3.0', f'{IMAGE} does not have the label org.opencontainers.image.version=3.0'
    assert read_in_image('cat', f'{HTML}/version.txt').strip() == '3.0', f'{HTML}/version.txt in {IMAGE} does not hold 3.0'

if wants('one-new-layer'):
    layers = image().get('RootFS', {}).get('Layers') or []
    base = inspect('image', BASE).get('RootFS', {}).get('Layers') or []
    assert base and layers[:len(base)] == base, f'{IMAGE} is not built on {BASE}'
    assert len(layers) == len(base) + 1, f'{IMAGE} adds {len(layers) - len(base)} layers to {BASE}, not exactly one'
