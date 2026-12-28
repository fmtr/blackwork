import random
import string

from corio.encrypt import EncryptorValues, EncryptorValuesSelect, Node
from pyrage import x25519

FUZZ_SEED = 0xB1AC4
WORD_CHARS = string.ascii_letters + ' .@:/-_'


def random_scalar(rng: random.Random) -> object:
    kind = rng.choice(['str', 'int', 'float', 'bool', 'none', 'unicode'])
    if kind == 'str':
        return ''.join(rng.choice(WORD_CHARS) for _ in range(rng.randint(0, 30)))
    if kind == 'int':
        return rng.randint(-10**9, 10**9)
    if kind == 'float':
        return rng.uniform(-1e6, 1e6)
    if kind == 'bool':
        return rng.choice([True, False])
    if kind == 'unicode':
        return chr(252) + chr(8212) + chr(10003)
    return None


def random_tree(rng: random.Random, depth: int = 0) -> object:
    if depth >= 3 or rng.random() < 0.5:
        return random_scalar(rng)
    if rng.random() < 0.5:
        return [random_tree(rng, depth + 1) for _ in range(rng.randint(0, 4))]
    return {
        f'key{rng.randint(0, 5)}{chr(rng.randint(97, 99))}': random_tree(rng, depth + 1)
        for _ in range(rng.randint(0, 4))
    }


def test_values_encryptor_round_trips_seeded_trees() -> None:
    key = str(x25519.Identity.generate())
    encryptor = EncryptorValues(key=key)
    rng = random.Random(FUZZ_SEED)
    for _ in range(60):
        data = random_tree(rng)
        encrypted = encryptor.encrypt(data)
        assert encryptor.decrypt(encrypted) == data


def test_values_encryptor_keeps_structure_and_encrypts_leaves() -> None:
    key = str(x25519.Identity.generate())
    encryptor = EncryptorValues(key=key)
    data = {'a': {'b': ['text', 7]}, 'c': None}
    encrypted = encryptor.encrypt(data)
    assert list(encrypted) == ['a', 'c']
    assert list(encrypted['a']) == ['b']
    assert encryptor.is_encrypted(encrypted['a']['b'][0])
    assert encryptor.is_encrypted(encrypted['a']['b'][1])
    assert encryptor.is_encrypted(encrypted['c'])


def test_select_encryptor_only_touches_matching_nodes() -> None:
    key = str(x25519.Identity.generate())
    encryptor = EncryptorValuesSelect(key=key, nodes=[Node(glob='**/token')])
    data = {'credentials': {'token': 'secret-value'}, 'public_name': 'visible'}
    encrypted = encryptor.encrypt(data)
    assert encrypted['public_name'] == 'visible'
    assert encryptor.is_encrypted(encrypted['credentials']['token'])
    assert encryptor.decrypt(encrypted) == data


def test_select_encryptor_round_trips_partial_pattern_matches() -> None:
    key = str(x25519.Identity.generate())
    node = Node(glob='dsn', pattern=r'user:(.*)@host')
    encryptor = EncryptorValuesSelect(key=key, nodes=[node])
    data = {'dsn': 'user:alice@host', 'plain': 'no match here'}
    encrypted = encryptor.encrypt(data)
    assert encrypted['plain'] == 'no match here'
    assert 'alice' not in encrypted['dsn']
    assert encryptor.decrypt(encrypted) == data
