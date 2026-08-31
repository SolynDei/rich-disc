import time
import threading
from pypresence import Presence

class RPCController:
    def __init__(self, checkpoint_callback=None):
        self._rpc = None
        self._conectado = False
        self._config_data = {}
        self._rotator_thread = None
        self._stop_event = threading.Event()
        self._checkpoint_callback = checkpoint_callback
        
        self._session_start = int(time.time())
        self._fixed_start_time = None
        self._fixed_end_time = None

    def start(self, data: dict):
        self._config_data = data
        client_id = data.get('client_id', '').strip()
        if not client_id:
            return {"msg": "FALTA CLIENT ID", "ok": False}

        t_mode = data.get('time_mode', 'none')
        current_epoch = int(time.time())
        try:
            val = float(data.get('custom_timestamp', 0) or 0)
        except ValueError:
            val = 0

        # Recuperar checkpoint guardado previamente si existe
        last_checkpoint = data.get('time_checkpoint', {})
        saved_start = last_checkpoint.get('start')
        saved_end = last_checkpoint.get('end')
        saved_mode = last_checkpoint.get('mode')

        if t_mode == 'elapsed_session':
            # Si venimos del mismo modo con checkpoint previo, preservamos el inicio original
            if saved_start and saved_mode == 'elapsed_session' and saved_start <= current_epoch:
                self._fixed_start_time = saved_start
            else:
                self._fixed_start_time = current_epoch
            self._fixed_end_time = None

        elif t_mode == 'fake_hours':
            if val > 80000:
                val = 80000
            if saved_start and saved_mode == 'fake_hours':
                self._fixed_start_time = saved_start
            else:
                self._fixed_start_time = current_epoch - int(abs(val) * 3600)
            self._fixed_end_time = None

        elif t_mode == 'custom_end':
            # Si hay cuenta regresiva pendiente y no ha expirado
            if saved_end and saved_mode == 'custom_end' and saved_end > current_epoch:
                self._fixed_end_time = saved_end
            else:
                self._fixed_end_time = current_epoch + int(abs(val) * 60)
            self._fixed_start_time = None

        else:
            self._fixed_start_time = None
            self._fixed_end_time = None

        self._save_checkpoint()

        if not self._conectado:
            try:
                self._rpc = Presence(client_id)
                self._rpc.connect()
                self._conectado = True
            except Exception:
                return {"msg": "ERROR IPC (¿Discord abierto?)", "ok": False}

        self._stop_event.clear()
        if not (self._rotator_thread and self._rotator_thread.is_alive()):
            self._rotator_thread = threading.Thread(target=self._rotator_loop, daemon=True)
            self._rotator_thread.start()
        else:
            self.update_presence(self._config_data, current_tag_index=0)

        return {"msg": "CONECTADO", "ok": True}

    def _save_checkpoint(self):
        if self._checkpoint_callback:
            checkpoint = {
                "start": self._fixed_start_time,
                "end": self._fixed_end_time,
                "mode": self._config_data.get('time_mode', 'none'),
                "saved_at": int(time.time())
            }
            self._checkpoint_callback(checkpoint)

    def _rotator_loop(self):
        index = 0
        checkpoint_timer = 0
        while self._conectado and not self._stop_event.is_set():
            interval = int(self._config_data.get('rotate_interval', 10))
            if interval < 5:
                interval = 5
            
            try:
                self.update_presence(self._config_data, index)
            except Exception:
                pass
                
            index += 1
            checkpoint_timer += interval
            # Checkpoint periódico cada 30 segundos
            if checkpoint_timer >= 30:
                self._save_checkpoint()
                checkpoint_timer = 0

            if self._stop_event.wait(timeout=interval):
                break

    def update_presence(self, data: dict, current_tag_index: int = 0):
        if not self._conectado or not self._rpc:
            return
        kwargs = {}
        d = data.get('details', '').strip()
        if d:
            kwargs['details'] = d[:128]
        
        tags = data.get('state_tags', [])
        if tags:
            s = tags[current_tag_index % len(tags)]
            kwargs['state'] = s[:128]

        img_rot_enabled = data.get('img_rot_switch', True)
        img_index = current_tag_index if img_rot_enabled else 0

        li_list = [x.strip() for x in data.get('large_img', '').split(',') if x.strip()]
        si_list = [x.strip() for x in data.get('small_img', '').split(',') if x.strip()]

        # Hover text centralizado (soporta rotación si se separan por comas)
        lt_list = [x.strip() for x in data.get('large_text', '').split(',') if x.strip()]
        st_list = [x.strip() for x in data.get('small_text', '').split(',') if x.strip()]

        if li_list:
            kwargs['large_image'] = li_list[img_index % len(li_list)]
        if lt_list:
            kwargs['large_text'] = lt_list[img_index % len(lt_list)][:128]
        if si_list:
            kwargs['small_image'] = si_list[img_index % len(si_list)]
        if st_list:
            kwargs['small_text'] = st_list[img_index % len(st_list)][:128]

        btns = []
        b1_l, b1_u = data.get('b1_label', '').strip(), data.get('b1_url', '').strip()
        b2_l, b2_u = data.get('b2_label', '').strip(), data.get('b2_url', '').strip()
        if b1_l and b1_u:
            btns.append({"label": b1_l[:32], "url": b1_u})
        if b2_l and b2_u:
            btns.append({"label": b2_l[:32], "url": b2_u})
        if btns:
            kwargs['buttons'] = btns

        if self._fixed_start_time is not None:
            kwargs['start'] = self._fixed_start_time
        if self._fixed_end_time is not None:
            kwargs['end'] = self._fixed_end_time

        try:
            self._rpc.update(**kwargs)
        except Exception:
            self._conectado = False
            self._rpc = None

    def stop(self):
        self._conectado = False
        self._stop_event.set()
        self._save_checkpoint()
        if self._rpc:
            try: self._rpc.clear()
            except Exception: pass
            try: self._rpc.close()
            except Exception: pass
        self._rpc = None
        return "DESCONECTADO"

    def reset_checkpoint(self):
        self._fixed_start_time = None
        self._fixed_end_time = None
        self._save_checkpoint()
