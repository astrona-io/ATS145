# Live checks for ats-145-lab-030-01-01. Runs inside testing/check.py.
# The password lives in the secret cargo-db-password-145, cargo-145 reads it
# from /run/secrets/ through POSTGRES_PASSWORD_FILE, and PostgreSQL asks for
# it on the container's own network address (127.0.0.1 is trusted).

PASSWORD = 'Orbit-145-Secret'
SECRET = 'cargo-db-password-145'
LOGIN = ("addr=$(ip -4 -o addr show scope global | awk '{split($4, a, \"/\"); print a[1]; exit}'); "
         "[ -n \"$addr\" ] && PGPASSWORD=\"$1\" psql -h \"$addr\" -U postgres -tAc 'select 1'")


def cargo():
    data = inspect('container', 'cargo-145')
    assert data.get('State', {}).get('Running') is True, 'Container cargo-145 must be running'
    return data


def login(password):
    return podman('exec', 'cargo-145', 'sh', '-c', LOGIN, 'sh', password, success=False)


if wants('secret-created'):
    assert exists('secret', SECRET), f'Missing secret {SECRET}'
    value = podman('secret', 'inspect', '--showsecret', '--format', '{{.SecretData}}', SECRET).stdout
    if value.endswith('\n'):
        value = value[:-1]
    assert value == PASSWORD, f'{SECRET} does not hold exactly {PASSWORD}, with no new line at the end'

if wants('db-uses-secret'):
    data = cargo()
    assert data.get('ImageName') == 'docker.io/library/postgres:18.7-alpine', 'cargo-145 does not run docker.io/library/postgres:18.7-alpine'
    names = [s.get('Name') for s in (data.get('Config', {}).get('Secrets') or [])]
    assert SECRET in names, f'cargo-145 does not get the secret {SECRET} as a file'
    env = data.get('Config', {}).get('Env') or []
    assert f'POSTGRES_PASSWORD_FILE=/run/secrets/{SECRET}' in env, 'POSTGRES_PASSWORD_FILE does not point to the secret file'
    assert not any(item.startswith('POSTGRES_PASSWORD=') or PASSWORD in item for item in env), 'An environment variable of cargo-145 holds the password'

if wants('password-works'):
    cargo()
    good = login(PASSWORD)
    assert good.returncode == 0 and good.stdout.strip() == '1', 'PostgreSQL in cargo-145 does not accept the password'
    assert login('wrong-145').returncode != 0, 'PostgreSQL in cargo-145 accepts a wrong password'
