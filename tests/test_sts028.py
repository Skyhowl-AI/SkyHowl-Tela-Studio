from test_v0520_adaptation import _cfg, _doc, _write_base_models, studio_app as app
from unittest.mock import patch
import pytest

@pytest.mark.parametrize("action",["extend","dub"])
def test_video_modes(action,tmp_path):
    _write_base_models(tmp_path/"models")
    video=tmp_path/"uploads"/"clip.mp4"
    video.parent.mkdir()
    video.touch()
    with patch.object(app,"OUTPUT_DIR",tmp_path):
        req=app.VideoGenReq(prompt="Rain",clip_action=action,clip_source=str(video),lora="none",metadata_mode="sidecar",skip_layers="3,7")
        cmd=app.compile_video_plan(req,_cfg(tmp_path/"models"),_doc("0.5.22"),is_preview=True)["cmd"]
        assert cmd[cmd.index("--"+action)+1]==str(video.resolve())
        assert cmd[cmd.index("--metadata")+1]=="sidecar"
        assert cmd[cmd.index("--slg")+1]=="3,7"
        if action=="dub":
            assert "--frames" not in cmd and "--size" not in cmd
        req.clip_source=str(tmp_path/"outside.mp4")
        with pytest.raises(app.HTTPException):
            app.compile_video_plan(req,_cfg(tmp_path/"models"),_doc("0.5.22"),is_preview=True)

def test_sizes():
    for ratio in ["21:9","2.39:1","1:1","16:9","9:16","3:4","4:3"]:
        for m in [1,2,4,6,8,12,16]:
            size=app.IMAGE_SIZE_MAP[ratio,str(m)+"mp"]
            assert all(int(n)%32==0 for n in size.split("x")),size

def test_thumb_cache_and_escape(tmp_path):
    from PIL import Image
    src=tmp_path/'images'/'test.png'
    src.parent.mkdir()
    Image.new('RGB',(800,400)).save(src)
    with patch.object(app,'OUTPUT_DIR',tmp_path):
        dst=app.gallery_thumbnail('/outputs/images/test.png').path
        assert Image.open(dst).size==(400,200)
        assert app.gallery_thumbnail('/outputs/images/test.png').path==dst
        with pytest.raises(app.HTTPException):
            app.gallery_thumbnail('/outputs/images/../studio_config.json')

def test_guidance_guard_and_ranges():
    req=app.VideoGenReq(guidance_mode='zero-star,tcfg,norm=1.0',host_refiner=True,skip_layers='1..4')
    cmd=[]
    app._sampling_controls(cmd,req,2,'0.5.22')
    assert cmd==['--guidance',req.guidance_mode,'--slg','1..4','--refiner-residency','host']
    for version,cfg in [('0.5.20',2),('0.5.22',1)]:
        with pytest.raises(app.HTTPException):
            app._sampling_controls([],req,cfg,version)
    req.skip_layers='49..51'
    with pytest.raises(app.HTTPException):
        app._sampling_controls([],req,2,'0.5.22')

def test_preview_optional(tmp_path):
    assert app._preview_decoder(tmp_path,'auto','0.5.22')=='linear'
    (tmp_path/'vae').mkdir()
    (tmp_path/'vae/taeh3.safetensors').touch()
    assert app._preview_decoder(tmp_path,'auto','0.5.22')=='on:fps=12'
    assert app._preview_decoder(tmp_path,'taeh3_24','0.5.22')=='on:fps=24'
    assert app._preview_decoder(tmp_path,'off','0.5.22')=='off'

def test_scope_is_distinct():
    for m in [1,2,4,6,8,12,16]:
        assert app.IMAGE_SIZE_MAP['21:9',str(m)+'mp']!=app.IMAGE_SIZE_MAP['2.39:1',str(m)+'mp']
    for sizes in app.VIDEO_SIZE_MAP.values():
        assert sizes['21:9']!=sizes['2.39:1']
