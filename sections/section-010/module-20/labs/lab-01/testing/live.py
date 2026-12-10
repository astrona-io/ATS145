# Live checks for ats-145-lab-010-02-01. Runs inside testing/check.py.
# The learner writes a two-stage Containerfile in ~/bridge-145, builds the
# build stage as localhost/bridge-145-build:2.0 and the final nginx image as
# localhost/bridge-145:2.0, and runs the container bridge-145 on port 8145.
# Every outcome first needs the image or container it grades, so the
# untouched lab fails.

import re

MARKER = '<p>Bridge 145 online</p>'
BUSYBOX = 'docker.io/library/busybox:1.37.0'
NGINX = 'docker.io/library/nginx:1.30.8-alpine'
BUILD_IMAGE = 'localhost/bridge-145-build:2.0'
FINAL_IMAGE = 'localhost/bridge-145:2.0'
PAGE = '/usr/share/nginx/html/index.html'


def layers(name):
    assert exists('image', name), f'Missing image {name}'
    return inspect('image', name).get('RootFS', {}).get('Layers') or []


def built_on(name, base):
    image_layers = layers(name)
    base_layers = layers(base)
    return image_layers[:len(base_layers)] == base_layers


def read_file(image, path):
    result = podman('run', '--rm', '--pull=never', '--entrypoint', 'cat', image, path, success=False)
    return result.stdout if result.returncode == 0 else ''


def containerfile():
    text = user_file('bridge-145/Containerfile')
    return ' '.join(text.split())


if wants('build-stage'):
    assert exists('image', BUILD_IMAGE), f'Missing image {BUILD_IMAGE}'
    assert re.search(r'FROM\s+\S*busybox:1\.37\.0\s+AS\s+build\b', containerfile(), re.IGNORECASE), \
        'The Containerfile has no stage FROM docker.io/library/busybox:1.37.0 AS build'
    assert built_on(BUILD_IMAGE, BUSYBOX), f'{BUILD_IMAGE} is not built on {BUSYBOX}; build it with --target build'
    assert MARKER in read_file(BUILD_IMAGE, '/out/index.html'), f'/out/index.html in {BUILD_IMAGE} does not hold {MARKER}'

if wants('final-image'):
    assert exists('image', FINAL_IMAGE), f'Missing image {FINAL_IMAGE}'
    assert re.search(r'COPY\s+--from=build\s', containerfile(), re.IGNORECASE), \
        'The Containerfile has no COPY --from=build line'
    assert built_on(FINAL_IMAGE, NGINX), f'{FINAL_IMAGE} is not built on {NGINX}'
    assert MARKER in read_file(FINAL_IMAGE, PAGE), f'{PAGE} in {FINAL_IMAGE} does not hold {MARKER}'

if wants('no-build-files'):
    assert exists('image', FINAL_IMAGE), f'Missing image {FINAL_IMAGE}'
    assert built_on(FINAL_IMAGE, NGINX), f'{FINAL_IMAGE} is not built on {NGINX}'
    for path in ('/src', '/out'):
        result = podman('run', '--rm', '--pull=never', '--entrypoint', 'sh', FINAL_IMAGE, '-c', f'test ! -e {path}', success=False)
        assert result.returncode == 0, f'{FINAL_IMAGE} still holds {path} from the build stage'

if wants('page-served'):
    assert exists('container', 'bridge-145'), 'Missing container bridge-145'
    data = inspect('container', 'bridge-145')
    assert data.get('State', {}).get('Running') is True, 'Container bridge-145 must be running'
    assert data.get('ImageName') == FINAL_IMAGE, f'bridge-145 must run {FINAL_IMAGE}'
    bindings = (data.get('HostConfig', {}).get('PortBindings') or {}).get('80/tcp') or []
    assert any(str(b.get('HostPort')) == '8145' for b in bindings), 'bridge-145 must publish host port 8145 to container port 80'
    page = command(['curl', '-fsS', '--max-time', '5', 'http://127.0.0.1:8145/'], success=False)
    assert page.returncode == 0 and MARKER in page.stdout, f'http://localhost:8145 does not serve {MARKER}'
