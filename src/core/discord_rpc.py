import json
import os
import struct
import sys
import threading
import time
from pypresence import ActivityType, Presence, StatusDisplayType
from pypresence.payloads import Payload
from src.core.discord_detect import detect_discord_processes, find_discord_ipc_pipes

ACTIVITY_TYPE_MAP = {
    0: ActivityType.PLAYING,
    "playing": ActivityType.PLAYING,
    2: ActivityType.LISTENING,
    "listening": ActivityType.LISTENING,
    3: ActivityType.WATCHING,
    "watching": ActivityType.WATCHING,
    5: ActivityType.COMPETING,
    "competing": ActivityType.COMPETING,
}

STATUS_DISPLAY_MAP = {
    0: StatusDisplayType.NAME,
    "name": StatusDisplayType.NAME,
    1: StatusDisplayType.STATE,
    "state": StatusDisplayType.STATE,
    2: StatusDisplayType.DETAILS,
    "details": StatusDisplayType.DETAILS,
}


def _clean_url(url: str) -> str:
    u = (url or "").strip()
    if u.startswith(("http://", "https://")):
        return u[:256]
    return ""


def _split_csv(val: str) -> list[str]:
    if not val:
        return []
    return [x.strip() for x in str(val).split(",") if x.strip()]


class DirectDiscordIPC:
    """Direct duplex named-pipe RPC client for Windows.
    Bypasses pypresence's broken Windows os.path.exists/read-only open() check so
    Rust/alternative clients like Gravecord, Phoenix, Dorion, Vesktop, and Official
    Discord all connect cleanly over \\\\.\\pipe\\discord-ipc-N.
    """

    def __init__(self, client_id: str, pipe_path: str | None = None):
        self.client_id = str(client_id).strip()
        self.pipe_path = pipe_path
        self._fp = None
        self._io_lock = threading.Lock()
        self.user: dict = {}

    def _send_frame(self, op: int, payload: dict):
        data = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        frame = struct.pack("<II", op, len(data)) + data
        self._fp.write(frame)
        self._fp.flush()

    def _read_exact(self, n: int) -> bytes:
        buf = bytearray()
        while len(buf) < n:
            chunk = self._fp.read(n - len(buf))
            if not chunk:
                raise BrokenPipeError("Discord IPC pipe closed")
            buf.extend(chunk)
        return bytes(buf)

    def _recv_frame(self) -> tuple[int, dict]:
        header = self._read_exact(8)
        op, length = struct.unpack("<II", header)
        if length <= 0 or length > 10 * 1024 * 1024:
            raise OSError(f"Invalid IPC frame length: {length}")
        body = self._read_exact(length)
        return op, json.loads(body.decode("utf-8"))

    def connect(self):
        candidates = [self.pipe_path] if self.pipe_path else find_discord_ipc_pipes()
        if not candidates:
            raise FileNotFoundError("No active discord-ipc-N pipe found")

        last_err = None
        for path in candidates:
            fp = None
            try:
                fp = open(path, "r+b", buffering=0)
                self._fp = fp
                self.pipe_path = path
                with self._io_lock:
                    self._send_frame(0, {"v": 1, "client_id": self.client_id})
                    _op, resp = self._recv_frame()
                if "code" in resp and resp.get("cmd") != "DISPATCH":
                    raise RuntimeError(resp.get("message") or f"Discord IPC error {resp['code']}")
                if resp.get("evt") == "ERROR":
                    err_data = resp.get("data") or {}
                    raise RuntimeError(err_data.get("message") or "Discord IPC handshake error")
                self.user = (resp.get("data") or {}).get("user") or {}
                return resp
            except Exception as exc:
                last_err = exc
                if fp:
                    try:
                        fp.close()
                    except Exception:
                        pass
                self._fp = None
        raise last_err or ConnectionError("Could not connect to Discord IPC")

    def update(self, **kwargs):
        if not self._fp:
            raise BrokenPipeError("IPC not connected")
        act_type = kwargs.pop("activity_type", None)
        sdt = kwargs.pop("status_display_type", None)
        payload = Payload.set_activity(
            pid=kwargs.pop("pid", os.getpid()),
            activity_type=act_type.value if hasattr(act_type, "value") else act_type,
            status_display_type=sdt.value if hasattr(sdt, "value") else sdt,
            activity=True,
            **kwargs,
        )
        raw = payload.data if isinstance(payload, Payload) else payload
        with self._io_lock:
            self._send_frame(1, raw)
            _op, resp = self._recv_frame()
        if resp.get("evt") == "ERROR":
            err_data = resp.get("data") or {}
            raise RuntimeError(err_data.get("message") or "Discord IPC SET_ACTIVITY error")
        return resp

    def clear(self):
        if not self._fp:
            return
        payload = Payload.set_activity(pid=os.getpid(), activity=False)
        raw = payload.data if isinstance(payload, Payload) else payload
        with self._io_lock:
            self._send_frame(1, raw)
            try:
                self._recv_frame()
            except Exception:
                pass

    def close(self):
        fp = self._fp
        self._fp = None
        if fp:
            try:
                fp.close()
            except Exception:
                pass


