#!/usr/bin/env python3
# ==============================================================================
# session.py - Gerenciador Inteligente de Salvamento e Restauração de Janelas
# Compatível com Hyprland 0.57+ (via Lua repl) e shells modernos (Noctalia)
# ==============================================================================
import json
import os
import shutil
import subprocess
import sys
import time

SESSION_FILE = os.path.expanduser("~/.cache/hyprland-session.json")

# Classes para ignorar (painéis, daemons, utilitários, autenticadores, jogos)
IGNORE_CLASSES = {
    "", "noctalia", "swash", "hyprpicker", "polkit-kde-authentication-agent-1",
    "org.kde.polkit-kde-authentication-agent-1", "xwaylandvideobridge",
    "kdeconnect.daemon", "kdeconnect-indicator", "pavucontrol", "blueman-manager",
    "com-azefsw-audioconnect-desktop-app-MainKt", "hypr-cheatsheet", "keybinds-gui",
    "qt6ct", "qt5ct", "nwg-look"
}

# Mapeamento de classe de janela para comando executável
CLASS_MAP = {
    "org.kde.dolphin": "dolphin",
    "org.kde.kate": "kate",
    "org.kde.kwrite": "kwrite",
    "org.kde.gwenview": "gwenview",
    "org.kde.konsole": "konsole",
    "org.kde.kdeconnect.app": "kdeconnect-app",
    "google-chrome": "google-chrome-stable",
    "code-oss": "code",
    "zapzap": "zapzap",
    "antigravity-ide": "antigravity-ide",
    "antigravity": "antigravity",
    "ai.storyteller.figcraft": "figcraft",
    "figcraft": "figcraft",
    "firefox": "firefox",
    "kitty": "kitty",
    "steam": "steam",
    "gnome-calculator": "gnome-calculator",
    "spotify": "spotify",
    "discord": "discord",
    "vesktop": "vesktop",
    "obsidian": "obsidian",
    "telegramdesktop": "telegram-desktop"
}

def resolve_executable(cls: str, pid: int = 0) -> str:
    """Resolve o comando executável de forma confiável a partir da classe e PID."""
    if not cls:
        return ""

    if cls in CLASS_MAP:
        return CLASS_MAP[cls]

    cls_lower = cls.lower()
    if cls_lower in CLASS_MAP:
        return CLASS_MAP[cls_lower]

    # Verificar se o nome da classe ou minúscula existe diretamente no PATH
    if shutil.which(cls):
        return cls
    if shutil.which(cls_lower):
        return cls_lower

    # Inspecionar /proc/<pid>/exe se disponível
    if pid > 0:
        try:
            exe_path = os.readlink(f"/proc/{pid}/exe")
            base = os.path.basename(exe_path)
            # Ignorar runtimes genéricos que não devem ser chamados sozinhos
            if base not in ("electron", "java", "python", "python3", "bash", "sh", "wine", "wine64-preloader"):
                if shutil.which(base):
                    return base
                if os.path.isfile(exe_path) and os.access(exe_path, os.X_OK):
                    return exe_path
        except Exception:
            pass

    return ""

def get_clients():
    """Consulta as janelas abertas diretamente no Hyprland."""
    try:
        out = subprocess.check_output(["hyprctl", "clients", "-j"], text=True)
        return json.loads(out)
    except Exception:
        return []

def save_session(force: bool = False):
    """Salva a lista de janelas e seus respectivos workspaces."""
    clients = get_clients()
    session = []
    seen = set()

    for c in clients:
        cls = c.get("class", "").strip()
        ws = c.get("workspace", {}).get("id", 1)
        pid = c.get("pid", 0)

        # Ignorar janelas especiais (scratchpads ws <= 0) ou inválidas
        if ws <= 0 or not cls:
            continue
        if cls in IGNORE_CLASSES or cls.lower() in IGNORE_CLASSES:
            continue
        if cls.startswith("steam_app_"):
            continue

        cmd = resolve_executable(cls, pid)
        if not cmd:
            continue

        key = (cmd, ws)
        if key not in seen:
            seen.add(key)
            session.append({"cmd": cmd, "workspace": ws, "class": cls})

    # Proteção de integridade: se nenhuma janela foi encontrada e não é salvamento forçado,
    # preserva a sessão anterior caso ela contenha janelas válidas
    if len(session) == 0 and not force and os.path.exists(SESSION_FILE):
        try:
            with open(SESSION_FILE, "r") as f:
                prev = json.load(f)
                if isinstance(prev, list) and len(prev) > 0:
                    return
        except Exception:
            pass

    os.makedirs(os.path.dirname(SESSION_FILE), exist_ok=True)
    with open(SESSION_FILE, "w") as f:
        json.dump(session, f, indent=2)

def dispatch_hypr_exec(ws: int, cmd: str):
    """Envia o comando de execução no workspace designado via Hyprland 0.57+ (Lua repl)."""
    lua_code = f'return hl.dispatch(hl.dsp.exec_raw([==[[workspace {ws} silent] {cmd}]==]))'
    try:
        res = subprocess.run(["hyprctl", "repl", lua_code], capture_output=True, text=True, timeout=2)
        if res.returncode == 0 and "error" not in res.stderr.lower():
            return True
    except Exception:
        pass

    # Fallback legado se o repl não responder
    try:
        subprocess.run(["hyprctl", "dispatch", "exec", f"[workspace {ws} silent] {cmd}"], capture_output=True, timeout=2)
    except Exception:
        pass

def restore_session():
    """Restaura as janelas salvas abrindo cada uma em seu respectivo workspace."""
    if not os.path.exists(SESSION_FILE):
        return
    try:
        with open(SESSION_FILE, "r") as f:
            session = json.load(f)
    except Exception:
        return

    if not isinstance(session, list):
        return

    for item in session:
        cmd = item.get("cmd")
        ws = item.get("workspace", 1)
        if cmd:
            dispatch_hypr_exec(ws, cmd)
            time.sleep(0.3)

if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else "save"
    force_flag = "--force" in sys.argv
    if action == "save":
        save_session(force=force_flag)
    elif action == "restore":
        restore_session()
