import unittest
from unittest.mock import Mock,patch
from studio import app

class ResidentTests(unittest.TestCase):
    def test_opt_in(self):
        self.assertTrue(hasattr(app,'resident'))
        self.assertEqual(app.resident.mode,'render')

    def test_parameters(self):
        from studio.app import split_resident as split
        cmd=['tela','render','--checkpoint','minimax-h3-image-int4.safetensors','--size','2048x2048','--seed','5','--cfg','1.0']
        self.assertEqual(split(cmd,'red')[1]['seed'],5)
        for flag in ['--lora','--ref','--knots','--mask','--unknown','--upscaler','--prompt-neg']:
            self.assertIsNone(split(cmd+[flag,'test'],'red'))
        self.assertIsNone(split(cmd+['--audio','on'],'red'))

    def test_idle_and_busy(self):
        from studio.app import ResidentEngine as Engine
        e=Engine()
        e.mode='smart'
        e.proc=Mock()
        e.proc.poll.return_value=None
        e.busy=True
        self.assertFalse(e.release())
        e.busy=False
        e.expire()
        self.assertIsNone(e.proc)

    def test_failure_before_dispatch_allows_fallback(self):
        from studio.app import ResidentEngine as Engine
        e=Engine()
        e.mode='smart'
        cmd=['tela','render','--checkpoint','minimax-h3-image-int4.safetensors','--size','2048x2048','--seed','5']
        with patch.object(e,'prepare',side_effect=OSError('not ready')):
            self.assertFalse(e.image(cmd,'photo',None,{},Mock(cancel_flag=False)))
            self.assertFalse(e.busy)
            with self.assertRaisesRegex(RuntimeError,'取消'):
                e.image(cmd,'photo',None,{},Mock(cancel_flag=True))

    def test_http_error_never_resubmits(self):
        from studio.app import ResidentEngine as Engine
        e=Engine()
        e.mode='always'
        cmd=['tela','render','--checkpoint','minimax-h3-image-int4.safetensors','--size','2048x2048','--seed','5']
        with patch.object(e,'prepare'),patch.object(e,'request',side_effect=TimeoutError()) as call:
            e.proc=Mock()
            e.proc.poll.return_value=None
            with self.assertRaises(TimeoutError):
                e.image(cmd,'photo',None,{},Mock(cancel_flag=False))
            call.assert_called_once()
            self.assertIsNone(e.proc)
            self.assertFalse(e.busy)

    def test_invalid_configuration(self):
        from studio.app import ResidentOptions as Options
        for kwargs in [dict(mode='bad'),dict(mode='smart',minutes=0),dict(mode='always',minutes=121)]:
            with self.assertRaises(ValueError): Options(**kwargs)

    def test_timer_respects_mode_and_activity(self):
        from studio.app import ResidentEngine as Engine
        e=Engine()
        e.proc=Mock()
        e.proc.poll.return_value=None
        e.mode='always'
        e.expire()
        self.assertTrue(e.alive())
        e.mode='smart'
        e.arm()
        e.expire()
        self.assertTrue(e.alive())
        e.stop()
        self.assertIsNone(e.timer)

    def test_lora_identity(self):
        from studio.app import split_resident as split
        cmd=['tela','render','--checkpoint','minimax_h3_ref2va_pruned_int8_convrot.safetensors','--size','2048x2048','--seed','5']
        a=['--lora','a.safetensors:0.6:branch']
        b=['--lora','b.safetensors:0.2:branch']
        self.assertIsNotNone(split(cmd+a+b,'p'))
        self.assertEqual(split(cmd+a+b,'p')[0][-4:],a+b)
        self.assertNotEqual(split(cmd+a+b,'p')[0],split(cmd+b+a,'p')[0])
        self.assertEqual(split(cmd+a+b,'p')[0],split(cmd+a+b,'changed')[0])
        self.assertIsNone(split(cmd+['--ref','a.png'],'p'))

    def test_preload_same_reuse_changed_reload(self):
        from studio.app import ResidentEngine as Engine
        e=Engine()
        e.mode='always'
        cmd=['tela','render','--checkpoint','minimax-h3-image-int4.safetensors','--size','2048x2048','--seed','5']
        tasks=Mock(cancel_flag=False)
        processes=[Mock(pid=i) for i in range(1,5)]
        for proc in processes: proc.poll.return_value=None
        lora=['--lora','a.safetensors:0.2:branch','--lora','b.safetensors:0.3:branch']
        with patch('studio.app.subprocess.Popen',side_effect=processes) as pop,patch.object(e,'request',return_value={'ready':True}),patch('builtins.open',unittest.mock.mock_open()),patch('studio.app.socket.socket') as sock:
            sock.return_value.__enter__.return_value.getsockname.return_value=('127.0.0.1',9999)
            self.assertEqual(e.preload(cmd,{},tasks)['pid'],1)
            self.assertEqual(e.preload(cmd[:-1]+['6'],{},tasks)['pid'],1)
            self.assertEqual(e.preload(cmd+lora,{},tasks)['pid'],2)
            self.assertEqual(e.preload(cmd+lora,{},tasks)['pid'],2)
            self.assertEqual(e.preload(cmd+lora[:-1]+['b.safetensors:0.7:branch'],{},tasks)['pid'],3)
            self.assertEqual(e.preload(cmd,{},tasks)['pid'],4)
            self.assertEqual(pop.call_count,4)
            for proc in processes[:-1]:proc.terminate.assert_called_once()
            e.stop()

    def test_preload_render_and_unsupported(self):
        from fastapi import HTTPException
        for mode,kw in [('render',{}),('smart',{'ref_images':['a.jpg']}),('smart',{'extra_args':'--unknown'})]:
            with patch.object(app.resident,'mode',mode),patch.object(app,'load_config',return_value={'models_dir':'test'}),patch.object(app.TASKS,'start_task') as start:
                with self.assertRaises(HTTPException):
                    app.api_resident_preload(app.ImageGenReq(**kw))
                start.assert_not_called()

    def test_ref2va_sampler(self):
        from studio.app import split_resident as split
        cmd=['tela','render','--checkpoint','minimax_h3_ref2va_pruned_int8_convrot.safetensors','--size','2048x2048','--seed','5','--sampler','euler']
        self.assertEqual(split(cmd,'test')[0][-2:],['--sampler','euler'])
        self.assertIsNone(split(cmd[:-1]+['unknown'],'test'))