class RPCController:
    def __init__(self, checkpoint_callback=None):
        self._rpc = None
        self._lock = threading.RLock()
        self._state = "disconnected"  # disconnected | waiting_discord | connecting | connected | error
        self._last_error = ""
        self._connected = False
        self._connected_client = ""
        self._want_active = False
        self._config_data = {}
        self._rotator_thread = None
        self._wake_event = threading.Event()
        self._stop_event = threading.Event()
        self._checkpoint_callback = checkpoint_callback

        self._fixed_start_time = None
        self._fixed_end_time = None
        self._connected_at = None
        self._current_tag_index = 0
        self._last_sent_summary = {}

    def _compute_timestamps(self, data: dict):
        t_mode = data.get("time_mode", "none")
        current_epoch = int(time.time())
        try:
            val = float(data.get("custom_timestamp", 0) or 0)
        except (TypeError, ValueError):
            val = 0.0

        last_cp = data.get("time_checkpoint") or {}
        saved_start = last_cp.get("start")
        saved_end = last_cp.get("end")
        saved_mode = last_cp.get("mode")

        if t_mode == "elapsed_session":
            if saved_start and saved_mode == "elapsed_session" and saved_start <= current_epoch:
                self._fixed_start_time = int(saved_start)
            else:
                self._fixed_start_time = current_epoch
            self._fixed_end_time = None

        elif t_mode == "fake_hours":
            hours = min(80000.0, abs(val))
            if saved_start and saved_mode == "fake_hours":
                self._fixed_start_time = int(saved_start)
            else:
                self._fixed_start_time = current_epoch - int(hours * 3600)
            self._fixed_end_time = None

        elif t_mode == "custom_end":
            if saved_end and saved_mode == "custom_end" and saved_end > current_epoch:
                self._fixed_end_time = int(saved_end)
            else:
                self._fixed_end_time = current_epoch + max(60, int(abs(val) * 60))
            self._fixed_start_time = None

        elif t_mode == "progress_bar":
            dur_sec = max(15, int(abs(val) * 60)) if val > 0 else 210
            if saved_start and saved_end and saved_mode == "progress_bar" and saved_end > current_epoch:
                self._fixed_start_time = int(saved_start)
                self._fixed_end_time = int(saved_end)
            else:
                self._fixed_start_time = current_epoch
                self._fixed_end_time = current_epoch + dur_sec
        else:
            self._fixed_start_time = None
            self._fixed_end_time = None

    def start(self, data: dict):
        with self._lock:
            self._config_data = dict(data)
            client_id = (data.get("client_id") or "").strip()
            if not client_id:
                self._state = "error"
                self._last_error = "FALTA CLIENT ID"
                return {"msg": "Falta el Application ID (Client ID) en Ajustes.", "ok": False}

            self._compute_timestamps(self._config_data)
            self._save_checkpoint()
            self._want_active = True
            self._stop_event.clear()

            det = detect_discord_processes()
            if not det["running"]:
                if self._config_data.get("auto_reconnect", True):
                    self._state = "waiting_discord"
                    self._last_error = "Esperando a que abras Discord..."
                    self._ensure_worker()
                    return {"msg": "Esperando a Discord (se conectará solo al abrirlo).", "ok": True, "waiting": True}
                self._state = "error"
                self._last_error = "Discord no está abierto."
                return {"msg": "No se detectó ningún cliente Discord/IPC abierto.", "ok": False}

            ok, err_msg = self._connect_ipc(client_id, det.get("primary", ""))
            if not ok:
                if self._config_data.get("auto_reconnect", True):
                    self._state = "waiting_discord"
                    self._last_error = err_msg
                    self._ensure_worker()
                    return {"msg": f"{err_msg} — reintentando automáticamente.", "ok": True, "waiting": True}
                self._state = "error"
                self._last_error = err_msg
                return {"msg": err_msg, "ok": False}

            self._ensure_worker()
            try:
                self.update_presence(self._config_data, current_tag_index=self._current_tag_index)
            except Exception as exc:
                return {"msg": f"Conectado, pero error al actualizar: {exc}", "ok": False}

            return {"msg": "CONECTADO", "ok": True, "client": self._connected_client or det["primary"]}

    def update_live(self, data: dict):
        """Updates active Rich Presence immediately without dropping the IPC pipe."""
        with self._lock:
            old_mode = self._config_data.get("time_mode")
            old_val = self._config_data.get("custom_timestamp")
            self._config_data = dict(data)
            if old_mode != data.get("time_mode") or str(old_val) != str(data.get("custom_timestamp")):
                self._compute_timestamps(self._config_data)
                self._save_checkpoint()
            if self._connected:
                self.update_presence(self._config_data, self._current_tag_index)
                self._wake_event.set()
                return {"ok": True, "msg": "Estado actualizado al instante."}
            return {"ok": False, "msg": "Aún no está conectado."}

    def _connect_ipc(self, client_id: str, client_label: str = ""):
        self._state = "connecting"
        if self._rpc:
            try:
                self._rpc.close()
            except Exception:
                pass
            self._rpc = None

        # On Windows use DirectDiscordIPC first so Rust clients (Gravecord, Phoenix, etc.)
        # and duplex pipes work reliably without pypresence's os.path.exists() bug.
        if sys.platform == "win32":
            try:
                direct = DirectDiscordIPC(client_id)
                direct.connect()
                self._rpc = direct
                self._connected = True
                self._connected_client = client_label or "Discord IPC"
                self._state = "connected"
                self._last_error = ""
                if self._connected_at is None:
                    self._connected_at = int(time.time())
                return True, ""
            except Exception as direct_exc:
                # Fallback to pypresence in case a custom client requires its transport
                try:
                    rpc = Presence(client_id)
                    rpc.connect()
                    self._rpc = rpc
                    self._connected = True
                    self._connected_client = client_label or "Discord"
                    self._state = "connected"
                    self._last_error = ""
                    if self._connected_at is None:
                        self._connected_at = int(time.time())
                    return True, ""
                except Exception:
                    self._rpc = None
                    self._connected = False
                    self._connected_client = ""
                    return False, f"No se pudo enlazar IPC ({direct_exc.__class__.__name__}: {direct_exc})."

        try:
            rpc = Presence(client_id)
            rpc.connect()
            self._rpc = rpc
            self._connected = True
            self._connected_client = client_label or "Discord"
            self._state = "connected"
            self._last_error = ""
            if self._connected_at is None:
                self._connected_at = int(time.time())
            return True, ""
        except Exception as exc:
            self._rpc = None
            self._connected = False
            self._connected_client = ""
            return False, f"No se pudo enlazar IPC con Discord ({exc.__class__.__name__})."

    def _ensure_worker(self):
        if not (self._rotator_thread and self._rotator_thread.is_alive()):
            self._rotator_thread = threading.Thread(target=self._rotator_loop, daemon=True)
            self._rotator_thread.start()

    def _save_checkpoint(self):
        if self._checkpoint_callback:
            checkpoint = {
                "start": self._fixed_start_time,
                "end": self._fixed_end_time,
                "mode": self._config_data.get("time_mode", "none"),
                "saved_at": int(time.time()),
            }
            self._checkpoint_callback(checkpoint)

    def _rotator_loop(self):
        checkpoint_timer = 0
        while self._want_active and not self._stop_event.is_set():
            with self._lock:
                data = dict(self._config_data)
                auto_rec = bool(data.get("auto_reconnect", True))
                client_id = (data.get("client_id") or "").strip()

            if not self._connected:
                if not auto_rec or not client_id:
                    break
                det = detect_discord_processes()
                if det["running"] and det.get("ipc_ready", True):
                    ok, err = self._connect_ipc(client_id, det.get("primary", ""))
                    if ok:
                        try:
                            self.update_presence(data, self._current_tag_index)
                        except Exception:
                            pass
                    else:
                        self._state = "waiting_discord"
                        self._last_error = err
                else:
                    self._state = "waiting_discord"
                    self._last_error = "Esperando pipe IPC..."

                if self._stop_event.wait(timeout=3.5):
                    break
                continue

            try:
                interval = int(data.get("rotate_interval", 10) or 10)
            except (TypeError, ValueError):
                interval = 10
            interval = max(5, interval)

            if data.get("time_mode") == "progress_bar" and self._fixed_end_time:
                now_ep = int(time.time())
                if now_ep >= self._fixed_end_time:
                    self._fixed_end_time = None
                    self._compute_timestamps(data)

            try:
                self.update_presence(data, self._current_tag_index)
            except Exception:
                pass

            self._current_tag_index += 1
            checkpoint_timer += interval
            if checkpoint_timer >= 30:
                self._save_checkpoint()
                checkpoint_timer = 0

            self._wake_event.clear()
            waited = self._wake_event.wait(timeout=interval)
            if self._stop_event.is_set():
                break
            if waited:
                self._current_tag_index = max(0, self._current_tag_index - 1)

    def build_payload_kwargs(self, data: dict, current_tag_index: int = 0) -> dict:
        kwargs = {}

        raw_act = data.get("activity_type", 0)
        try:
            act_key = int(raw_act)
        except (TypeError, ValueError):
            act_key = str(raw_act).lower()
        act_enum = ACTIVITY_TYPE_MAP.get(act_key)
        if act_enum is not None:
            kwargs["activity_type"] = act_enum

        raw_sdt = data.get("status_display_type", 0)
        try:
            sdt_key = int(raw_sdt)
        except (TypeError, ValueError):
            sdt_key = str(raw_sdt).lower()
        sdt_enum = STATUS_DISPLAY_MAP.get(sdt_key)
        if sdt_enum is not None:
            kwargs["status_display_type"] = sdt_enum

        custom_name = (data.get("activity_name") or "").strip()
        if custom_name:
            kwargs["name"] = custom_name[:128]

        d = (data.get("details") or "").strip()
        if d:
            kwargs["details"] = d[:128]
        d_url = _clean_url(data.get("details_url", ""))
        if d_url and d:
            kwargs["details_url"] = d_url

        tags = [str(x).strip() for x in (data.get("state_tags") or []) if str(x).strip()]
        if tags:
            s = tags[current_tag_index % len(tags)]
            kwargs["state"] = s[:128]
        s_url = _clean_url(data.get("state_url", ""))
        if s_url and kwargs.get("state"):
            kwargs["state_url"] = s_url

        img_rot_enabled = data.get("img_rot_switch", True)
        img_index = current_tag_index if img_rot_enabled else 0

        li_list = _split_csv(data.get("large_img", ""))
        si_list = _split_csv(data.get("small_img", ""))
        lt_list = _split_csv(data.get("large_text", ""))
        st_list = _split_csv(data.get("small_text", ""))

        if li_list:
            kwargs["large_image"] = li_list[img_index % len(li_list)]
        if lt_list:
            kwargs["large_text"] = lt_list[img_index % len(lt_list)][:128]
        l_url = _clean_url(data.get("large_url", ""))
        if l_url and li_list:
            kwargs["large_url"] = l_url

        if si_list:
            kwargs["small_image"] = si_list[img_index % len(si_list)]
        if st_list:
            kwargs["small_text"] = st_list[img_index % len(st_list)][:128]
        sm_url = _clean_url(data.get("small_url", ""))
        if sm_url and si_list:
            kwargs["small_url"] = sm_url

        try:
            p_cur = int(data.get("party_current") or 0)
            p_max = int(data.get("party_max") or 0)
        except (TypeError, ValueError):
            p_cur, p_max = 0, 0
        if p_cur > 0 and p_max >= p_cur:
            kwargs["party_id"] = "richdisc-party"
            kwargs["party_size"] = [p_cur, p_max]

        btns = []
        for l_key, u_key in (("b1_label", "b1_url"), ("b2_label", "b2_url")):
            lbl = (data.get(l_key) or "").strip()
            url = _clean_url(data.get(u_key, ""))
            if lbl and url:
                btns.append({"label": lbl[:32], "url": url})
        if btns:
            kwargs["buttons"] = btns

        if self._fixed_start_time is not None:
            kwargs["start"] = self._fixed_start_time
        if self._fixed_end_time is not None:
            kwargs["end"] = self._fixed_end_time

        return kwargs

    def update_presence(self, data: dict, current_tag_index: int = 0):
        with self._lock:
            if not self._connected or not self._rpc:
                return
            kwargs = self.build_payload_kwargs(data, current_tag_index)
            self._last_sent_summary = {
                "state": kwargs.get("state", ""),
                "large_image": kwargs.get("large_image", ""),
                "small_image": kwargs.get("small_image", ""),
                "index": current_tag_index,
            }
            try:
                self._rpc.update(**kwargs)
            except Exception as exc:
                self._connected = False
                self._connected_client = ""
                try:
                    self._rpc.close()
                except Exception:
                    pass
                self._rpc = None
                self._state = "waiting_discord" if data.get("auto_reconnect", True) else "error"
                self._last_error = f"Conexión perdida con Discord ({exc.__class__.__name__})"

    def get_status(self) -> dict:
        det = detect_discord_processes()
        with self._lock:
            return {
                "state": self._state,
                "connected": self._connected,
                "connected_client": self._connected_client,
                "want_active": self._want_active,
                "discord_running": det["running"],
                "discord_clients": det["clients"],
                "discord_client": det["primary"],
                "ipc_pipes": det.get("ipc_pipes", []),
                "ipc_ready": det.get("ipc_ready", False),
                "last_error": self._last_error,
                "uptime_sec": int(time.time() - self._connected_at) if (self._connected and self._connected_at) else 0,
                "active_slot": self._last_sent_summary,
                "fixed_start": self._fixed_start_time,
                "fixed_end": self._fixed_end_time,
            }

    def stop(self):
        with self._lock:
            self._want_active = False
            self._connected = False
            self._connected_client = ""
            self._state = "disconnected"
            self._last_error = ""
            self._connected_at = None
            self._stop_event.set()
            self._wake_event.set()
            self._save_checkpoint()
            if self._rpc:
                try:
                    self._rpc.clear()
                except Exception:
                    pass
                try:
                    self._rpc.close()
                except Exception:
                    pass
            self._rpc = None
        return "DESCONECTADO"

    def reset_checkpoint(self):
        with self._lock:
            self._fixed_start_time = None
            self._fixed_end_time = None
            self._compute_timestamps(self._config_data)
            self._save_checkpoint()
            if self._connected:
                self.update_presence(self._config_data, self._current_tag_index)
