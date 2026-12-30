import hashlib
from unittest.mock import Mock
import pytest
import requests
from studio import auto_update as a

URL = 'https://api.github.com/repos/example/example/releases/assets/1'
DATA = b'abcdefgh'
SHA = hashlib.sha256(DATA).hexdigest()


def reply(status, data=b'', **headers):
    r = requests.Response()
    r.status_code = status
    r.headers.update(headers)
    r._content = data
    r._content_consumed = True
    return r


@pytest.fixture
def net(monkeypatch):
    get = Mock()
    monkeypatch.setattr(a.requests, 'get', get)
    monkeypatch.setattr(a.time, 'sleep', lambda _: None)
    return get


def load(d, **kw):
    a.download(URL, d/'new', 10, digest=SHA, expected=8, cache=d/'cache', **kw)


def seed(d):
    (d/'cache').mkdir()
    part = d/'cache'/(SHA+'.part')
    part.write_bytes(DATA[:3])
    return part


def test_redirect_renews_and_resumes(tmp_path, net):
    first = reply(200, DATA[:3], **{'Content-Length':'8'})
    net.side_effect = [reply(302, Location='https://github.com/old'), first,
                       reply(302, Location='https://github.com/new'),
                       reply(206, DATA[3:], **{'Content-Range':'bytes 3-7/8'})]
    load(tmp_path)
    assert net.call_args_list[2].args[0] == URL
    assert net.call_args.kwargs['headers']['Range'] == 'bytes=3-'
    assert (tmp_path/'new').read_bytes() == DATA


@pytest.mark.parametrize('bad', [416, 206, 200])
def test_range_fallback(tmp_path, net, bad):
    seed(tmp_path)
    net.side_effect = [reply(bad, DATA, **{'Content-Range':'bytes 0-7/8'}), reply(200, DATA)]
    load(tmp_path)
    assert (tmp_path/'new').read_bytes() == DATA
    assert net.call_count == (1 if bad == 200 else 2)


def test_later_run(tmp_path, net):
    net.side_effect = [reply(200, DATA[:3])] + [requests.Timeout()] * 4
    with pytest.raises(requests.Timeout):
        load(tmp_path)
    assert net.call_count == 5 and not (tmp_path/'new').exists()
    net.side_effect = [reply(206, DATA[3:], **{'Content-Range':'bytes 3-7/8'})]
    load(tmp_path)
    assert net.call_args.kwargs['headers']['Range'] == 'bytes=3-'
    assert (tmp_path/'new').read_bytes() == DATA


def test_corrupt(tmp_path, net):
    part = seed(tmp_path)
    (tmp_path/'new').write_bytes(b'old')
    net.return_value = reply(206, b'XXXXX', **{'Content-Range':'bytes 3-7/8'})
    with pytest.raises(ValueError, match='SHA-256'):
        load(tmp_path)
    assert not part.exists() and (tmp_path/'new').read_bytes() == b'old'


@pytest.mark.parametrize('status',[403,404])
def test_permanent(tmp_path, net, status):
    net.return_value = reply(status)
    with pytest.raises(requests.HTTPError):
        load(tmp_path)
    assert net.call_count == 1


def test_temporary(tmp_path, net):
    net.side_effect = [reply(429, **{'Retry-After':'1'}), reply(503), reply(200, DATA)]
    load(tmp_path)
    assert net.call_count == 3


def test_cancel_retry(tmp_path, net):
    net.side_effect = requests.Timeout()
    with pytest.raises(RuntimeError, match='取消'):
        load(tmp_path, cancelled=lambda: net.called)
    assert net.call_count == 1


def test_no_external_redirect(tmp_path, net):
    net.return_value = reply(302, Location='https://github.com.example.org/x')
    with pytest.raises(ValueError, match='不受信任'):
        load(tmp_path)
    assert net.call_count == 1


def test_max_bytes(tmp_path, net):
    net.return_value = reply(200, b'123456789')
    with pytest.raises(ValueError):
        load(tmp_path)
    assert not (tmp_path/'new').exists()


def test_check_retry(net, monkeypatch):
    from studio import app
    monkeypatch.setenv('SKYHOWL_RELEASE_REPO', 'example/example')
    net.side_effect = [requests.Timeout(), reply(200, b'{"tag_name":"v0.2.10"}'), reply(404)]
    assert app.api_studio_update()['state'] == 'current'
    assert app.api_studio_update()['state'] == 'unavailable'
    assert net.call_count == 3


def test_windows_activation(monkeypatch,tmp_path):
    from studio import engine_update as e
    monkeypatch.setattr(e.time,'sleep',lambda _:None)
    stage = Mock()
    error = PermissionError()
    error.winerror = 5
    stage.rename.side_effect = [error, None]
    e._activate_directory(stage,tmp_path/'new',Mock(),lambda:False)
    assert stage.rename.call_count == 2
    with pytest.raises(ValueError):
        e._activate_directory(stage,tmp_path,Mock(),lambda:False)
