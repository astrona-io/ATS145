# Live checks for ats-145-lab-010-05-01. Runs inside testing/check.py.
# The learner builds the data image in ~/pages-145 for linux/amd64 and
# linux/arm64 into the manifest list localhost/pages-145:1.0 and pushes the
# list with both images to the lab registry.

MARKER = 'Pages 145 online'
LIST = 'localhost/pages-145:1.0'
PLATFORMS = {'linux/amd64', 'linux/arm64'}
INDEX_TYPES = ('application/vnd.oci.image.index.v1+json',
               'application/vnd.docker.distribution.manifest.list.v2+json')


def platforms(index):
    found = set()
    for entry in index.get('manifests') or []:
        platform = entry.get('platform') or {}
        found.add(f"{platform.get('os')}/{platform.get('architecture')}")
    return found


def local_list():
    listed = podman('manifest', 'exists', LIST, success=False)
    assert listed.returncode == 0, f'{LIST} is not a manifest list'
    return json.loads(podman('manifest', 'inspect', LIST).stdout)


if wants('pages-files'):
    assert MARKER in user_file('pages-145/index.html'), '~/pages-145/index.html does not hold the text Pages 145 online'
    lines = [line.strip().lower() for line in user_file('pages-145/Containerfile').splitlines()]
    assert 'from scratch' in lines, 'The Containerfile in ~/pages-145 does not start FROM scratch'
    assert any(line.startswith('copy ') and 'index.html' in line for line in lines), 'The Containerfile in ~/pages-145 does not COPY index.html'
    assert not any(line.startswith('run ') for line in lines), 'The Containerfile in ~/pages-145 has a RUN step'

if wants('manifest-list'):
    found = platforms(local_list())
    assert PLATFORMS <= found, f'{LIST} holds {sorted(found)}, not linux/amd64 and linux/arm64'
    page = podman('run', '--rm', '--pull=never', '--mount', f'type=image,source={LIST},destination=/pages',
                  'docker.io/library/busybox:1.37.0', 'cat', '/pages/index.html', success=False)
    assert page.returncode == 0 and MARKER in page.stdout, f'{LIST} does not hold /index.html from ~/pages-145'

if wants('manifest-pushed'):
    local_list()
    answer = command(['curl', '-fsS', '-H', 'Accept: ' + ', '.join(INDEX_TYPES),
                      'http://localhost:5000/v2/pages-145/manifests/1.0'], success=False)
    assert answer.returncode == 0, 'The registry on localhost:5000 has no pages-145:1.0'
    index = json.loads(answer.stdout)
    assert index.get('mediaType') in INDEX_TYPES, 'localhost:5000/pages-145:1.0 is a single image, not a manifest list'
    found = platforms(index)
    assert PLATFORMS <= found, f'localhost:5000/pages-145:1.0 holds {sorted(found)}, not linux/amd64 and linux/arm64'
