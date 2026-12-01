# Live checks for ats-145-lab-010-01-01. Runs inside testing/check.py.
# The learner builds localhost/bridge-145:1.0 from ~/bridge-145, tags it for
# the lab registry and pushes it there.

MARKER = 'Bridge 145 online'
LOCAL = 'localhost/bridge-145:1.0'
REMOTE = 'localhost:5000/bridge-145:1.0'


def image_id(name):
    assert exists('image', name), f'Missing image {name}'
    return inspect('image', name)['Id']


if wants('image-built'):
    assert MARKER in user_file('bridge-145/index.html'), '~/bridge-145/index.html does not hold the page text'
    containerfile = user_file('bridge-145/Containerfile')
    assert 'docker.io/library/nginx:1.30.8-alpine' in containerfile, 'The Containerfile does not start FROM docker.io/library/nginx:1.30.8-alpine'
    image_id(LOCAL)
    page = podman('run', '--rm', '--pull=never', '--entrypoint', 'cat', LOCAL, '/usr/share/nginx/html/index.html', success=False)
    assert page.returncode == 0 and MARKER in page.stdout, f'{LOCAL} does not serve the page from ~/bridge-145/index.html'

if wants('image-tagged'):
    assert image_id(REMOTE) == image_id(LOCAL), f'{REMOTE} is not the same image as {LOCAL}'

if wants('image-pushed'):
    image_id(LOCAL)
    listing = command(['curl', '-fsS', 'http://localhost:5000/v2/bridge-145/tags/list'], success=False)
    assert listing.returncode == 0, 'The registry on localhost:5000 has no image bridge-145'
    assert '1.0' in (json.loads(listing.stdout).get('tags') or []), 'The registry has no tag 1.0 for bridge-145'
