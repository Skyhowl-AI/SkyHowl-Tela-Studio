import hashlib
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from studio import app as a


def test_canvas_rejects_private_files():
    for url in ('/outputs/images/../../studio_config.json','/outputs/uploads/..\\secret.png','/outputs/images/file.png:alt.jpg'):
        with pytest.raises(a.HTTPException) as error:
            a.board_media(url)
        assert error.value.status_code == 400


def test_canvas_recovery(tmp_path):
    req = SimpleNamespace(headers={'content-type':'application/json'})
    data = b'function openBoard29(){}'
    digest = hashlib.sha256(data).hexdigest()
    with patch.object(a,'STUDIO_DIR',tmp_path), patch.object(a,'_board_asset_info',return_value=('dummy',digest)), patch.object(a.auto_update,'download') as dl:
        dl.side_effect=lambda url,path,limit:path.write_bytes(b'broken')
        with pytest.raises(a.HTTPException):
            a.board_patch('apply',req)
        assert not a.board_status()['active']
        dl.side_effect=lambda url,path,limit:path.write_bytes(data)
        assert a.board_patch('apply',req)['changed']
        assert a.board_status()['active']
        assert a.board_patch('rollback',req)['changed']
        assert not a.board_status()['active']


def test_options():
    req=a.VideoGenReq(prompt='test',spectral='speed',step_cache='liteca')
    cfg=dict(vram_budget_mode='unlimited',video_codec='h264_nvenc',video_preset='p4')
    doc=dict(tela_version='0.5.25')
    cmd=['--vram-budget','12','--steps','12']
    issues=[]
    a._final_render_options(cmd,req,cfg,doc,issues)
    assert not issues and 'liteca' in cmd and 'speed' in cmd and 'p4' in cmd and '--vram-budget' not in cmd
    cmd=['--canvas','sample.mp4']
    a._final_render_options(cmd,req,cfg,doc,issues)
    assert issues and '--spectral' not in cmd
    assert '<Picture 2>' in a._environment_lock([2],1)
    assert not a._environment_lock([1,3],1)
