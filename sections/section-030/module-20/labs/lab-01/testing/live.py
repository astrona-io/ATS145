# Live checks for ats-145-lab-030-02-01. Runs inside testing/check.py.
# beacon-145 runs Valkey with its settings from ~/beacon-145/beacon.env, its
# configuration file ~/beacon-145/valkey.conf mounted read-only, and its
# password from the secret beacon-password-145, which the shell driver keeps
# in ~/beacon-145/secrets and which reaches the container as VALKEY_PASSWORD.

PASSWORD = 'Beacon-145-Pass'
SECRET = 'beacon-password-145'
IMAGE = 'docker.io/valkey/valkey:9.2.1-alpine'
CONFIG = '/usr/local/etc/valkey/valkey.conf'
STORE = '/home/student/beacon-145/secrets'


def beacon():
    data = inspect('container', 'beacon-145')
    assert data.get('State', {}).get('Running') is True, 'Container beacon-145 must be running'
    assert data.get('ImageName') == IMAGE, f'beacon-145 does not run {IMAGE}'
    return data


def env_of(data):
    return data.get('Config', {}).get('Env') or []


def valkey(*args, password=None):
    auth = ['-a', password, '--no-auth-warning'] if password else []
    result = podman('exec', 'beacon-145', 'valkey-cli', *auth, *args, success=False)
    return result.stdout.strip()


if wants('env-file'):
    data = beacon()
    text = user_file('beacon-145/beacon.env')
    lines = [line.strip() for line in text.splitlines()]
    for setting in ('BEACON_MODE=orbit', 'BEACON_REGION=north'):
        assert setting in lines, f'~/beacon-145/beacon.env has no line {setting}'
        assert setting in env_of(data), f'beacon-145 does not have {setting} in its environment'
    assert PASSWORD not in text, '~/beacon-145/beacon.env holds the password'

if wants('config-mount'):
    data = beacon()
    text = user_file('beacon-145/valkey.conf')
    assert 'maxmemory 64mb' in [line.strip() for line in text.splitlines()], '~/beacon-145/valkey.conf has no line maxmemory 64mb'
    found = [m for m in data.get('Mounts', []) if m.get('Destination') == CONFIG]
    assert found and found[0].get('Type') == 'bind' and found[0].get('Source') == '/home/student/beacon-145/valkey.conf', f'beacon-145 does not bind-mount ~/beacon-145/valkey.conf at {CONFIG}'
    assert found[0].get('RW') is False, f'{CONFIG} is not mounted read-only'
    answer = valkey('config', 'get', 'maxmemory', password=PASSWORD).splitlines()
    if answer[-1:] != ['67108864']:
        answer = valkey('config', 'get', 'maxmemory').splitlines()
    assert answer[-1:] == ['67108864'], 'Valkey in beacon-145 does not run with maxmemory 64mb'

if wants('shell-secret'):
    assert exists('secret', SECRET), f'Missing secret {SECRET}'
    spec = inspect('secret', SECRET).get('Spec', {})
    driver = spec.get('Driver', {})
    assert driver.get('Name') == 'shell', f'{SECRET} does not use the shell driver'
    assert STORE in (driver.get('Options') or {}).get('store', ''), f'The shell driver of {SECRET} does not store the value in ~/beacon-145/secrets'
    value = podman('secret', 'inspect', '--showsecret', '--format', '{{.SecretData}}', SECRET).stdout
    if value.endswith('\n'):
        value = value[:-1]
    assert value == PASSWORD, f'{SECRET} does not hold exactly {PASSWORD}, with no new line at the end'
    secret_id = inspect('secret', SECRET).get('ID', '')
    stored = command(['sudo', '-n', 'cat', f'{STORE}/{secret_id}'], success=False)
    assert stored.returncode == 0 and stored.stdout == PASSWORD, f'~/beacon-145/secrets has no file named after the ID of {SECRET} with the value'

if wants('password-required'):
    data = beacon()
    env = env_of(data)
    assert 'VALKEY_PASSWORD=*******' in env, f'beacon-145 does not get {SECRET} as the variable VALKEY_PASSWORD'
    assert not any(PASSWORD in item for item in env), 'An environment variable of beacon-145 holds the password in plain text'
    assert 'NOAUTH' in valkey('ping'), 'Valkey in beacon-145 answers without a password'
    assert valkey('ping', password=PASSWORD) == 'PONG', 'Valkey in beacon-145 does not accept the password'
